"""Value-level model of edurv32_core, used to predict connection defects. Not the oracle: results come from the Chapter 11 step model, schedule and requests from integration.py."""
from integration import *
DEFECTS17 = ("Commit rd from EX/MEM", "Forwarding selects A and B exchanged", "Removal of IF/ID not connected", "Stall has priority over stop and redirect", "Store data taken before forwarding", "Byte enable one cycle late", "Load value goes to the rd of ID/EX",
             "Memory request without the valid bit", "Commit trace shows the write before the permission", "EX/MEM forwarding carries the MEM/WB value", "IF/ID takes the next PC", "Reset not connected to MEM/WB")
class CorePipe(ControlPipe):
    def __init__(self, image, state, defect=None): super().__init__(image, state, None); self.c = DEFECTS17.index(defect) if defect else None; self.be = 0
    def cycle(self, _=True):
        s = self.s; D = self.c; I, E, A, W = self.l; f = dict(NEW, v=1, pc=s.pc, w=self.im.get(s.pc, 0)); m = memory_stage(A, s); stop = bool(A["v"] and not m["ok"]); ok = W["v"] and W["status"] == "supported"
        # ID
        d, c = decoded(I["w"]); u = USES.get(c, (0, 0)) if d["status"] != "illegal" else (0, 0); rs = (I["w"] >> 15 & 31, I["w"] >> 20 & 31); raw = [s.x[r] for r in rs]; by = [int(self.match(k, r, W["v"], W["status"] == "supported", W["rf"], W["rd"])) for k, r in zip(u, rs)]
        stall = bool(I["v"]) and any(self.match(k, r, E["v"], True, decoded(E["w"])[1] == "LOAD", E["rd"]) for k, r in zip(u, rs))
        # EX
        near = W["data"] if D == 9 else m["res"]; val = lambda sel, old: {0: old, 1: W["data"], 2: near}[sel]; fa = self.operand(E["rs"][0], E["use"][0], 0, m, W)[0]; fb = self.operand(E["rs"][1], E["use"][1], 0, m, W)[0]; x, y = (val(fb, E["a"]), val(fa, E["b"])) if D == 1 else (val(fa, E["a"]), val(fb, E["b"]))
        res, nxt = execute(E["w"], E["pc"], x, y); de, ce = decoded(E["w"]); take = ce in ("JAL", "JALR") or ce == "BRANCH" and TAKEN[de["name"]](x, y); turn = bool(E["v"] and take and nxt % 4 == 0 and not stop)
        a = dict(E, a=x, b=E["b"] if D == 4 else y, res=res, nxt=nxt); kif = stop or turn; kid = stop or turn; kex = stop; off = D == 3 and stall
        # MEM: one request
        go = bool(A["v"] and m["ok"]); we = int(go and m["store"]); req = int(go and (m["store"] or m["load"])); be = m["strobe"] if we else 0; out = [req, we, m["addr"] if req else 0, be, m["sdata"] if we else 0]
        if D == 5: out[3] = self.be
        if D == 7: da, ca = decoded(A["w"]); out[0] = int(ca in ("LOAD", "STORE")); out[1] = int(ca == "STORE")
        self.be = be
        if m["load"] and m["ok"]: m["data"] = load_value(m, m["word"])
        if D == 6 and m["load"]: m["rd"] = E["rd"]
        # WB
        rd = A["rd"] if D == 0 else W["rd"]; rf = int(ok and W["rf"] and rd > 0); shown = int(W["rf"]) if D == 8 else rf; q = None
        if W["v"]: q = dict(pc=W["pc"], instruction=W["w"], status=W["status"], next_pc=W["nxt"], rd_we=shown, rd=rd if shown else 0, rd_data=W["data"] if shown else 0, mem_read=W["read"], mem_write=int(ok and W["store"]), mem_addr=W["addr"] if W["read"] or ok and W["store"] else 0, mem_wstrb=W["strobe"] if ok and W["store"] else 0, mem_wdata=W["sdata"] if ok and W["store"] else 0)
        seen = [dict(f), I, dict(E, a=x, b=y), A, W]; sig = dict(stall=int(stall), fwd_a=fa, fwd_b=fb, wb_a=by[0], wb_b=by[1], redirect=int(turn), stop=int(stop), kill=kex << 2 | kid << 1 | kif, owner=E["pc"], target=nxt, we=shown, mw=int(ok and W["store"]), req=tuple(out))
        # clock edge
        if rf: s.x[rd] = W["data"]
        for i in range(4):
            if out[0] and out[1] and out[3] >> i & 1: s.b[u32(out[2] + i)] = out[4] >> 8 * i & 255
        now = s.pc; s.pc = A["pc"] if stop and not off else nxt if turn and not off else now if stall else u32(now + 4); hold = stall and (not kid or D == 2 or off)
        if D == 10: f["pc"] = s.pc
        e = dict(I, rd=I["w"] >> 7 & 31, a=W["data"] if by[0] else raw[0], b=W["data"] if by[1] else raw[1], rf=int(c not in (None, "STORE", "BRANCH")), rs=rs, use=u, v=int(I["v"] and not stall and not (kid and D != 2 and not off))); a["v"] = int(E["v"] and not kex); f["v"] = int(not (kif and not off))
        self.l = [I if hold else f, e, a, m]; return seen, q, sig
