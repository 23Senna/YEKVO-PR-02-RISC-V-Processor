"""Value-level model of the Chapter 16 core, used to predict defects. Not the oracle: results come from the Chapter 11 step model, schedule and authority from authority.py."""
from authority import *
DEFECTS16 = ("Instruction in ID not removed by a redirect", "Instruction in IF not removed by a redirect", "PC does not take the target", "Not-taken branch also redirects", "Redirect from an empty slot", "Target of another instruction", "Stall has priority over removal",
             "Redirect although an older instruction stops", "Instruction in EX not removed by a stop", "Removed instruction writes the register file", "Removed store writes memory", "Owner of the redirect is removed too")
class ControlPipe(HazardPipe):
    def __init__(self, image, state, defect=None): super().__init__(image, state, None); self.d = DEFECTS16.index(defect) if defect else None
    def cycle(self, slot):
        s = self.s; D = self.d; I, E, A, W = self.l; f = dict(NEW, v=int(slot), pc=s.pc, w=self.im.get(s.pc, 0) if slot else IDLE); m = memory_stage(A, s); stop = bool(A["v"] and not m["ok"])
        # ID
        d, c = decoded(I["w"]); u = USES.get(c, (0, 0)) if d["status"] != "illegal" else (0, 0); rs = (I["w"] >> 15 & 31, I["w"] >> 20 & 31); raw = [s.x[r] for r in rs]; by = [int(self.match(k, r, W["v"], W["status"] == "supported", W["rf"], W["rd"])) for k, r in zip(u, rs)]
        ld = decoded(E["w"])[1] == "LOAD"; stall = bool(I["v"]) and any(self.match(k, r, E["v"], True, ld, E["rd"]) for k, r in zip(u, rs))
        # EX
        fa, x = self.operand(E["rs"][0], E["use"][0], E["a"], m, W); fb, y = self.operand(E["rs"][1], E["use"][1], E["b"], m, W); res, nxt = execute(E["w"], E["pc"], x, y); a = dict(E, a=x, b=y, res=res, nxt=nxt); de, ce = decoded(E["w"])
        take = ce in ("JAL", "JALR") or ce == "BRANCH" and (TAKEN[de["name"]](x, y) or D == 3); turn = bool((E["v"] or D == 4) and take and nxt % 4 == 0 and (not stop or D == 7)); target = A["nxt"] if D == 5 else nxt
        kif = stop or turn and D != 1; kid = stop or turn and D != 0; kex = stop and D != 8 or turn and D == 11
        # WB
        q = None; ok = W["v"] and W["status"] == "supported"; we = int((ok or D == 9) and W["rf"] and W["rd"] > 0); mw = int((ok or D == 10) and W["store"])
        if W["v"]: q = dict(pc=W["pc"], instruction=W["w"], status=W["status"], next_pc=W["nxt"], rd_we=we, rd=W["rd"] if we else 0, rd_data=W["data"] if we else 0, mem_read=W["read"], mem_write=mw, mem_addr=W["addr"] if W["read"] or mw else 0, mem_wstrb=W["strobe"] if mw else 0, mem_wdata=W["sdata"] if mw else 0)
        hit = int(m["read"] and mw and W["addr"] == m["addr"]); word = [W["sdata"] >> 8 * i & 255 if hit and W["strobe"] >> i & 1 else m["word"][i] for i in range(4)]
        if m["load"] and m["ok"]: m["data"] = load_value(m, word)
        seen = [f, I, dict(E, a=x, b=y), A, W]; sig = dict(stall=int(stall), fwd_a=fa, fwd_b=fb, wb_a=by[0], wb_b=by[1], store=hit, redirect=int(turn), stop=int(stop), kill=kex << 2 | kid << 1 | kif, owner=E["pc"], target=target, we=we, mw=mw)
        # clock edge
        if we: s.x[W["rd"]] = W["data"]
        for i in range(4):
            if mw and W["strobe"] >> i & 1: s.b[u32(W["addr"] + i)] = W["sdata"] >> 8 * i & 255
        pc = s.pc if stall or not slot else u32(s.pc + 4); pc = target if turn and D != 2 else pc; s.pc = A["pc"] if stop else pc
        e = dict(I, rd=I["w"] >> 7 & 31, a=W["data"] if by[0] else raw[0], b=W["data"] if by[1] else raw[1], rf=int(c not in (None, "STORE", "BRANCH")), rs=rs, use=u, v=int(I["v"] and not stall and not kid)); a["v"] = int(E["v"] and not kex); f["v"] = int(slot and not kif)
        self.l = [I if stall and (not kid or D == 6) else f, e, a, m]; return seen, q, sig
