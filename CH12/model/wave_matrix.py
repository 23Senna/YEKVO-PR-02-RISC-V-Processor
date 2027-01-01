"""Requirement-to-waveform matrix for HDS-CORE-001 to 040. For each requirement: when it applies (stimulus), which signals show it
and what they must show (signature). The traces of the RTL are searched for every case. No case at all is a failure, not a pass."""
import csv, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "CH11/model"))
from isa import SIZE, decode, u32
from intake import write
HEX = ("pc", "instruction", "next_pc", "rd_data", "mem_addr", "mem_wdata"); BIN = ("rd_we", "mem_read", "mem_write")
OPCODES = {0x33, 0x13, 0x37, 0x17, 0x6F, 0x67, 0x63, 0x03, 0x23, 0x0F, 0x73}

def rows(name):
    """Trace rows with decoded fields, the register values known so far (reg) and the following row (after)."""
    out = []; reg = {}; last = None
    for r in csv.DictReader(open(ROOT / f"evidence/CH11/trace_{name}_rtl.csv")):
        q = {k: int(v, 16) if k in HEX else int(v, 2) if k == "mem_wstrb" else int(v) if k in BIN + ("rd", "cycle") else v for k, v in r.items()}
        if q["program"] != last: reg = {0: 0}; last = q["program"]
        d = decode(q["instruction"]); q.update(suite=name, raw=",".join(r.values()), name=d["name"] or "", d=d, op=q["instruction"] & 127, reg=dict(reg), after=None, bad=q["status"] != "supported")
        if out and out[-1]["program"] == q["program"]: out[-1]["after"] = q
        if q["rd_we"]: reg[q["rd"]] = q["rd_data"]
        out.append(q)
    return out
