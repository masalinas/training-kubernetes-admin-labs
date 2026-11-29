#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/clean_all_commands.py
Audits and refactors all command blocks in builders/ to ensure every single
command line is <= 78 characters and uses robust, copy-paste-safe bash syntax.
"""

import re
import os
import glob
import subprocess

def break_jsonpath(jp_content):
    if len(jp_content) <= 72:
        return [f"JP='{jp_content}'"]
    # Break into logical parts at }{ or array boundaries
    segments = re.findall(r'\{[^{}]*\}|[^\{\}]+', jp_content)
    lines = []
    cur = ""
    for seg in segments:
        if len(cur) + len(seg) > 68 and cur:
            lines.append(cur)
            cur = seg
        else:
            cur += seg
    if cur:
        lines.append(cur)
    if not lines:
        return [f"JP='{jp_content}'"]
    res = [f"JP='{lines[0]}'"]
    for l in lines[1:]:
        res.append(f"JP+='{l}'")
    return res

def break_custom_columns(cols_content):
    if len(cols_content) <= 72:
        return [f"COLS='{cols_content}'"]
    parts = cols_content.split(',')
    lines = []
    cur = ""
    for p in parts:
        sep = "," if cur else ""
        if len(cur) + len(p) + 1 > 68 and cur:
            lines.append(cur)
            cur = p
        else:
            cur += sep + p
    if cur:
        lines.append(cur)
    res = [f"COLS='{lines[0]}'"]
    for l in lines[1:]:
        res.append(f"COLS+=',{l}'")
    return res

def break_echo(text):
    if len(text) <= 72:
        return [f"echo '{text}'"]
    words = text.split(' ')
    lines = []
    cur = ""
    for w in words:
        if len(cur) + len(w) + 1 > 70 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return [f"echo '{l}'" for l in lines]

def break_flags(cmd_str):
    words = cmd_str.split(' ')
    lines = []
    cur = ""
    for w in words:
        if not w: continue
        if len(cur) + len(w) + 1 > 72 and cur:
            lines.append(cur + " \\")
            cur = "  " + w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines

def format_single_line(l):
    if len(l) <= 78 or l.strip().startswith('#') or l.startswith('    ') or l.startswith('  '):
        return [l]
        
    # 1. custom-columns
    m_cc = re.search(r"^(kubectl\s+.*?\s+-o\s+custom-columns=)(?:'([^']+)'|([^\s\|]+))(.*)$", l)
    if m_cc:
        prefix, c1, c2, suffix = m_cc.groups()
        cols = c1 or c2
        cols_lines = break_custom_columns(cols)
        rest = f"{prefix}\"$COLS\"{suffix}".strip()
        if ' | ' in rest:
            p1, p2 = rest.split(' | ', 1)
            return cols_lines + [f"{p1} | \\", f"  {p2}"]
        return cols_lines + [rest]

    # 2. jsonpath
    m_jp = re.search(r"^(kubectl\s+.*?\s+-o\s+jsonpath=)'([^']+)'(.*)$", l)
    if m_jp:
        prefix, jp, suffix = m_jp.groups()
        jp_lines = break_jsonpath(jp)
        rest = f"{prefix}\"$JP\"{suffix}".strip()
        if ' | ' in rest:
            p1, p2 = rest.split(' | ', 1)
            return jp_lines + [f"{p1} | \\", f"  {p2}"]
        elif ' || ' in rest:
            p1, p2 = rest.split(' || ', 1)
            return jp_lines + [f"{p1} || \\", f"  {p2}"]
        return jp_lines + [rest]

    # 3. kubectl patch with -p '...'
    m_patch = re.search(r"^(kubectl\s+patch\s+.*?\s+-p\s+)'([^']+)'(.*)$", l)
    if m_patch:
        prefix, patch, suffix = m_patch.groups()
        rest = f"{prefix}\"$PATCH\"{suffix}".strip()
        if ' || ' in rest:
            p1, p2 = rest.split(' || ', 1)
            return [f"PATCH='{patch}'", f"{p1} || \\", f"  {p2}"]
        return [f"PATCH='{patch}'", rest]

    # 4. Assignment VAR=$(kubectl ...)
    m_var = re.search(r"^([A-Z_]+)=\$\((kubectl\s+.*)\)$", l)
    if m_var:
        var_name, inner = m_var.groups()
        sub_lines = break_flags(inner)
        res = [f"{var_name}=$({sub_lines[0]} \\"]
        for sl in sub_lines[1:-1]:
            res.append(f"  {sl} \\")
        res.append(f"  {sub_lines[-1]})")
        return res

    # 5. Long echo '...'
    m_echo = re.search(r"^echo\s+'([^']+)'$", l)
    if m_echo:
        return break_echo(m_echo.group(1))

    # 6. ' && '
    if ' && ' in l:
        parts = l.split(' && ')
        res = []
        for i, p in enumerate(parts):
            if i < len(parts) - 1:
                res.append(f"{p} && \\")
            else:
                res.append(f"  {p}")
        return res

    # 7. ' || '
    if ' || ' in l:
        parts = l.split(' || ')
        res = []
        for i, p in enumerate(parts):
            if i < len(parts) - 1:
                res.append(f"{p} || \\")
            else:
                res.append(f"  {p}")
        return res

    # 8. ' | '
    if ' | ' in l:
        parts = l.split(' | ')
        res = []
        for i, p in enumerate(parts):
            if i < len(parts) - 1:
                res.append(f"{p} | \\")
            else:
                res.append(f"  {p}")
        return res

    # 9. Generic long command
    if l.startswith("kubectl ") or l.startswith("helm ") or l.startswith("openssl "):
        return break_flags(l)

    return [l]

def process_code_string(code):
    if not code:
        return code
    lines = code.split('\n')
    new_lines = []
    for l in lines:
        new_lines.extend(format_single_line(l))
    return '\n'.join(new_lines)

def process_builder_file(fpath):
    with open(fpath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find "code": "..." patterns
    # In python files, "code": "..." or 'code': "..."
    def replacer(match):
        prefix = match.group(1)
        raw_code = match.group(2)
        # unescape python string
        try:
            # Evaluate as python string literal
            evaluated = eval(f'"{raw_code}"')
            formatted = process_code_string(evaluated)
            # Re-encode to python string literal inside quotes
            encoded = formatted.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
            return f'{prefix}"{encoded}"'
        except Exception:
            return match.group(0)

    pattern = re.compile(r'("code":\s*)"((?:[^"\\]|\\.)*)"')
    new_content = pattern.sub(replacer, content)

    if new_content != content:
        with open(fpath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Updated {fpath}")

def main():
    builders = sorted(glob.glob('scripts/builders/m*.py'))
    print(f"Processing {len(builders)} builder files...")
    for b in builders:
        process_builder_file(b)

if __name__ == '__main__':
    main()