ORDER16 = ("control", "schedule", "source", "bundle", "invariant", "architecture")
def first_failures16(prog, defect):
    """First difference of each checker, in the order in which the testbench compares. The inputs of IF follow the correct schedule."""
    im, regs, mem, pc, rows, gaps = prog[:6]; want = simulate16(im, rows, gaps); p = ControlPipe(im, State(pc, regs, mem), defect); out = {}; k = 0; x = [0] * 32; [x.__setitem__(i, u32(v)) for i, v in regs.items() if i]
    def see(c, cyc, stage, field, e, a):
        if e != a and c not in out: out[c] = (cyc, stage, field, e, a)
    for cyc, w in enumerate(want):
        o = w["stages"]; L, q, sig = p.cycle(o[0] is not None); acc = [t is not None and t >= 0 for t in o]; own = lambda t: rows[t]["pc"] if t >= 0 else address(t)
        see("control", cyc, "EX", "redirect", int(w["redirect"]), sig["redirect"]); see("control", cyc, "MEM", "stop", int(w["stop"]), sig["stop"]); see("control", cyc, "EX", "kill", 7 if w["stop"] else 3 if w["redirect"] else 0, sig["kill"])
        if w["redirect"]: see("control", cyc, "EX", "owner_pc", rows[o[2]]["pc"], sig["owner"]); see("control", cyc, "EX", "target", rows[o[2]]["next_pc"], sig["target"])
        for i in range(1, 5): see("schedule", cyc, STAGES[i], "valid", int(o[i] is not None), L[i]["v"])
        if o[0] is not None: see("schedule", cyc, "IF", "fetch_pc", own(o[0]), L[0]["pc"])
        see("source", cyc, "ID", "stall", int(w["stall"]), sig["stall"])
        if acc[2] and L[2]["v"]: see("source", cyc, "EX", "fwd_a", CODE[w["ex"][0][0]], sig["fwd_a"]); see("source", cyc, "EX", "fwd_b", CODE[w["ex"][1][0]], sig["fwd_b"])
        if acc[1] and L[1]["v"] and not w["stall"]: see("source", cyc, "ID", "wb_rs1", int(w["wb"][0]), sig["wb_a"]); see("source", cyc, "ID", "wb_rs2", int(w["wb"][1]), sig["wb_b"])
        if acc[3] and L[3]["v"]: see("source", cyc, "MEM", "store_to_load", int(w["store"]), sig["store"])
        for i in range(1, 5):
            if o[i] is None or not L[i]["v"]: continue
            z = lambda f, e, a: see("bundle", cyc, STAGES[i], f, e, a); z("pc", own(o[i]), L[i]["pc"])
            if o[i] < 0: continue
            r = rows[o[i]]; c = CLASS.get(r["decoded"]["name"]); z("instr", r["instruction"], L[i]["w"])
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
        if not L[4]["v"]: see("invariant", cyc, "WB", "rd_we", 0, sig["we"]); see("invariant", cyc, "WB", "mem_write", 0, sig["mw"])
        if q:
            if k < len(rows):
                for f in COMMIT: see("architecture", cyc, "WB", f, rows[k][f], q[f])
                if rows[k]["rd_we"]: x[rows[k]["rd"]] = rows[k]["rd_data"]
            k += 1
        if (q or o[4] is not None) and k:
            for i in range(1, 32): see("architecture", cyc, "WB", "register_state", x[i], p.s.x[i])
    see("architecture", len(want) - 1, "WB", "commit_count", len(rows), k); last = prog[6].words() if len(prog) > 6 else {}; now = p.s.words()
    for a in sorted(set(last) | set(now)): see("architecture", len(want) - 1, "WB", "final_memory", last.get(a, 0), now.get(a, 0))
    return out
