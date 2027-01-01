"""SYS12-005: intake of an unfamiliar public package, the single-port SRAM macros of the open IHP SG13G2 process (Apache License 2.0).
Nothing is copied into this project; the files are read from the tool container. Five views of one macro are compared and its behaviour model is simulated."""
import gzip, re, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(HERE / "model"))
from intake import write
P = Path("/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_sram"); N = "RM_IHPSG13_1P_1024x32_c2_bm_bist"; CORNERS = {"slow_1p08V_125C": 0, "fast_1p32V_m55C": 1, "typ_1p20V_25C": 2}
SIGNALS = dict(A_CLK=1, A_MEN=1, A_WEN=1, A_REN=1, A_ADDR=10, A_DIN=32, A_BM=32, A_DOUT=32, A_DLY=1, A_BIST_EN=1, A_BIST_CLK=1, A_BIST_MEN=1, A_BIST_WEN=1, A_BIST_REN=1, A_BIST_ADDR=10, A_BIST_DIN=32, A_BIST_BM=32)
rd = lambda f: gzip.open(f, "rt").read() if f.suffix == ".gz" else f.read_text(errors="replace")
doc, ver, lef, cdl = (rd(P / d / f"{N}.{e}") for d, e in (("doc", "txt"), ("verilog", "v"), ("lef", "lef"), ("cdl", "cdl"))); lib = {c: rd(P / "lib" / f"{N}_{c}.lib.gz") for c in CORNERS}
bits = lambda names: Counter(re.sub(r"[<\[]\d+[>\]]", "", n) for n in names)

def views():
    """Width of every signal in each view."""
    i = doc.index("Macro Interface Signal List"); d = {m[1]: int(m[2] or 0) + 1 for m in re.finditer(r"^(A_\w+?)(?:\[(\d+):0\])? +(?:Positive|Clock|Level)", doc[i:], re.M)}
    v = {m[2]: int(m[1] or 0) + 1 for m in re.finditer(r"^\s*(?:input|output)\s+(?:\[(\d+):0\]\s+)?(\w+);", ver, re.M)}
    c = re.sub(r"\n\+", " ", cdl); c = bits(next(l for l in c.splitlines() if l.startswith(f".SUBCKT {N} ")).split()[2:]); g = bits(re.findall(r"^\s+PIN (\S+)", lef, re.M)); t = lib["typ_1p20V_25C"]
    b = {m[1]: int(m[2]) + 1 for m in re.finditer(r"^\s*bus\s*\((\w+)\)\s*\{\s*bus_type\s*:\s*D_(\d+)_0", t, re.M)}; b.update({m[1]: 1 for m in re.finditer(r"^\s*pin\s*\((A_\w+)\)", t, re.M) if m[1] not in b})
    return dict(datasheet=d, verilog=v, timing_library=b, layout_view=dict(g), netlist=dict(c))

def compare():
    V = views(); rows = [dict(item=f"width of {s}", expected=w, **{k: V[k].get(s, "-") for k in V}) for s, w in SIGNALS.items()]
    a = re.search(r"Area \(h x w\)\s*:\s*([\d.]+) x ([\d.]+) = ([\d.]+)", doc); s = re.search(r"SIZE ([\d.]+) BY ([\d.]+)", lef); l = re.search(r"^area\s*:\s*([\d.]+)", lib["typ_1p20V_25C"], re.M)
    f = lambda x: f"{float(x):.2f}"; rows.append(dict(item="area, square micrometres", expected=f(a[3]), datasheet=f(a[3]), verilog="-", timing_library=f(l[1]), layout_view=f(float(s[1]) * float(s[2])), netlist="-"))
    row = re.search(r"Clock to Data Out \| Delay +\| Rising +\| (\S+) +\| (\S+) +\| (\S+)", doc)
    for c, k in CORNERS.items():
        t = lib[c]; i = t.index("bus(A_DOUT)"); m = re.search(r"cell_rise\s*\([^)]*\)\s*\{(.*?)\}", t[i:], re.S); x = [float(y) for y in re.findall(r"\d+\.\d+(?:e[+-]\d+)?|\b\d+\b", re.search(r"values\s*\((.*?)\)\s*;", m[1], re.S)[1])]
        rows.append(dict(item=f"clock to data, rising, {c}, ns", expected=f"{float(row[k + 1]):.2f}", datasheet=f"{float(row[k + 1]):.2f}", verilog="-", timing_library=f"{min(x):.2f} to {max(x):.2f}", layout_view="-", netlist="-"))
    return rows

