"""Instructor only. Runs every notebook in content/ from top to bottom and stops at the first error.

The executed copies go to _test/, outside the content the website serves.
    python instructor/run_all.py
"""
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_test"
OUT.mkdir(exist_ok=True)
names = sys.argv[1:] or sorted(p.name for p in (ROOT / "content").glob("*.ipynb"))
for name in names:
    nb = nbformat.read(ROOT / "content" / name, as_version=4)
    t = time.time()
    NotebookClient(nb, timeout=600, kernel_name="python3",
                   resources={"metadata": {"path": str(ROOT / "content")}}).execute()
    nbformat.write(nb, OUT / name)
    print(f"OK  {name}  {time.time() - t:.0f} s")
