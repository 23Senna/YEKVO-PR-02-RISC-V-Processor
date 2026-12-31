# %% [markdown]
# # NB10-001 Architecture-to-HDS Matrix
# **Predict:** every responsibility has one owner, and every Chapter 10 RTL file has a responsibility.
# %%
import sys, csv, re; from pathlib import Path; sys.path.insert(0, "../model")
import memory_model as mm
R = Path("../..")
M_ = [("Effective byte address", "edurv32_alu (Chapter 4)", "rs1, immediate -> address", [1, 2], "MemCore", "RTL10-005"),
      ("Load or store, size, signedness", "edurv32_mem_decode", "opcode, funct3 -> class, size, unsigned, status", [4, 5, 6], "mem_decode", "RTL10-001"),
      ("Select and extend load data", "edurv32_load_unit", "word, offset, size, unsigned -> load value", [3, 8, 9, 10, 11, 12, 13], "extend", "RTL10-002"),
      ("Place store data and enable bytes", "edurv32_store_unit", "rs2, offset, size -> write data, strobes", [3, 8, 14, 15, 16], "lanes", "RTL10-003"),
      ("Alignment and memory request", "edurv32_mem_path", "class, size, address -> port address, read, write, misaligned", [7, 17, 18, 19, 20, 21], "MemCore", "RTL10-004"),
      ("Final status and load commit", "edurv32_mem_compose", "Chapter 9 status, memory status -> final status, load commit", [24, 26, 27], "MemCore", "RTL10-005"),
      ("Second write-back selection, x0 load, store without rd", "edurv32_mem_core", "load commit, two values -> value for rd", [22, 23, 25], "MemCore", "RTL10-005"),
      ("Store bytes, same-cycle read", "edurv32_teaching_memory", "port signals -> read word", [2, 3, 29], "ByteMemory", "RTL10-003")]
with open("../../evidence/CH10/nb10_001_architecture_matrix.csv", "w", newline="") as f:
    c = csv.writer(f, lineterminator="\n"); c.writerow(["responsibility", "component", "interface", "hds", "model", "test"]); c.writerows((a, b, i, " ".join(f"{h:03d}" for h in q), m, t) for a, b, i, q, m, t in M_)
for a, b, i, q, m, t in M_: print(f"{a:55} {b:26} HDS-MEM {' '.join(f'{h:03d}' for h in q):32} {m:11} {t}")
# %%
hds = {int(x) for x in re.findall(r"^\| HDS-MEM-(\d+)", (R / "requirements/hds/HDS-CH10.md").read_text(encoding="utf-8"), re.M)}; used = {h for r in M_ for h in r[3]}
rtl = {p.stem for p in (R / "CH10/rtl").glob("*.sv")}; owners = {r[1] for r in M_}; tests = (R / "CH10/tests.py").read_text()
print("requirements without an owner:", sorted(hds - used), "(028 applies to every block, 030 is the scope)"); print("RTL files without a responsibility:", sorted(rtl - owners) or "none")
assert hds - used == {28, 30} and rtl <= owners and all(hasattr(mm, r[4]) and r[5] in tests for r in M_)
# %% [markdown]
# At first the final status had no clear owner: Chapter 9 calls a load deferred, and Chapter 9 may not change. The new block edurv32_mem_compose now owns it.