load = lambda r: r["name"] in ("lb", "lh", "lw", "lbu", "lhu"); store = lambda r: r["name"] in ("sb", "sh", "sw"); mem = lambda r: load(r) or store(r)
ok = lambda r: not r["bad"]; known = lambda r: r["d"]["rs1"] in r["reg"]; ea = lambda r: u32(r["reg"][r["d"]["rs1"]] + r["d"]["imm"]); flow = lambda r: r["op"] in (0x63, 0x6F, 0x67)
# id: (signals, expected signature, stimulus, signature)
WAVE = {
    1: ("imem_addr, PC", "fetch address of the next cycle = next PC", lambda r: r["after"], lambda r: r["after"]["pc"] == r["next_pc"]),
    3: ("rst_n, PC", "first cycle after reset: PC = 0", lambda r: r["cycle"] == 0 and r["program"] != "utility", lambda r: r["pc"] == 0),
    4: ("rd_we, rd", "no commit with rd = 0", lambda r: r["d"]["rd"] == 0 and not store(r) and r["op"] != 0x63, lambda r: r["rd_we"] == 0),
    7: ("instruction, status, mem_read, mem_write", "accepted load or store makes one request", lambda r: ok(r) and mem(r), lambda r: r["mem_read"] + r["mem_write"] == 1),
    10: ("mem_addr", "word address of rs1 + immediate", lambda r: ok(r) and mem(r) and known(r), lambda r: r["mem_addr"] == ea(r) & ~3),
    12: ("next_pc", "JAL: PC + immediate; JALR: rs1 + immediate, bit 0 = 0", lambda r: ok(r) and (r["name"] == "jal" or r["name"] == "jalr" and known(r)), lambda r: r["next_pc"] == (u32(r["pc"] + r["d"]["imm"]) if r["name"] == "jal" else ea(r) & ~1)),
    13: ("mem_addr, mem_wstrb", "aligned address; 1, 2 or 4 strobes for a store", lambda r: ok(r) and mem(r), lambda r: r["mem_addr"] % 4 == 0 and bin(r["mem_wstrb"]).count("1") == (SIZE[r["name"]] if store(r) else 0)),
    14: ("mem_read, rd_we", "load to x0: read = 1, commit = 0", lambda r: ok(r) and load(r) and r["d"]["rd"] == 0, lambda r: r["mem_read"] == 1 and r["rd_we"] == 0),
    15: ("mem_write, rd_we", "store: no register commit", store, lambda r: r["rd_we"] == 0),
    17: ("instruction, status", "FENCE, ECALL, EBREAK: deferred", lambda r: r["op"] in (0x0F, 0x73), lambda r: r["status"] == "deferred"),
    18: ("instruction, status", "unknown opcode or field: illegal", lambda r: r["op"] not in OPCODES or r["op"] not in (0x0F, 0x73) and not r["name"], lambda r: r["status"] == "illegal"),
    20: ("next_pc", "accepted, no control flow: PC + 4", lambda r: ok(r) and not flow(r), lambda r: r["next_pc"] == u32(r["pc"] + 4)),
    21: ("status, next_pc", "any other status: PC stays", lambda r: r["bad"], lambda r: r["next_pc"] == r["pc"]),
    22: ("status, rd_we", "any other status: rd_we = 0", lambda r: r["bad"], lambda r: r["rd_we"] == 0),
    23: ("status, mem_write, mem_wstrb", "any other status: no write, no strobe", lambda r: r["bad"], lambda r: r["mem_write"] == 0 and r["mem_wstrb"] == 0),
    24: ("status", "load or store at a bad address: access_misaligned", lambda r: mem(r) and known(r) and ea(r) % SIZE[r["name"]], lambda r: r["status"] == "access_misaligned"),
    25: ("status", "jump to a bad address: target_misaligned", lambda r: r["name"] == "jal" and r["d"]["imm"] % 4 or r["name"] == "jalr" and known(r) and (ea(r) & ~1) % 4, lambda r: r["status"] == "target_misaligned"),
    26: ("status", "exactly one of five names", lambda r: True, lambda r: r["status"] in ("supported", "deferred", "illegal", "access_misaligned", "target_misaligned")),
    28: ("rd_we, rd_data", "load: commit if rd is not x0; LBU and LHU upper bits 0", lambda r: ok(r) and load(r), lambda r: r["rd_we"] == (r["d"]["rd"] != 0) and (r["name"] not in ("lbu", "lhu") or r["rd_data"] >> 8 * SIZE[r["name"]] == 0)),
    29: ("rd_data", "LUI: immediate; AUIPC: PC + immediate; JAL, JALR: PC + 4", lambda r: r["rd_we"] and r["name"] in ("lui", "auipc", "jal", "jalr"), lambda r: r["rd_data"] == {"lui": r["d"]["imm"], "auipc": u32(r["pc"] + r["d"]["imm"])}.get(r["name"], u32(r["pc"] + 4))),
    30: ("mem_write, mem_wstrb, rd_we", "store: write = 1, strobes set, no register commit", lambda r: ok(r) and store(r), lambda r: r["mem_write"] == 1 and r["mem_wstrb"] > 0 and r["rd_we"] == 0),
    31: ("commit_pc, commit_insn", "both reported in every cycle", lambda r: True, lambda r: not re.search("[xz]", "".join(r["raw"].split(",")[2:4]))),
    32: ("rd_we, rd, rd_data", "a commit names rd and a known value", lambda r: r["rd_we"], lambda r: 1 <= r["rd"] <= 31 and r["rd_data"] is not None),
    33: ("mem_read, mem_write", "never both", mem, lambda r: r["mem_read"] + r["mem_write"] <= 1),
    34: ("all outputs", "no unknown value", lambda r: True, lambda r: not re.search("[xz]", "".join(r["raw"].split(",")[5:]))),
}
OTHER = {2: "RTL11-003: memory model answers in the same cycle", 5: "Source hash check", 6: "Source hash check", 8: "Chapter 8 selector tests", 9: "Assertion a_code3 (internal signal)", 11: "Assertion a_address (internal signal)", 16: "RTL11-002 (internal signal)",
         19: "Assertions a_accept, a_supported_commits", 27: "RTL11-001 (internal fault inputs)", 35: "Review: the model imports no RTL", 36: "NB11-002", 37: "RTL11-005 defect table", 38: "ADR-CH11-001", 39: "Scope statement", 40: "Source hash check"}

def matrix(suites=("smoke", "directed", "boundary", "stops", "seeds", "campaign", "bulk")):
    R = [r for s in suites for r in rows(s)]; out = []
    for i in range(1, 41):
        h = f"HDS-CORE-{i:03d}"
        if i in OTHER: out.append(dict(requirement=h, signals="-", expected_signature="not a waveform claim", cases=0, violations=0, example="-", verified_by=OTHER[i])); continue
        sig, txt, stim, good = WAVE[i]; hit = [r for r in R if stim(r)]; wrong = [r for r in hit if not good(r)]; x = (wrong or hit or [None])[0]
        out.append(dict(requirement=h, signals=sig, expected_signature=txt, cases=len(hit), violations=len(wrong), example=f"{x['suite']}: {x['program']}, cycle {x['cycle']}" if x else "none", verified_by="waveform trace"))
    return out, len(R)

if __name__ == "__main__":
    out, n = matrix(); bad = 0
    for r in out:
        if r["verified_by"] == "waveform trace" and (r["violations"] or not r["cases"]): bad += 1; print("MISMATCH", r["requirement"], "cases", r["cases"], "violations", r["violations"], "first", r["example"])
    if len(out) != 40: bad += 1; print("MISMATCH requirements", len(out))
    if "-o" in sys.argv: write(out, sys.argv[-1], ("requirement", "signals", "expected_signature", "cases", "violations", "example", "verified_by"))
    w = sum(r["verified_by"] == "waveform trace" for r in out); print(f"{'FAIL' if bad else 'PASS'} requirements=40 shown in waveforms={w} other evidence={40 - w} trace rows={n}"); sys.exit(bad > 0)
