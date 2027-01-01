# %% [markdown]
# # ISA14-001 to ISA14-005: RTL traces against values written by hand
# Run after `run.py CH14`. Source: `trace_isa_rtl.csv`, `stages_isa_rtl.csv`, `trace_outside_rtl.csv`, `stages_outside_rtl.csv` in `evidence/CH14`.
# %%
import sys, csv; sys.path.insert(0, "../model")
from programs14 import *
ev = "../../evidence/CH14/"; rd = lambda n: list(csv.DictReader(open(ev + n))); T, G, TO, GO = rd("trace_isa_rtl.csv"), rd("stages_isa_rtl.csv"), rd("trace_outside_rtl.csv"), rd("stages_outside_rtl.csv"); sel = lambda L, p: [q for q in L if q["program"] == p]; cc = lambda L, p: [int(q["cycle"]) for q in sel(L, p) if q["WB"] != "-"]
W = {"ISA14-001": [0xB, 0x6B, 0x6DCBA988, 0xF0F0FF00, 0x640, 1, 0x12345000, 0x02040078, 0x0F0F00FF, 0x1024], "ISA14-002": [0x80FF7F01, 0x65, 0xFFFFFF80, 0x63, 0x9ABC, 0x80FF7F65, 0xFFFFFF79, None, 0x9B20]}
for p, v in W.items():
    for i, (q, x) in enumerate(zip(sel(T, p), v)): assert (q["rd_we"] == "1" and int(q["rd_data"], 16) == x and int(q["rd"]) == i + 1 - (i > 7 and p == "ISA14-002")) if x is not None else q["rd_we"] == "0" and q["mem_read"] == "1"; print(p, f"cycle {cc(G, p)[i]:2}", f"{text(int(q['instruction'], 16)):22}", f"x{q['rd']} = {q['rd_data'].upper()}" if x is not None else "x0 stays 0, memory was read")
    assert cc(G, p) == list(range(5, 5 + len(v)))
# %%
S3 = [(0x80, "0001", 0xD4), (0x80, "0010", 0x4400), (0x84, "0100", 0x880000), (0x88, "0011", 0xBBCC), (0x8C, "1100", 0xC3D40000), (0x90, "1111", 0x11223344), (0x7C, "1111", 0x55667788)]; mem = dict(MEM0)
for q, (a, b, d), c in zip(sel(T, "ISA14-003"), S3, cc(G, "ISA14-003")):
    assert (int(q["mem_addr"], 16), q["mem_wstrb"], int(q["mem_wdata"], 16), q["rd_we"]) == (a, b, d, "0"); k = sum(255 << 8 * i for i in range(4) if b[3 - i] == "1"); mem[a] = mem.get(a, 0) & ~k | d & k; print("ISA14-003", f"cycle {c:2}", f"{text(int(q['instruction'], 16)):18}", f"{a:X}", b, f"{d:08X}")
assert mem == {0x7C: 0x55667788, 0x80: 0x80FF44D4, 0x84: 0x9A8880DE, 0x88: 0xBBCC, 0x8C: 0xC3D40000, 0x90: 0x11223344}; print("final words", {f"{a:X}": f"{v:08X}" for a, v in sorted(mem.items())})
# %% [markdown]
# Outside the profile: diagnostic only. The RTL does what the pipeline model predicts. This is not the correct RISC-V result.
# %%
R = {"ISA14-004": (4, 0x1E, 0x66), "load_use": (4, 0x80FF7F02, 0x34), "store_load": (4, 0xA1B2C3D4, 0x80FF7F01)}; out = []
for p, (r, good, seen) in R.items():
    s, _ = run(assemble(OUTSIDE[p][0]), 2, State(0, R0, MEM0)); q = sel(TO, p)[1]; assert s.x[r] == good and int(q["rd_data"], 16) == seen; out.append((p, f"x{r} = {good:08X}", f"x{r} = {seen:08X}", "Chapter 15")); print(*out[-1], sep=" | ")
g = sel(GO, "ISA14-005"); print("ISA14-005 stages in cycle 5:", {k: g[4][k][-2:] for k in STAGES}); print("fetch in cycle 6:", g[5]["IF"] if g[5]["IF"] != "-" else "-"); assert [g[4][k][-2:] for k in STAGES] == ["10", "0c", "08", "04", "00"]
w = [int(q["rd"]) for q in sel(TO, "ISA14-005") if q["rd_we"] == "1"]; s, _ = run(assemble(OUTSIDE["ISA14-005"][0]), 2, State(0, R0, MEM0)); print("registers written by the pipeline:", w, "  correct: only x8"); assert w == [3, 4, 5, 6, 8] and s.x[8] == 6 and s.x[3] == R0[3]; out.append(("ISA14-005", "only x8 = 00000006", "also x3, x4, x5, x6", "Chapter 16"))
q = sel(TO, "after_ecall"); assert [x["status"] for x in q] == ["deferred", "supported"]; out.append(("after_ecall", "stop at 0", "also x3 = 00000001", "Chapter 16"))
with open(ev + "outside_profile.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(["program", "correct", "pipeline", "solved_in"]); c.writerows(out)
