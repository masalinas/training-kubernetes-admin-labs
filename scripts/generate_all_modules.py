#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/generate_all_modules.py
Compiles high-fidelity exercise datasets for all 107 slides into scripts/data/
Applies robust command cleaning to ensure every single code line in solutions
is <= 75-78 characters, cleanly wrapped, and copy-paste-safe in compiled PDF.
"""

import json
import os
import sys

# Ensure scripts dir is on sys.path
SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from exercise_builders import get_module_data
from format_commands import clean_code_block

def main():
    with open('/tmp/all_slides_source.json') as f:
        all_modules = json.load(f)

    os.makedirs('scripts/data', exist_ok=True)

    for mod_idx, mod in enumerate(all_modules):
        mod_id = mod['id']
        mod_title = mod['title']
        mod_name = f"MÓDULO {mod_idx:02d}"
        
        slides_data = get_module_data(mod_idx, mod)
        
        slug = {
            "m00": "intro", "m01": "architecture", "m02": "workloads",
            "m03": "networking", "m04": "storage", "m05": "scheduling",
            "m06": "security", "m07": "observability", "m08": "helm",
            "m09": "day2_ops", "m10": "wrapup"
        }.get(mod_id, "mod")

        colors = [
            "#2563eb", "#0d9488", "#4f46e5", "#059669", "#7c3aed",
            "#d97706", "#dc2626", "#0284c7", "#ea580c", "#475569", "#9333ea"
        ]
        color = colors[mod_idx % len(colors)]

        out_file = f"scripts/data/{mod_id}_{slug}.py"
        with open(out_file, 'w', encoding='utf-8') as f_out:
            f_out.write('#!/usr/bin/env python3\n# -*- coding: utf-8 -*-\n')
            f_out.write(f'"""Data module for {mod_name}: {mod_title}"""\n\n')
            f_out.write('MODULE_INFO = {\n')
            f_out.write(f'    "id": "{mod_id}",\n')
            f_out.write(f'    "name": "{mod_name}",\n')
            f_out.write(f'    "title": "{mod_title}",\n')
            f_out.write(f'    "color": "{color}",\n')
            f_out.write('}\n\n')
            
            # Write SLIDES_DATA
            f_out.write('SLIDES_DATA = [\n')
            for s in slides_data:
                f_out.write('    {\n')
                f_out.write(f'        "slide_num": {s["slide_num"]},\n')
                f_out.write(f'        "slide_title": {json.dumps(s["slide_title"], ensure_ascii=False)},\n')
                f_out.write(f'        "badge": {json.dumps(s["badge"], ensure_ascii=False)},\n')
                f_out.write(f'        "module_name": {json.dumps(mod_name, ensure_ascii=False)},\n')
                f_out.write('        "exercises": [\n')
                for ex in s["exercises"]:
                    f_out.write('            {\n')
                    f_out.write(f'                "id": "{ex["id"]}",\n')
                    f_out.write(f'                "number": "{ex["number"]}",\n')
                    f_out.write(f'                "title": {json.dumps(ex["title"], ensure_ascii=False)},\n')
                    f_out.write(f'                "objective": {json.dumps(ex["objective"], ensure_ascii=False)},\n')
                    f_out.write(f'                "statement": {json.dumps(ex["statement"], ensure_ascii=False)},\n')
                    f_out.write(f'                "constraints": {json.dumps(ex["constraints"], ensure_ascii=False)},\n')
                    f_out.write('                "solution": {\n')
                    f_out.write('                    "steps": [\n')
                    for st in ex["solution"]["steps"]:
                        cleaned_code = clean_code_block(st["code"])
                        f_out.write('                        {\n')
                        f_out.write(f'                            "title": {json.dumps(st["title"], ensure_ascii=False)},\n')
                        f_out.write(f'                            "code": {json.dumps(cleaned_code, ensure_ascii=False)},\n')
                        f_out.write(f'                            "desc": {json.dumps(st["desc"], ensure_ascii=False)},\n')
                        f_out.write('                        },\n')
                    f_out.write('                    ],\n')
                    f_out.write(f'                    "gotcha": {json.dumps(ex["solution"]["gotcha"], ensure_ascii=False)},\n')
                    f_out.write('                }\n')
                    f_out.write('            },\n')
                f_out.write('        ]\n')
                f_out.write('    },\n')
            f_out.write(']\n')

        print(f"Generated {out_file}: {len(slides_data)} slides ({len(slides_data)*2} exercises)")

if __name__ == '__main__':
    main()
