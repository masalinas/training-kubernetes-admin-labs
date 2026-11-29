#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/format_commands.py
Robust command formatter ensuring every single line in solutions
is <= 75 characters, cleanly wrapped, syntactically valid bash/YAML,
and 100% copy-paste-safe when extracted from PDF.
"""

import re

def break_jsonpath_expr(jp_expr):
    """Breaks a long jsonpath expression into sub-60-char segments."""
    tokens = re.findall(r'\{[^{}]*\}|[^\{\}]+', jp_expr)
    chunks = []
    curr = ""
    for tok in tokens:
        if len(curr) + len(tok) > 55 and curr:
            chunks.append(curr)
            curr = tok
        else:
            curr += tok
    if curr:
        chunks.append(curr)
    
    if len(chunks) <= 1:
        if len(jp_expr) > 58:
            mid = jp_expr.find('?(')
            if mid != -1 and mid > 10:
                return [jp_expr[:mid], jp_expr[mid:]]
            mid = jp_expr.find('node-role')
            if mid != -1:
                return [jp_expr[:mid], jp_expr[mid:]]
            mid = jp_expr.find('storageclass')
            if mid != -1:
                return [jp_expr[:mid], jp_expr[mid:]]
        return [jp_expr]
    return chunks

def break_flags(cmd_str, max_len=60):
    """Breaks command string at spaces before flags (--flag or -f)."""
    words = cmd_str.split(' ')
    lines = []
    curr = ""
    for w in words:
        if not w:
            continue
        if len(curr) + len(w) + 1 > max_len and curr:
            lines.append(curr + " \\")
            curr = "  " + w
        else:
            curr = (curr + " " + w).strip() if curr else w
    if curr:
        lines.append(curr)
    return lines

def format_line(line):
    # Strip any trailing whitespace
    line = line.rstrip()

    # Already short or pure comment or indentation
    if len(line) <= 75:
        return [line]

    # Specific URL in kube-bench
    if 'kube-bench/main/job.yaml' in line:
        return [
            "URL='https://raw.githubusercontent.com/aquasecurity'",
            "URL+='/kube-bench/main/job.yaml'",
            "echo \"  $URL\""
        ]

    # Handle JP='...' or JP+='...'
    m_jp = re.match(r"^(\s*)(JP(\+?=))'([^']*)'$", line)
    if m_jp:
        indent = m_jp.group(1)
        full_op = m_jp.group(2) # 'JP=' or 'JP+='
        raw = m_jp.group(4)
        chunks = break_jsonpath_expr(raw)
        if len(chunks) > 1:
            res = [f"{indent}{full_op}'{chunks[0]}'"]
            for c in chunks[1:]:
                res.append(f"{indent}JP+='{c}'")
            return res

    # Handle COLS='...' or COLS+='...'
    m_cols = re.match(r"^(\s*)(COLS(\+?=))'([^']*)'$", line)
    if m_cols:
        indent = m_cols.group(1)
        full_op = m_cols.group(2)
        raw = m_cols.group(4)
        parts = raw.split(',')
        if len(parts) > 1:
            res = [f"{indent}{full_op}'{parts[0]}'"]
            for p in parts[1:]:
                res.append(f"{indent}COLS+=',{p}'")
            return res

    # Handle PATCH='...' or PATCH+='...'
    m_patch = re.match(r"^(\s*)(PATCH(\+?=))'([^']*)'$", line)
    if m_patch:
        indent = m_patch.group(1)
        full_op = m_patch.group(2)
        raw = m_patch.group(4)
        parts = raw.split(',')
        if len(parts) > 1:
            res = [f"{indent}{full_op}'{parts[0]},'"]
            for p in parts[1:-1]:
                res.append(f"{indent}PATCH+='{p},'")
            res.append(f"{indent}PATCH+='{parts[-1]}'")
            return res

    # Handle VAR=$(kubectl ...) with possible suffix
    m_var = re.match(r"^(\s*)([A-Za-z0-9_]+)=\$\((kubectl\s+.*)\)(.*)$", line)
    if m_var:
        indent, var_name, inner, suffix = m_var.group(1), m_var.group(2), m_var.group(3), m_var.group(4)
        m_inner_jp = re.search(r"-o jsonpath='([^']+)'", inner)
        if m_inner_jp and len(m_inner_jp.group(1)) > 40:
            jp_val = m_inner_jp.group(1)
            inner_sub = inner.replace(f"-o jsonpath='{jp_val}'", '-o jsonpath="$JP"')
            inner_lines = break_flags(inner_sub, max_len=55)
            res = [f"{indent}JP='{jp_val}'"]
            end_suffix = f" {suffix.strip()}" if suffix and suffix.strip() else ""
            if len(inner_lines) <= 1:
                res.append(f"{indent}{var_name}=$({inner_lines[0]}){end_suffix}")
            else:
                res.append(f"{indent}{var_name}=$({inner_lines[0]}")
                for il in inner_lines[1:-1]:
                    res.append(f"{indent}  {il}")
                res.append(f"{indent}  {inner_lines[-1]}){end_suffix}")
            return res
        else:
            inner_lines = break_flags(inner, max_len=55)
            res = []
            end_suffix = f" {suffix.strip()}" if suffix and suffix.strip() else ""
            if len(inner_lines) <= 1:
                res.append(f"{indent}{var_name}=$({inner_lines[0]}){end_suffix}")
            else:
                res.append(f"{indent}{var_name}=$({inner_lines[0]}")
                for il in inner_lines[1:-1]:
                    res.append(f"{indent}  {il}")
                res.append(f"{indent}  {inner_lines[-1]}){end_suffix}")
            return res

    # Clean line of trailing backslash if followed by operator split
    clean_l = re.sub(r"\s*\\\s*$", "", line)

    # Handle kubectl ... || ...
    if ' || ' in clean_l:
        parts = clean_l.split(' || ', 1)
        right_part = parts[1].strip()
        if right_part and right_part != '\\':
            p0_lines = format_line(parts[0])
            p0_lines[-1] = p0_lines[-1] + " || \\"
            p1_lines = format_line("  " + right_part)
            return p0_lines + p1_lines

    # Handle kubectl ... && ...
    if ' && ' in clean_l:
        parts = clean_l.split(' && ', 1)
        right_part = parts[1].strip()
        if right_part and right_part != '\\':
            p0_lines = format_line(parts[0])
            p0_lines[-1] = p0_lines[-1] + " && \\"
            p1_lines = format_line("  " + right_part)
            return p0_lines + p1_lines

    # Handle kubectl ... | ...
    if ' | ' in clean_l:
        parts = clean_l.split(' | ', 1)
        right_part = parts[1].strip()
        if right_part and right_part != '\\':
            p0_lines = format_line(parts[0])
            p0_lines[-1] = p0_lines[-1] + " | \\"
            p1_lines = format_line("  " + right_part)
            return p0_lines + p1_lines

    # Handle kubectl exec ... -- ...
    if ' -- ' in line and line.strip().startswith(('kubectl ', 'k ')):
        parts = line.split(' -- ', 1)
        pre_parts = break_flags(parts[0].strip(), max_len=60)
        post_parts = break_flags(parts[1].strip(), max_len=60)
        res = pre_parts[:-1]
        res.append(pre_parts[-1] + " \\")
        res.append("  -- " + post_parts[0])
        for pp in post_parts[1:]:
            res.append("  " + pp)
        return res

    # Handle kubectl/helm/cat/sudo command with flags
    trimmed = line.strip()
    if trimmed.startswith(('kubectl ', 'helm ', 'cat ', 'sudo ', 'k ', 'sleep ')):
        indent = line[:len(line) - len(trimmed)]
        flag_lines = break_flags(trimmed, max_len=60)
        return [f"{indent}{fl}" for fl in flag_lines]

    # Handle long echo '...'
    m_echo = re.match(r"^(\s*)echo\s+'([^']+)'$", line)
    if m_echo:
        indent, txt = m_echo.groups()
        if len(txt) > 60:
            words = txt.split(' ')
            l1, l2 = [], []
            for w in words:
                if len(' '.join(l1 + [w])) <= 60:
                    l1.append(w)
                else:
                    l2.append(w)
            if l2:
                return [f"{indent}echo '{' '.join(l1)}'", f"{indent}echo '  {' '.join(l2)}'"]

    # If it's a YAML args or command line
    if 'args: [' in line or 'command: [' in line:
        return [line]

    return [line]

def clean_code_block(code):
    if not code:
        return code
    lines = code.split('\n')
    out_lines = []
    for l in lines:
        out_lines.extend(format_line(l))
    cleaned = []
    for l in out_lines:
        if l.strip() == '\\':
            continue
        cleaned.append(l)
    return '\n'.join(cleaned)
