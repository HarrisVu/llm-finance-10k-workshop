"""Instructor only. Prints the text output of chosen cells of an executed notebook in _test/, shortened."""
import sys
import nbformat
name, cells = sys.argv[1], [int(x) for x in sys.argv[2:]]
nb = nbformat.read(f"_test/{name}", as_version=4)
code = [c for c in nb.cells if c.cell_type == "code"]
for i in cells or range(len(code)):
    out = []
    for o in code[i].get("outputs", []):
        if o.output_type == "stream":
            out.append(o.text)
        elif "data" in o and "text/plain" in o.data:
            out.append(o.data["text/plain"])
        elif o.output_type == "error":
            out.append(o.ename)
    print(f"--- cell {i}:", "".join(out)[:900])
