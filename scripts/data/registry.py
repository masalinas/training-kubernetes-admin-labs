#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/data/registry.py
Central registry and integrity validator for all 11 lab data modules.
"""

import sys
import os

from . import m00_intro
from . import m01_architecture
from . import m02_workloads
from . import m03_networking
from . import m04_storage
from . import m05_scheduling
from . import m06_security
from . import m07_observability
from . import m08_helm
from . import m09_day2_ops
from . import m10_wrapup

ALL_MODULES = [
    m00_intro,
    m01_architecture,
    m02_workloads,
    m03_networking,
    m04_storage,
    m05_scheduling,
    m06_security,
    m07_observability,
    m08_helm,
    m09_day2_ops,
    m10_wrapup,
]

def validate_catalog():
    total_slides = 0
    total_exercises = 0
    seen_ids = set()

    for mod in ALL_MODULES:
        info = mod.MODULE_INFO
        slides = mod.SLIDES_DATA
        total_slides += len(slides)
        for s in slides:
            assert len(s["exercises"]) == 2, f"Slide {s['slide_num']} has {len(s['exercises'])} exercises, expected 2!"
            for ex in s["exercises"]:
                assert ex["id"] not in seen_ids, f"Duplicate exercise ID: {ex['id']}"
                seen_ids.add(ex["id"])
                total_exercises += 1
                assert "steps" in ex["solution"] and len(ex["solution"]["steps"]) > 0
                assert "gotcha" in ex["solution"]

    assert total_slides == 107, f"Expected 107 slides, got {total_slides}"
    assert total_exercises == 214, f"Expected 214 exercises, got {total_exercises}"
    return {
        "modules_count": len(ALL_MODULES),
        "total_slides": total_slides,
        "total_exercises": total_exercises
    }

if __name__ == '__main__':
    stats = validate_catalog()
    print(f"Catalog registry validated: {stats['modules_count']} modules, {stats['total_slides']} slides, {stats['total_exercises']} exercises.")