ORDER17 = ("control", "schedule", "source", "bundle", "request", "invariant", "architecture"); REQ = ("req", "we", "addr", "be", "wdata")
def first_failures17(prog, defect):
    """First difference of each checker, in the order in which the testbench compares."""
    im, regs, mem, pc, rows, n, end = prog; p = CorePipe(im, State(pc, regs, mem), defect); out = {}; k = 0; x = [0] * 32; [x.__setitem__(i, u32(v)) for i, v in regs.items() if i]; want = simulate17(im, rows, n)
    def see(c, cyc, stage, field, e, a):
        if e != a and c not in out: out[c] = (cyc, stage, field, e, a)
    for cyc, w in enumerate(want):
        o = w["stages"]; L, q, sig = p.cycle(); acc = [t is not None and t >= 0 for t in o]; own = lambda t: rows[t]["pc"] if t >= 0 else address(t)
        see("control", cyc, "EX", "redirect", int(w["redirect"]), sig["redirect"]); see("control", cyc, "MEM", "stop", int(w["stop"]), sig["stop"]); see("control", cyc, "EX", "kill", 7 if w["stop"] else 3 if w["redirect"] else 0, sig["kill"])
        if w["redirect"]: see("control", cyc, "EX", "owner_pc", rows[o[2]]["pc"], sig["owner"]); see("control", cyc, "EX", "target", rows[o[2]]["next_pc"], sig["target"])
        for i in range(1, 5): see("schedule", cyc, STAGES[i], "valid", int(o[i] is not None), L[i]["v"])
        see("schedule", cyc, "IF", "fetch_pc", own(o[0]), L[0]["pc"]); see("source", cyc, "ID", "stall", int(w["stall"]), sig["stall"])
        if acc[2] and L[2]["v"]: see("source", cyc, "EX", "fwd_a", CODE[w["ex"][0][0]], sig["fwd_a"]); see("source", cyc, "EX", "fwd_b", CODE[w["ex"][1][0]], sig["fwd_b"])
        if acc[1] and L[1]["v"] and not w["stall"]: see("source", cyc, "ID", "wb_rs1", int(w["wb"][0]), sig["wb_a"]); see("source", cyc, "ID", "wb_rs2", int(w["wb"][1]), sig["wb_b"])
        for i in range(1, 5):
            if o[i] is None or not L[i]["v"]: continue
            z = lambda f, e, a: see("bundle", cyc, STAGES[i], f, e, a); z("pc", own(o[i]), L[i]["pc"])
            if o[i] < 0: continue
            r = rows[o[i]]; c = CLASS.get(r["decoded"]["name"]); z("instr", r["instruction"], L[i]["w"])
            if i > 1: z("rd", r["instruction"] >> 7 & 31, L[i]["rd"])
            if i == 2: [z(n_, r[n_ + "_data"], L[i][v]) for n_, v, g in (("rs1", "a", reads(r)[0]), ("rs2", "b", reads(r)[1])) if g]
            if i == 3:
                if c in ("LOAD", "STORE"): z("result", r["ea"], L[i]["res"])
                elif r["rd_we"]: z("result", r["rd_data"], L[i]["res"])
                if c == "STORE" and reads(r)[1]: z("store_data", r["rs2_data"], L[i]["b"])
            if i == 4:
                if r["rd_we"]: z("data", r["rd_data"], L[i]["data"])
                z("next_pc", r["next_pc"], L[i]["nxt"])
        want_req = request(rows[o[3]]) if acc[3] else (0, 0, 0, 0, 0)
        for n_, e, a in zip(REQ, want_req, sig["req"]): see("request", cyc, "MEM", n_, e, a)
        if not L[4]["v"]: see("invariant", cyc, "WB", "rd_we", 0, sig["we"]); see("invariant", cyc, "WB", "store", 0, sig["mw"])
        if not L[3]["v"]: see("invariant", cyc, "MEM", "request", 0, sig["req"][0])
        if q:
            if k < n:
                for f in COMMIT: see("architecture", cyc, "WB", f, rows[k][f], q[f])
                if rows[k]["rd_we"]: x[rows[k]["rd"]] = rows[k]["rd_data"]
                for i in range(1, 32): see("architecture", cyc, "WB", "register_state", x[i], p.s.x[i])
            k += 1
    see("architecture", len(want) - 1, "WB", "commit_count", n, k); now = p.s.words()
    for a in sorted(set(end[1]) | set(now)): see("architecture", len(want) - 1, "WB", "final_memory", end[1].get(a, 0), now.get(a, 0))
    return out
