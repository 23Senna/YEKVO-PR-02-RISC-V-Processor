"""Value-level model of the Chapter 15 core, used to predict defects and programs outside the profile. Not the oracle:
correct results come from the Chapter 11 step model, correct timing and sources from availability.py."""
from availability import *
from pipe_model import ALU, EMPTY, IDLE, SCHEMA, STATUS, decoded, imm_of, row_text
DEFECTS = ("EX/MEM forwarding of rs1 disabled", "MEM/WB has priority over EX/MEM", "Load-use stall disabled", "IF/ID not held during a stall", "No empty slot during a stall", "x0 accepted as producer",
           "Unused rs field taken as source", "Producer in an empty slot accepted", "Store data not forwarded", "Store bytes not given to the next load", "Write-back value not given to ID")
NEW = dict(EMPTY, rs=(0, 0), use=(0, 0))
def execute(w, pc, x, y):
    d, c = decoded(w); im = imm_of(w); nxt = u32(pc + 4); res = 0; n = d["name"]
    if c == "OP": res = ALU[n](x, y)
    elif c == "OP-IMM": res = ALU[{"sltiu": "sltu"}.get(n, n[:-1])](x, im)
    elif c == "LUI": res = im
    elif c == "AUIPC": res = pc + im
    elif c in ("LOAD", "STORE"): res = x + im
    elif c in ("JAL", "JALR"): res = nxt; nxt = u32(pc + im) if c == "JAL" else u32(x + im) & ~1
    elif c == "BRANCH" and TAKEN[n](x, y): nxt = u32(pc + im)
    return u32(res), nxt
def memory_stage(A, s):
    """Final status, load value and prepared store of the instruction in MEM."""
    d, c = decoded(A["w"]); st = d["status"]; r = A["res"]; z = SIZE.get(d["name"], 1)
    if c in ("LOAD", "STORE") and r % z: st = "access_misaligned"
    elif st == "supported" and A["nxt"] % 4: st = "target_misaligned"
    ok = st == "supported"; word = [s.b.get(u32((r & ~3) + i), 0) for i in range(4)]
    return dict(A, status=st, rf=int(ok and bool(A["rf"])), nxt=A["nxt"] if ok else A["pc"], addr=r & ~3, store=int(ok and c == "STORE"), strobe=((1 << z) - 1) << r % 4 & 15 if c == "STORE" else 0, sdata=(A["b"] % 256 ** z) << 8 * (r % 4) if c == "STORE" else 0, data=r, read=int(ok and c == "LOAD" and A["v"]), word=word, load=int(c == "LOAD"), ok=ok)
def load_value(m, word):
    n = decoded(m["w"])[0]["name"]; z = SIZE[n]; o = m["res"] % 4; v = sum(word[(o + i) % 4] << 8 * i for i in range(z)); return u32(v - (1 << 8 * z) if n in ("lb", "lh") and v >> (8 * z - 1) else v)
class HazardPipe:
    def __init__(self, image, state, defect=None): self.im = image; self.s = state; self.k = defect; self.l = [dict(NEW) for _ in range(4)]; self.n = 0
    def is_(self, i): return self.k == DEFECTS[i]
    def match(self, use, rs, v, ok, w, rd): return bool(use and (v or self.is_(7)) and ok and w and (rd or self.is_(5)) and rd == rs)
    def operand(self, rs, use, raw, m, W, forward=True):
        y = self.match(use, rs, m["v"], m["ok"], m["rf"] or m["load"], m["rd"]) and forward; o = self.match(use, rs, W["v"], W["status"] == "supported", W["rf"], W["rd"])
        if self.is_(1) and o: return 1, W["data"]
        if y: return (0, raw) if m["load"] else (2, m["res"])
        return (1, W["data"]) if o else (0, raw)
    def cycle(self, slot):
        """slot: True for an instruction in IF. Returns (stages, commit record or None, signals of this cycle)."""
        s = self.s; I, E, A, W = self.l; f = dict(NEW, v=int(slot), pc=s.pc, w=self.im.get(s.pc, 0) if slot else IDLE, n=self.n if slot else None); m = memory_stage(A, s)
        # ID
        d, c = decoded(I["w"]); u = USES.get(c, (0, 0)) if d["status"] != "illegal" else (0, 0); u = (1, 1) if self.is_(6) else u; rs = (I["w"] >> 15 & 31, I["w"] >> 20 & 31); raw = [s.x[r] for r in rs]; by = [int(self.match(k, r, W["v"], W["status"] == "supported", W["rf"], W["rd"]) and not self.is_(10)) for k, r in zip(u, rs)]
        ld = decoded(E["w"])[1] == "LOAD"; stall = bool(I["v"]) and not self.is_(2) and any(self.match(k, r, E["v"], True, ld, E["rd"]) for k, r in zip(u, rs))
        e = dict(I, rd=I["w"] >> 7 & 31, a=W["data"] if by[0] else raw[0], b=W["data"] if by[1] else raw[1], rf=int(c not in (None, "STORE", "BRANCH")), rs=rs, use=u); e["v"] = int(I["v"] and not (stall and not self.is_(4)))
        if not e["v"]: e["n"] = None
        # EX
        fa, x = self.operand(E["rs"][0], E["use"][0], E["a"], m, W, not self.is_(0)); fb, y = self.operand(E["rs"][1], E["use"][1], E["b"], m, W); res, nxt = execute(E["w"], E["pc"], x, y); a = dict(E, a=x, b=E["b"] if self.is_(8) else y, res=res, nxt=nxt)
        # WB
        q = None; ok = W["v"] and W["status"] == "supported"; we = int(ok and W["rf"] and W["rd"] > 0); mw = int(ok and W["store"])
        if W["v"]: q = dict(pc=W["pc"], instruction=W["w"], status=W["status"], next_pc=W["nxt"], rd_we=we, rd=W["rd"] if we else 0, rd_data=W["data"] if we else 0, mem_read=W["read"], mem_write=mw, mem_addr=W["addr"] if W["read"] or mw else 0, mem_wstrb=W["strobe"] if mw else 0, mem_wdata=W["sdata"] if mw else 0, n=W["n"])
        # MEM: a store in WB gives its bytes to a load of the same word
        hit = int(m["read"] and mw and W["addr"] == m["addr"]); word = [W["sdata"] >> 8 * i & 255 if hit and W["strobe"] >> i & 1 and not self.is_(9) else m["word"][i] for i in range(4)]
        if m["load"] and m["ok"]: m["data"] = load_value(m, word)
        seen = [f, I, dict(E, a=x, b=y), A, W]; sig = dict(stall=int(stall), fwd_a=fa, fwd_b=fb, wb_a=by[0], wb_b=by[1], store=hit)
        # clock edge
        if we: s.x[W["rd"]] = W["data"]
        for i in range(4):
            if mw and W["strobe"] >> i & 1: s.b[u32(W["addr"] + i)] = W["sdata"] >> 8 * i & 255
        s.pc = W["nxt"] if W["v"] and W["nxt"] != u32(W["pc"] + 4) else u32(s.pc + 4) if slot and not stall else s.pc; self.n += bool(slot and not stall)
        self.l = [I if stall and not self.is_(3) else f, e, a, m]; return seen, q, sig
    def run(self, items):
        """items: what the environment puts into IF. An item stays while the pipeline waits. Runs until everything is empty."""
        out = []; i = 0
        while i < len(items) or any(x["v"] for x in self.l): r = self.cycle(i < len(items) and bool(items[i])); out.append(r); i += not r[2]["stall"]
        out.append(self.cycle(False)); return out
