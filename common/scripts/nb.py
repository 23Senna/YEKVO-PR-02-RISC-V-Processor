#!/usr/bin/env python3
"""Build and execute notebooks. Source: CHxx/notebook/*.py in '# %%' cell format -> executed .ipynb.
Usage: python3 common/scripts/nb.py CH01"""
import re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import nbformat as nf
from nbclient import NotebookClient
ROOT = Path(__file__).resolve().parents[2]
def build(p):
    nb = nf.v4.new_notebook()
    for kind, body in re.findall(r"^# %%( \[markdown\])?\n(.*?)(?=^# %%|\Z)", p.read_text(), re.M | re.S):
        body = body.strip("\n")
        nb.cells.append(nf.v4.new_markdown_cell(re.sub(r"^# ?", "", body, flags=re.M)) if kind else nf.v4.new_code_cell(body))
    for i, c in enumerate(nb.cells): c["id"] = f"cell{i}"
    try: NotebookClient(nb, timeout=120, kernel_name="python3", resources={"metadata": {"path": str(p.parent)}}).execute(); err = None
    except Exception as e: err = str(e)[-900:]
    for c in nb.cells: c.metadata.pop("execution", None)
    nf.write(nb, p.with_suffix(".ipynb"))
    text = "".join(o.get("text", "") for c in nb.cells if c.cell_type == "code" for o in c.outputs)
    return p.stem, err, text
ok = True
for ch in sys.argv[1:]:
    with ThreadPoolExecutor(5) as ex: res = list(ex.map(build, sorted((ROOT / ch / "notebook").glob("*.py"))))
    out = ROOT / "evidence" / ch; out.mkdir(parents=True, exist_ok=True)
    (out / "notebooks.log").write_text("\n".join(f"=== {n} | {'FAIL' if e else 'PASS'}\n{t}{e or ''}" for n, e, t in res))
    for n, e, t in res: print(n, "FAIL\n" + e if e else "PASS"); ok &= not e
sys.exit(0 if ok else 1)
