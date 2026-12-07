import ast, contextlib, io, json, time
import js, pyodide.http
site = str(js.location.href).split("/extensions/")[0]
async def get(p):
    return await (await pyodide.http.pyfetch(site + "/files/" + p)).string()
NAMES = ["00_python_primer.ipynb", "01_raw_10k.ipynb", "02_cleaning.ipynb", "03_tokenization.ipynb",
         "04_word_list_measure.ipynb", "05_model_labels.ipynb", "06_validation.ipynb", "07_looks_right_but_wrong.ipynb"]
report = []
for name in NAMES:
    nb = json.loads(await get(name))
    ns, t, status, n_ok = {"__name__": "__main__"}, time.time(), "OK", 0
    buf = io.StringIO()
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] != "code" or "raises-exception" in c.get("metadata", {}).get("tags", []):
            continue
        src = "".join(c["source"]) if isinstance(c["source"], list) else c["source"]
        try:
            with contextlib.redirect_stdout(buf):
                r = eval(compile(src, f"{name}#{i}", "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT), ns)
                if r is not None and hasattr(r, "__await__"):
                    await r
            n_ok += 1
        except Exception as e:
            status = f"FAIL cell {i}: {type(e).__name__}: {str(e)[:200]}"
            break
    report.append(f"{name}: {status}, {n_ok} code cells, {time.time() - t:.0f} s, {buf.getvalue().count('OK   ')} checks OK")
print("RUNNER-REPORT\n" + "\n".join(report))
