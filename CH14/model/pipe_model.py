"""Value-level model of the five stages, used to study defects and programs outside the profile. It is not the oracle:
correct results come from the Chapter 11 step model, correct timing from pipe_schedule.py."""
from hazard_profile import *
from pipe_schedule import *
from step_model import ALU, SCHEMA, STATUS, row_text
IDLE = 0x001F8F93                     # addi x31,x31,1: a legal instruction on the memory input while the slot is empty
EMPTY = dict(v=0, pc=0, w=0, n=None, rd=0, a=0, b=0, rf=0, res=0, nxt=0, tm=0, strobe=0, sdata=0, addr=0, store=0, data=0, status="illegal", read=0)
DEFECTS = ("IF/ID valid not reset", "ID/EX rd held from the previous token", "EX/MEM write control from the younger token", "MEM/WB valid one cycle late", "Empty WB slot may write", "Store strobe of the next token", "Commit PC of the next token",
           "Target status dropped at EX/MEM", "MEM/WB rd from the ID/EX register", "MEM/WB rd from the decoder", "MEM/WB bundle one cycle late")
sx = lambda v, k: v - (1 << k) if v >> (k - 1) & 1 else v
def decoded(w): d = decode(w); return d, CLASS.get(d["name"])
def imm_of(w):
    d, c = decoded(w); return None if c in (None, "OP") else sx(w >> 20, 12) % M if OPS[d["name"]][0] == "SH" else u32(d["imm"])

class Pipe:
    def __init__(self, image, state, defect=None): self.im = image; self.s = state; self.k = defect; self.l = [dict(EMPTY) for _ in range(4)]; self.late = [dict(EMPTY), dict(EMPTY)]; self.n = 0
    def reset(self): keep = self.l[0]; self.l = [dict(EMPTY) for _ in range(4)]; self.s.pc = 0; self.l[0] = keep if self.k == DEFECTS[0] else self.l[0]
    def cycle(self, fetch):
        """One clock cycle: returns (stages as seen in this cycle, commit record or None), then updates everything at once."""
        s, k = self.s, self.k; I, E, A, W = self.l; f = dict(EMPTY, v=int(fetch), pc=s.pc, w=self.im.get(s.pc, 0) if fetch else IDLE, n=self.n if fetch else None); self.n += bool(fetch)
        # ID
        d, c = decoded(I["w"]); e = dict(I, rd=I["w"] >> 7 & 31, a=s.x[I["w"] >> 15 & 31], b=s.x[I["w"] >> 20 & 31], rf=int(c not in (None, "STORE", "BRANCH")))
        if k == DEFECTS[1]: e["rd"] = E["rd"]
        # EX
        a = dict(E); d, c = decoded(E["w"]); x, y, im, pc = E["a"], E["b"], imm_of(E["w"]), E["pc"]; nxt = u32(pc + 4); res = 0
        if c == "OP": res = ALU[d["name"]](x, y)
        elif c == "OP-IMM": res = ALU[{"sltiu": "sltu"}.get(d["name"], d["name"][:-1])](x, im)
        elif c == "LUI": res = im
        elif c == "AUIPC": res = pc + im
        elif c in ("LOAD", "STORE"): res = x + im
        elif c in ("JAL", "JALR"): res = nxt; nxt = u32(pc + im) if c == "JAL" else u32(x + im) & ~1
        elif c == "BRANCH" and TAKEN[d["name"]](x, y): nxt = u32(pc + im)
        a.update(res=u32(res), nxt=nxt, tm=int(nxt % 4 > 0))
        if k == DEFECTS[2]: a["rf"] = e["rf"]
        if k == DEFECTS[7]: a["tm"] = 0
        # MEM
        m = dict(A); d, c = decoded(A["w"]); st = d["status"]; r = A["res"]; z = SIZE.get(d["name"], 1)
        if c in ("LOAD", "STORE") and r % z: st = "access_misaligned"
        elif st == "supported" and A["tm"]: st = "target_misaligned"
        ok = st == "supported"; m.update(status=st, rf=int(ok and bool(A["rf"])), nxt=A["nxt"] if ok else A["pc"], addr=r & ~3, store=int(ok and c == "STORE"), strobe=((1 << z) - 1) << r % 4 & 15 if c == "STORE" else 0, sdata=(A["b"] % 256 ** z) << 8 * (r % 4) if c == "STORE" else 0, data=r, read=int(ok and c == "LOAD" and A["v"]))
        if c == "LOAD" and ok: v = s.load(r, z); m["data"] = u32(v - (1 << 8 * z) if d["name"] in ("lb", "lh") and v >> (8 * z - 1) else v)
        if k == DEFECTS[8]: m["rd"] = E["rd"]
        if k == DEFECTS[9]: m["rd"] = e["rd"]
        # WB
        q = None; ok = W["status"] == "supported"; we = int(ok and W["rf"] and W["rd"] > 0 and (W["v"] or k == DEFECTS[4])); mw = int(ok and W["store"] and W["v"]); strobe = (m["strobe"] if k == DEFECTS[5] else W["strobe"]) if mw else 0
        if W["v"] or we: q = dict(pc=A["pc"] if k == DEFECTS[6] else W["pc"], instruction=W["w"], status=W["status"] if W["v"] else "none", next_pc=W["nxt"], rd_we=we, rd=W["rd"] if we else 0, rd_data=W["data"] if we else 0, mem_read=W["read"], mem_write=mw, mem_addr=W["addr"] if W["read"] or mw else 0, mem_wstrb=strobe, mem_wdata=W["sdata"] if mw else 0, valid=W["v"], n=W["n"])
        seen = [f, I, E, A, W]
        # clock edge
        if we: s.x[W["rd"]] = W["data"]
        for i in range(4):
            if mw and strobe >> i & 1: s.b[u32(W["addr"] + i)] = W["sdata"] >> 8 * i & 255
        s.pc = W["nxt"] if W["v"] and W["nxt"] != u32(W["pc"] + 4) else u32(s.pc + 4) if fetch else s.pc
        new = dict(m, v=self.late[0]["v"]) if k == DEFECTS[3] else dict(self.late[1]) if k == DEFECTS[10] else m; self.late = [dict(A), m]; self.l = [f, e, a, new]; return seen, q
    def run(self, fetch):
        """fetch: list of true/false. Runs until the pipeline is empty, and one cycle more. Returns rows of (stages, commit)."""
        return [self.cycle(bool(f) if f is not None else False) for f in [*[x is not None and x is not False for x in fetch], False, False, False, False, False]]

