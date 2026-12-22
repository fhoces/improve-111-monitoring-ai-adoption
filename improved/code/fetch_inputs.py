"""Download every input from the public addresses in inputs/SOURCES.tsv.

Run:  python3 -I code/fetch_inputs.py [--sources inputs/SOURCES.tsv] [--dest inputs]

A file already there with the recorded sha256 is kept. A file whose sha256 differs is kept too, and named: the
Census Bureau replaces its workbooks every two weeks, so later copies hold more periods. A refused download is
reported and not tried again.

It calls curl under curl's own name. The Census Bureau and the Federal Reserve Board answered curl on 18 and 22
December 2026 and refused Python's own downloader (HTTP 403) on 22 December. If they refuse, download the files by
hand from the same addresses.
"""
import argparse
import csv
import hashlib
import os
import subprocess
import sys


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


ap = argparse.ArgumentParser()
ap.add_argument("--sources", default="inputs/SOURCES.tsv")
ap.add_argument("--dest", default="inputs")
a = ap.parse_args()
bad = 0
for r in csv.DictReader(open(a.sources), delimiter="\t"):
    path = os.path.join(a.dest, r["file"])
    if not (os.path.exists(path) and sha(path) == r["sha256"]):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        try:
            subprocess.run(["curl", "-sSfL", "-m", "120", "-o", path + ".part", r["source"]], check=True)
            os.replace(path + ".part", path)
        except Exception as e:
            print(f"REFUSED or failed: {r['file']} ({e})")
            bad += 1
            continue
    print(("same as recorded: " if sha(path) == r["sha256"] else "NEWER OR DIFFERENT COPY: ") + r["file"])
sys.exit(1 if bad else 0)
