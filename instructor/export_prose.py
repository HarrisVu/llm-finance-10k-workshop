"""Instructor only. Writes the markdown cells of every notebook to _test/prose/ for the style checker."""
from pathlib import Path
import nbformat
ROOT = Path(__file__).resolve().parent.parent
out = ROOT / "_test" / "prose"
out.mkdir(parents=True, exist_ok=True)
for nb_path in sorted((ROOT / "content").glob("*.ipynb")):
    nb = nbformat.read(nb_path, as_version=4)
    text = "\n\n".join(c.source for c in nb.cells if c.cell_type == "markdown")
    (out / (nb_path.stem + ".md")).write_text(text, encoding="utf-8")
print("exported to", out)