TB = """`timescale 1ns/10ps
module t; reg c=0, men=0, wen=0, ren=0; reg [9:0] a=0; reg [31:0] d=0, bm=0; wire [31:0] q; integer n=0;
  SRAM_1P_behavioral_bm_bist #(.P_DATA_WIDTH(32), .P_ADDR_WIDTH(10)) m (.A_CLK(c), .A_MEN(men), .A_WEN(wen), .A_REN(ren), .A_ADDR(a), .A_DIN(d), .A_BM(bm), .A_DLY(1'b1), .A_DOUT(q),
    .A_BIST_CLK(1'b0), .A_BIST_EN(1'b0), .A_BIST_MEN(1'b0), .A_BIST_WEN(1'b0), .A_BIST_REN(1'b0), .A_BIST_ADDR(10'd0), .A_BIST_DIN(32'd0), .A_BIST_BM(32'd0));
  task s(input i, j, k, input [9:0] aa, input [31:0] dd, bb); begin men=i; wen=j; ren=k; a=aa; d=dd; bm=bb; #4 $write("%0d,%h,", n, q); #1 c=1; #1 $display("%h", q); #4 c=0; n=n+1; end endtask
  initial begin s(1,1,0,5,32'h11223344,32'hFFFFFFFF); s(1,1,0,6,32'hAABBCCDD,32'hFFFFFFFF); s(1,0,1,5,0,0); s(1,0,1,6,0,0); s(0,0,1,5,0,0); s(1,1,0,5,32'h0000EE00,32'h0000FF00); s(1,0,1,5,0,0); s(1,1,1,6,32'h01020304,32'hFFFFFFFF); $finish; end
endmodule
"""
# written by hand from the datasheet: step, value of A_DOUT just before the clock edge, value just after it
EXPECT = [("write word 5", "xxxxxxxx", "xxxxxxxx"), ("write word 6", "xxxxxxxx", "xxxxxxxx"), ("read word 5", "xxxxxxxx", "11223344"), ("read word 6", "11223344", "aabbccdd"), ("memory not enabled", "aabbccdd", "aabbccdd"),
          ("write byte 1 of word 5", "aabbccdd", "aabbccdd"), ("read word 5", "aabbccdd", "1122ee44"), ("write-through word 6", "1122ee44", "01020304")]

def behaviour():
    with tempfile.TemporaryDirectory() as d:
        Path(d, "t.v").write_text(TB); subprocess.run(["iverilog", "-g2012", "-o", f"{d}/s", f"{d}/t.v", str(P / "verilog/RM_IHPSG13_1P_core_behavioral_bm_bist.v")], check=True)
        out = subprocess.run(["vvp", f"{d}/s"], capture_output=True, text=True).stdout
    got = [l.split(",") for l in out.splitlines() if re.match(r"\d+,", l)]
    return [dict(step=i, operation=e[0], expected_before_edge=e[1], before_edge=g[1], expected_after_edge=e[2], after_edge=g[2]) for i, (e, g) in enumerate(zip(EXPECT, got))]

if __name__ == "__main__":
    bad = 0; files = [f for f in P.rglob("*") if f.is_file()]; C = compare(); B = behaviour()
    for r in C:
        vals = [r[k] for k in ("datasheet", "verilog", "timing_library", "layout_view", "netlist") if r[k] != "-"]
        if r["item"].startswith("clock"): lo, hi = map(float, r["timing_library"].split(" to ")); same = lo <= float(r["expected"]) <= hi
        else: same = len(vals) >= 3 and all(str(v) == str(r["expected"]) for v in vals)
        r["agree"] = "yes" if same else "no"; bad += not same
        if not same: print("MISMATCH", *r.values())
    for b in B:
        if (b["before_edge"], b["after_edge"]) != (b["expected_before_edge"], b["expected_after_edge"]): bad += 1; print("MISMATCH", *b.values())
    if len(B) != len(EXPECT): bad += 1; print("MISMATCH steps", len(B))
    if "-o" in sys.argv:
        o = Path(sys.argv[-1]); write(C, o / "sram_views.csv", ("item", "expected", "datasheet", "verilog", "timing_library", "layout_view", "netlist", "agree")); write(B, o / "sram_behaviour.csv", tuple(B[0]))
        import hashlib; K = [p for p in files if p.name.startswith(N) or "1P_core_behavioral_bm_bist" in p.name]; write([dict(id=f"SR-{i:02d}", file=p.relative_to(P).as_posix(), bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for i, p in enumerate(sorted(K), 1)], o / "sram_inventory.csv", ("id", "file", "bytes", "sha256"))
    print(f"{'FAIL' if bad else 'PASS'} package files={len(files)} compared items={len(C)} behaviour steps={len(B)}"); sys.exit(bad > 0)