COMMIT = ("pc", "instruction", "status", "next_pc", "rd_we", "rd", "rd_data", "mem_read", "mem_write", "mem_wstrb", "mem_addr", "mem_wdata")
def first_failures(prog, defect):
    """First difference that each checker sees: schedule (valid bits), bundle (fields of the expected token), invariant (effect of an empty slot), architecture (commits in order)."""
    im, regs, mem, pc, rows, slots = prog; occ = occupancy(fetch_list(slots)) + [[None] * 5]; p = Pipe(im, State(pc, regs, mem), defect); out = {}; nextrow = 0
    def see(c, cyc, stage, field, e, a):
        if e != a and c not in out: out[c] = (cyc, stage, field, e, a)
    for cyc, (o, (L, q)) in enumerate(zip(occ, p.run(fetch_list(slots)))):
        for i in range(1, 5): see("schedule", cyc, STAGES[i], "valid", int(o[i] is not None), L[i]["v"])
        for i in range(1, 5):
            if o[i] is None or not L[i]["v"]: continue
            r = rows[o[i]]; u = sources(r["decoded"]); c = CLASS.get(r["decoded"]["name"]); z = lambda f, e, a: see("bundle", cyc, STAGES[i], f, e, a); z("pc", r["pc"], L[i]["pc"]); z("instr", r["instruction"], L[i]["w"])
            if i > 1: z("rd", r["instruction"] >> 7 & 31, L[i]["rd"])
            if i == 2 and r["status"] != "deferred" and r["status"] != "illegal":
                if r["decoded"]["rs1"] in u: z("rs1", r["rs1_data"], L[i]["a"])
                if r["decoded"]["rs2"] in u: z("rs2", r["rs2_data"], L[i]["b"])
            if i == 3:
                if c in ("LOAD", "STORE"): z("result", r["ea"], L[i]["res"])
                elif r["rd_we"]: z("result", r["rd_data"], L[i]["res"])
            if i == 4:
                if r["rd_we"]: z("data", r["rd_data"], L[i]["data"])
                if r["mem_write"]: z("store_addr", r["mem_addr"], L[i]["addr"]); z("store_data", r["mem_wdata"], L[i]["sdata"]); z("store_strobe", r["mem_wstrb"], L[i]["strobe"])
                z("next_pc", r["next_pc"], L[i]["nxt"])
        if q and not q["valid"]: see("invariant", cyc, "WB", "rd_we", 0, q["rd_we"])
        if q and q["valid"]:
            if nextrow < len(rows):
                for f in COMMIT: see("architecture", cyc, "WB", f, rows[nextrow][f], q[f])
            nextrow += 1
    see("architecture", len(occ), "WB", "commit_count", len(rows), nextrow); return out
