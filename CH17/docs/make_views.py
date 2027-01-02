"""Draws the four views and the full schematic from connection_matrix.csv, so that every line has a row. Line styles: solid = data, bold = state transfer, dashed = control, dotted = status.
Writes the .dot files and view_trace.csv (which row is drawn in which view)."""
import csv
from collections import OrderedDict
from pathlib import Path
H = Path(__file__).parent; M = list(csv.DictReader(open(H / "connection_matrix.csv", encoding="utf-8")))
N = {"u_pc": "PC", "u_state_next": "State arbiter", "u_if_id": "IF/ID", "u_decode": "Decode", "u_regfile": "Register file", "u_id_rs1": "Operand choice\\nin ID", "u_id_rs2": "Operand choice\\nin ID", "u_id_ex": "ID/EX", "u_hazard": "Hazard", "u_execute": "Execute", "u_redirect": "Redirect, kill", "u_ex_mem": "EX/MEM", "u_memory": "Memory path", "u_mem_wb": "MEM/WB", "u_commit": "Commit"}
I, D, T = "Instruction\\nmemory", "Data memory", "Commit trace"; STATE = {"PC", "IF/ID", "ID/EX", "EX/MEM", "MEM/WB", "Register file"}; OUT = {I, D, T, "Clock, reset"}
def node(p, src):
    if "." in p: return N[p.split(".")[0]]
    return I if p.startswith("imem") else D if p.startswith("dmem") else T if p.startswith("commit") else "Clock, reset"
STYLE = {"DATA": "solid", "STATE": "bold", "CONTROL": "dashed", "STATUS": "dotted", "OBSERVATION": "dotted"}
def edges(rows):
    E = OrderedDict()
    for q in rows:
        for w in q["pins"].split(";"):
            a, b = (x.strip() for x in w.split(">"))
            if b != "-": E.setdefault((node(a, 1), node(b, 0), STYLE[q["class"]]), OrderedDict())[q["id"]] = 1
    return E
RANK = {"datapath": "LR", "state": "LR", "control": "LR", "authority": "LR", "full": "TB"}
def draw(name, rows, skip=()):
    E = {k: v for k, v in edges(rows).items() if not set(k[:2]) & set(skip)}; used = list(OrderedDict.fromkeys(x for a, b, _ in E for x in (a, b))); back = {"PC": 0, "IF/ID": 1, "Operand choice\\nin ID": 2, "Register file": 2, "Decode": 2, "ID/EX": 3, "Hazard": 3, "Execute": 4, "Redirect, kill": 4, "EX/MEM": 5, "Memory path": 6, "MEM/WB": 7, "Commit": 8, "State arbiter": 0, I: 0, D: 7, T: 9, "Clock, reset": 0}
    o = [f'digraph g {{ rankdir={RANK[name]}; nodesep=0.3; ranksep=0.4; node [shape=box fontname="Liberation Serif" fontsize=20 margin="0.08,0.05"]; edge [fontname="Liberation Serif" fontsize=16];'] + [f'  "{n}" [{"style=bold" if n in STATE else "style=dashed" if n in OUT else ""}];' for n in used]
    for (a, b, s), ids in E.items(): o.append(f'  "{a}" -> "{b}" [style={s} label=" {", ".join(ids)}"{" constraint=false" if back[b] < back[a] else ""}];')
    (H / f"{name}.dot").write_text("\n".join(o + ["}"]) + "\n", encoding="utf-8", newline="\n")
V = ("datapath", "state", "control", "authority")
if __name__ == "__main__":
    for v in V: draw(v, [q for q in M if v in q["view"].split(", ")])
    draw("full", [q for q in M if q["class"] != "OBSERVATION" and q["id"] != "C40"])
    with open(H / "view_trace.csv", "w", newline="", encoding="utf-8") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["id", "class", *V, "full"]); c.writerows([q["id"], q["class"], *("x" if v in q["view"].split(", ") else "" for v in V), "x" if q["class"] != "OBSERVATION" and q["id"] != "C40" else "text"] for q in M)
    assert all(q["view"] != "none" or q["class"] == "OBSERVATION" for q in M); print("four views and the full schematic,", len(M), "rows, every row except the observation row C42 is in at least one view")
