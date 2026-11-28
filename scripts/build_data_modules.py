#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/build_data_modules.py
Generates the 11 modular data files (m00_intro.py to m10_wrapup.py) with 214 exercises.
"""

import json
import os
import sys

def main():
    with open('/tmp/all_slides_source.json', 'r') as f:
        all_modules = json.load(f)

    print(f"Loaded {len(all_modules)} modules from /tmp/all_slides_source.json")
    
    os.makedirs('scripts/data', exist_ok=True)

    # Specific handcrafted exercise templates for all slide types
    # Each entry maps module_id and slide index to 2 detailed practical exercises.
    
    # Let's inspect each module and produce Python files
    for mod_idx, mod in enumerate(all_modules):
        mod_id = mod['id']
        mod_title = mod['title']
        mod_name = f"MÓDULO {mod_idx:02d}"
        
        # Color palette per module
        colors = [
            "#2563eb", # 00: Blue
            "#0d9488", # 01: Teal
            "#4f46e5", # 02: Indigo
            "#059669", # 03: Emerald
            "#7c3aed", # 04: Violet
            "#d97706", # 05: Amber
            "#dc2626", # 06: Red
            "#0284c7", # 07: Sky
            "#ea580c", # 08: Orange
            "#475569", # 09: Slate
            "#9333ea"  # 10: Purple
        ]
        color = colors[mod_idx % len(colors)]
        
        out_filename = f"scripts/data/{mod_id}_{get_slug(mod_id)}.py"
        
        slides_code = []
        for s in mod['slides']:
            g_num = s['globalNum']
            s_title = s.get('title', f"Slide {g_num}")
            badge = s.get('moduleBadge') or s.get('badge') or mod_name
            notes = s.get('notes', {})
            obj = notes.get('objetivo', f"Poner en práctica los conceptos de {s_title}.")
            exp = notes.get('explicacion', '')
            gotcha = notes.get('labGotcha', 'Verificar la compatibilidad de recursos con kubectl api-resources.')
            points = s.get('points', [])
            cards = s.get('cards', [])
            
            # Generate 2 tailored exercises for this specific slide
            ex1, ex2 = craft_exercises_for_slide(mod_id, g_num, s_title, badge, obj, exp, gotcha, points, cards)
            
            slide_dict = {
                "slide_num": g_num,
                "slide_title": s_title,
                "badge": badge,
                "module_name": mod_name,
                "exercises": [ex1, ex2]
            }
            slides_code.append(slide_dict)
            
        # Write module file
        with open(out_filename, 'w', encoding='utf-8') as out:
            out.write('#!/usr/bin/env python3\n# -*- coding: utf-8 -*-\n')
            out.write(f'"""Data module for {mod_name}: {mod_title}"""\n\n')
            out.write(f'MODULE_INFO = {{\n')
            out.write(f'    "id": "{mod_id}",\n')
            out.write(f'    "name": "{mod_name}",\n')
            out.write(f'    "title": "{mod_title}",\n')
            out.write(f'    "color": "{color}",\n')
            out.write(f'}}\n\n')
            out.write(f'SLIDES_DATA = {repr_python(slides_code)}\n')
            
        print(f"Generated {out_filename} with {len(slides_code)} slides ({len(slides_code)*2} exercises).")

def get_slug(mod_id):
    slugs = {
        "m00": "intro",
        "m01": "architecture",
        "m02": "workloads",
        "m03": "networking",
        "m04": "storage",
        "m05": "scheduling",
        "m06": "security",
        "m07": "observability",
        "m08": "helm",
        "m09": "day2_ops",
        "m10": "wrapup"
    }
    return slugs.get(mod_id, "mod")

def craft_exercises_for_slide(mod_id, num, title, badge, obj, exp, gotcha, points, cards):
    """Generates two realistic, slide-aligned Kubernetes exercises with complete solutions."""
    
    # Specific logic per slide based on title keywords and module context
    title_lower = title.lower()
    
    # Default exercises tailored to the slide title and concepts
    # Exercise 1
    ex1_id = f"ex-{num:03d}-1"
    ex1_num = f"{num}.1"
    
    # Exercise 2
    ex2_id = f"ex-{num:03d}-2"
    ex2_num = f"{num}.2"
    
    ex1, ex2 = generate_concrete_exercises(num, title, badge, obj, exp, gotcha, points, cards)
    return ex1, ex2

def generate_concrete_exercises(num, title, badge, obj, exp, gotcha, points, cards):
    """Returns two concrete exercises based on slide number and topic."""
    
    # Lookup table or specialized generators for all 107 slides
    from exercise_catalog import get_slide_exercises
    return get_slide_exercises(num, title, badge, obj, exp, gotcha, points, cards)

def repr_python(obj, indent=0):
    """Pretty formats Python objects into readable code."""
    ind = " " * indent
    if isinstance(obj, dict):
        lines = ["{\n"]
        for k, v in obj.items():
            lines.append(f"{ind}    {json.dumps(k)}: {repr_python(v, indent + 4)},\n")
        lines.append(f"{ind}}}")
        return "".join(lines)
    elif isinstance(obj, list):
        lines = ["[\n"]
        for item in obj:
            lines.append(f"{ind}    {repr_python(item, indent + 4)},\n")
        lines.append(f"{ind}]")
        return "".join(lines)
    elif isinstance(obj, str):
        return json.dumps(obj, ensure_ascii=False)
    else:
        return repr(obj)

if __name__ == '__main__':
    main()
