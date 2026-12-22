"""The gate must stop the run when no window reproduces the later note's figure file.

Run:  python3 -I test/test_gate_stop.py [path of btos_ai.py]
It adds one point to every value of the sheet Figure_8 in a temporary copy (made-up numbers, thrown away) and
expects a stop with no main output. The version of 18 December 2026 fails this test: it printed a warning and went on.
"""
import os
import shutil
import subprocess
import sys
import tempfile

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
code = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, "code", "btos_ai.py")
with tempfile.TemporaryDirectory() as t:
    shutil.copytree(os.path.join(ROOT, "inputs"), os.path.join(t, "inputs"))
    f = os.path.join(t, "inputs", "later-note-83", "feds-ai-buildout-figure-data.xlsx")
    wb = openpyxl.load_workbook(f)
    for row in wb["Figure_8"].iter_rows(min_row=5, min_col=2, max_col=8):
        for c in row:
            if isinstance(c.value, (int, float)):
                c.value += 1
    wb.save(f)
    r = subprocess.run([sys.executable, "-I", code, "--inputs", os.path.join(t, "inputs"), "--out", os.path.join(t, "out")],
                       capture_output=True, text=True)
    stopped = r.returncode != 0 and "STOP (S2)" in r.stderr and not os.path.exists(os.path.join(t, "out", "main.csv"))
print("PASS: the run stops at a failed gate" if stopped else "FAIL: the run went on after a failed gate")
sys.exit(0 if stopped else 1)
