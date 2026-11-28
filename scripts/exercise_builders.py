#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/exercise_builders.py
Orchestrator for all 11 module exercise builders.
"""

import os
import sys

# Ensure both workspace root and scripts are in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from builders.m00 import build_m00
from builders.m01 import build_m01
from builders.m02 import build_m02
from builders.m03 import build_m03
from builders.m04 import build_m04
from builders.m05 import build_m05
from builders.m06 import build_m06
from builders.m07 import build_m07
from builders.m08 import build_m08
from builders.m09 import build_m09
from builders.m10 import build_m10

def get_module_data(mod_idx, mod):
    slides = mod['slides']
    builders = {
        0: build_m00,
        1: build_m01,
        2: build_m02,
        3: build_m03,
        4: build_m04,
        5: build_m05,
        6: build_m06,
        7: build_m07,
        8: build_m08,
        9: build_m09,
        10: build_m10,
    }
    builder = builders.get(mod_idx)
    if builder:
        return builder(slides)
    else:
        raise ValueError(f"Unknown module index: {mod_idx}")