COMMIT = ("pc", "instruction", "status", "next_pc", "rd_we", "rd", "rd_data", "mem_read", "mem_write", "mem_wstrb", "mem_addr", "mem_wdata")
ORDER = ("schedule", "source", "bundle", "architecture")
def first_failures(prog, defect):
    """First difference of each checker. The inputs of IF follow the correct schedule, as in the testbench."""
    im, regs, mem, pc, rows, slots = prog; want = simulate(rows, slots); p = HazardPipe(im, State(pc, regs, mem), defect); out = {}; k = 0; x = [0] * 32; [x.__setitem__(i, u32(v)) for i, v in regs.items() if i]
    def see(c, cyc, stage, field, e, a):
        if e != a and c not in out: out[c] = (cyc, stage, field, e, a)
    for cyc, w in enumerate(want):
        o = w["stages"]; L, q, sig = p.cycle(o[0] is not None)
        for i in range(1, 5): see("schedule", cyc, STAGES[i], "valid", int(o[i] is not None), L[i]["v"])
        if o[0] is not None: see("schedule", cyc, "IF", "fetch_pc", rows[o[0]]["pc"], L[0]["pc"])
        see("source", cyc, "ID", "stall", int(w["stall"]), sig["stall"])
        if o[2] is not None and L[2]["v"]: see("source", cyc, "EX", "fwd_a", CODE[w["ex"][0][0]], sig["fwd_a"]); see("source", cyc, "EX", "fwd_b", CODE[w["ex"][1][0]], sig["fwd_b"])
        if o[1] is not None and L[1]["v"] and not w["stall"]: see("source", cyc, "ID", "wb_rs1", int(w["wb"][0]), sig["wb_a"]); see("source", cyc, "ID", "wb_rs2", int(w["wb"][1]), sig["wb_b"])
        if o[3] is not None and L[3]["v"]: see("source", cyc, "MEM", "store_to_load", int(w["store"]), sig["store"])
        for i in range(1, 5):
            if o[i] is None or not L[i]["v"]: continue
            r = rows[o[i]]; c = CLASS.get(r["decoded"]["name"]); z = lambda f, e, a: see("bundle", cyc, STAGES[i], f, e, a); z("pc", r["pc"], L[i]["pc"]); z("instr", r["instruction"], L[i]["w"])
            if i > 1: z("rd", r["instruction"] >> 7 & 31, L[i]["rd"])
            if i == 2: [z(n, r[n + "_data"], L[i][v]) for n, v, g in (("rs1", "a", reads(r)[0]), ("rs2", "b", reads(r)[1])) if g]
            if i == 3:
                if c in ("LOAD", "STORE"): z("result", r["ea"], L[i]["res"])
                elif r["rd_we"]: z("result", r["rd_data"], L[i]["res"])
                if c == "STORE" and reads(r)[1]: z("store_data", r["rs2_data"], L[i]["b"])
            if i == 4:
                if r["rd_we"]: z("data", r["rd_data"], L[i]["data"])
                if r["mem_write"]: z("store_addr", r["mem_addr"], L[i]["addr"]); z("store_data", r["mem_wdata"], L[i]["sdata"]); z("store_strobe", r["mem_wstrb"], L[i]["strobe"])
                z("next_pc", r["next_pc"], L[i]["nxt"])
        if q:
            if k < len(rows):
                for f in COMMIT: see("architecture", cyc, "WB", f, rows[k][f], q[f])
                if rows[k]["rd_we"]: x[rows[k]["rd"]] = rows[k]["rd_data"]
            k += 1
        if (q or o[4] is not None) and k:
            for i in range(1, 32): see("architecture", cyc, "WB", "register_state", x[i], p.s.x[i])
    see("architecture", len(want) - 1, "WB", "commit_count", len(rows), k); return out
