import importlib.util
from pathlib import Path
_s = importlib.util.spec_from_file_location("t15", Path(__file__).resolve().parents[1] / "CH15/tests.py"); T15 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T15); T14, T11, m, sva = T15.T14, T15.T11, T15.m, T15.sva
SEED = 20270101
PRE = [["python3", "CH16/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH16/model"], ["python3", "CH16/toolchain/isa_check.py"]]
POST = [("RTL16-005", "schedule, authority and coverage, python", ["python3", "CH16/toolchain/trace_check.py"]), ("RTL16-005 Defects", "first difference of each checker, icarus", ["python3", "CH16/toolchain/checkers.py"])]
R, B, V = "CH16/rtl/edurv32_", "CH16/tb/", "CH16/sva/"; RQ, KG, FN, C = (R + x + ".sv" for x in ("redirect_qualify", "kill_gen", "flow_next", "control_core"))
SRC = [x for x in T15.SRC if x != T15.C] + [RQ, KG, FN, C]; TB, RT, BL = T14.MEMS + [B + "tb_control.sv"], T14.MEMS + [B + "tb_control_reset.sv"], [B + "tb_control_blocks.sv"]
SVA = [V + "control_sva.sv", V + "ledger_sva.sv", "CH14/sva/pipe_reg_sva.sv", "CH14/sva/pipe_gate_sva.sv"] + [x for x in T11.SVA if x != "CH11/sva/core_sva.sv"]
W = ["clk", "rst_n", "sv", "ia", "stall", "turn", "tgt", "halt", "kill", "cpc", "we", "rd", "wb", "mw", "wa", "md", "st"]
# the twelve predicted defects, same order as CH16/expected/mutations.csv
D1 = m("Instruction in ID not removed by a redirect", "assign kill_id_o = redirect_i || stop_i;", "assign kill_id_o = stop_i;", KG)
D2 = m("Instruction in IF not removed by a redirect", "assign kill_if_o = redirect_i || stop_i;", "assign kill_if_o = stop_i;", KG)
D3 = m("PC does not take the target", "    if (redirect_i) next_pc_o = target_i;\n", "", FN)
D4 = m("Not-taken branch also redirects", ".candidate_i(flow_taken)", ".candidate_i(flow_taken || id_ex_q.is_branch)", C)
D5 = m("Redirect from an empty slot", "= valid_i && permitted_i", "= permitted_i", RQ)
D6 = m("Target of another instruction", ".target_i(flow_next_pc)", ".target_i(ex_mem_q.next_pc)", C)
D7 = m("Stall has priority over removal", "= !stall_i || kill_id_i;", "= !stall_i;", FN)
D8 = m("Redirect although an older instruction stops", " && !older_stop_i", "", RQ)
D9 = m("Instruction in EX not removed by a stop", "assign kill_ex_o = stop_i;", "assign kill_ex_o = 1'b0;", KG)
D10 = m("Removed instruction writes the register file", ".rf_we_o(rf_we), .mem_we_o(dmem_write_o)\n  );", ".rf_we_o(), .mem_we_o(dmem_write_o)\n  );\n  assign rf_we = mem_wb_q.rf_write && mem_wb_q.rd != 5'd0;", C)
D11 = m("Removed store writes memory", ".mem_we_o(dmem_write_o)\n  );", ".mem_we_o()\n  );\n  assign dmem_write_o = mem_wb_q.store;", C)
D12 = m("Owner of the redirect is removed too", "assign kill_ex_o = stop_i;", "assign kill_ex_o = stop_i || redirect_i;", KG)
CAMPAIGN = [D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D11, D12]
perm = m("Misaligned target also redirects", " && !ex_mem_d.target_misaligned)", ")", C); nperm = m("Permission not checked", "valid_i && permitted_i", "valid_i", RQ); cand = m("Decision not checked", " && candidate_i", "", RQ)
order = m("Redirect has priority over a stop", "    if (redirect_i) next_pc_o = target_i;\n    if (stop_i)     next_pc_o = stop_pc_i;", "    if (stop_i)     next_pc_o = stop_pc_i;\n    if (redirect_i) next_pc_o = target_i;", FN); late = m("Stall has priority over a redirect for the PC", "    if (stall_i)    next_pc_o = pc_i;\n    if (redirect_i) next_pc_o = target_i;", "    if (redirect_i) next_pc_o = target_i;\n    if (stall_i)    next_pc_o = pc_i;", FN)
both = m("Removed instruction still goes to EX", "!stall_i && !kill_id_i", "!stall_i", FN); noclear = m("Reset does not clear ID/EX valid", ".W($bits(id_ex_d) + 12)) u_id_ex (\n    .clk_i(clk_i), .rst_ni(rst_ni)", ".W($bits(id_ex_d) + 12)) u_id_ex (\n    .clk_i(clk_i), .rst_ni(1'b1)", C)
def prog(i, suite, mut, **k): return dict(dict(id=i, src=SRC, tb=TB, sva=SVA, top="tb_control", plus=["+SUITE=" + suite], synth="edurv32_control_core", waves=W, keep=[f"trace_{suite}_rtl.csv", f"stages_{suite}_rtl.csv"], mutants=mut, nosynth=True), **k)
ALLB = [RQ, KG, FN]; blk = lambda i, src, top, synth, waves, mut: dict(id=i, src=src, tb=[x for x in ALLB if x not in src] + BL, sva=[], top=top, synth=synth, waves=waves, mutants=mut)
TESTS = [
 blk("RTL16-001", [RQ], "tb_redirect", "edurv32_redirect_qualify", ["f", "pc", "t", "r", "e", "opc", "tgt"], [D5, D8, nperm, cand]),
 blk("RTL16-002", [KG], "tb_kill", "edurv32_kill_gen", ["occ", "a", "ki", "kd", "kx", "e"], [D1, D2, D9, D12]),
 blk("RTL16-003", [KG, FN], "tb_flow_next", "edurv32_flow_next", ["f", "pc", "t", "own", "n", "en", "o", "e"], [D3, D7, order, late, both]),
 prog("RTL16-003 Cases", "cases", [D7, D1, sva(D7)]),
 prog("RTL16-004", "owners", [D10, D11, sva(D10), sva(D11), sva(D1)]),
 prog("RTL16-005", "flow", [D1, D3, sva(D6)], nosynth=False),
 prog("RTL16-005 Boundary", "boundary", [D9, perm, sva(D5), sva(D12)]),
 dict(prog("RTL16-005 Reset", "golden", [noclear, sva(noclear)]), tb=RT, top="tb_control_reset", keep=["reset_depth_rtl.csv"]),
 prog("RTL16-005 Flow, empty slots", "flow_gaps", [D2, D4]),
 prog("RTL16-005 Chapter 15 programs", "old15", [D4]), prog("RTL16-005 Chapter 15 stores", "old_store", [T15.addr | {"file": C}]), prog("RTL16-005 Chapter 15 random", "dense", [D12]), prog("RTL16-005 Chapter 14 programs", "old14", [D2]), prog("RTL16-005 Chapter 11 random", "bulk", [D3]), prog("RTL16-005 Far addresses", "old_far", [D12]),
 prog("RTL16-005 Defects", "campaign", [*CAMPAIGN, *map(sva, (D2, D4, D7, D8, D9))]),
 prog("HDS16-001", "golden", [D1, D10, sva(D1)]),
 prog("ISA16 Programs", "isa", [D1, D4, D11, D12]),
]
