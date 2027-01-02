#!/usr/bin/env python3
"""Prints the source files of an FPGA top: sources.py arty | ulx3s"""
import importlib.util, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; s = importlib.util.spec_from_file_location("t", R / "CH18/tests.py"); t = importlib.util.module_from_spec(s); s.loader.exec_module(t); print(*t.SOC, *t.TOP[sys.argv[1]], sep="\n")
