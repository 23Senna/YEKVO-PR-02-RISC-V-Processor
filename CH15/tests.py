import importlib.util
from pathlib import Path
_s = importlib.util.spec_from_file_location("t14", Path(__file__).resolve().parents[1] / "CH14/tests.py"); T14 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T14); T11, m, sva = T14.T11, T14.m, T14.sva
SEED = 20270102
PRE = [["python3", "CH15/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH15/model"], ["python3", "CH15/toolchain/isa_check.py"]]
POST = [("RTL15-005", "schedule, sources and coverage, python", ["python3", "CH15/toolchain/trace_check.py"]), ("RTL15-005 Defects", "first difference of each checker, icarus", ["python3", "CH15/toolchain/checkers.py"])]
R, B, V = "CH15/rtl/edurv32_", "CH15/tb/", "CH15/sva/"; SU, HC, FS, OM, SC, SF, C = (R + x + ".sv" for x in ("source_use", "hazard_compare", "forward_select", "operand_mux", "stall_control", "store_forward", "hazard_core"))
SRC = [x for x in T14.SRC if x not in (T14.C, T14.FR)] + [SU, HC, FS, OM, SC, SF, C]; TB, RT, BL = T14.MEMS + [B + "tb_hazard.sv"], T14.MEMS + [B + "tb_hazard_reset.sv"], [B + "tb_hazard_blocks.sv"]
BASE = [V + "hazard_sva.sv", "CH14/sva/pipe_reg_sva.sv", "CH14/sva/pipe_gate_sva.sv"] + [x for x in T11.SVA if x != "CH11/sva/core_sva.sv"]; SVA = BASE + [V + "flow_profile_sva.sv"]
W = ["clk", "rst_n", "sv", "ia", "stall", "fa", "fb", "sld", "cpc", "we", "rd", "wb", "mw", "wa", "md", "st"]
# the eleven predicted defects, same order as CH15/expected/mutations.csv
D1 = m("EX/MEM forwarding of rs1 disabled", "if (a_young)    sel_a_o", "if (1'b0)       sel_a_o", FS)
D2 = m("MEM/WB has priority over EX/MEM", ["    if (a_young)    sel_a_o = ex_mem_ready_i ? 2'b10 : 2'b00;\n    else if (a_old) sel_a_o = 2'b01;", "    if (b_young)    sel_b_o = ex_mem_ready_i ? 2'b10 : 2'b00;\n    else if (b_old) sel_b_o = 2'b01;"],
       ["    if (a_old)        sel_a_o = 2'b01;\n    else if (a_young) sel_a_o = ex_mem_ready_i ? 2'b10 : 2'b00;", "    if (b_old)        sel_b_o = 2'b01;\n    else if (b_young) sel_b_o = ex_mem_ready_i ? 2'b10 : 2'b00;"], FS)
D3 = m("Load-use stall disabled", "= if_id_valid_i && (need_rs1 || need_rs2);", "= 1'b0;", SC)
D4 = m("IF/ID not held during a stall", "assign if_id_en_o    = !stall_o;", "assign if_id_en_o    = 1'b1;", SC)
D5 = m("No empty slot during a stall", "assign id_ex_valid_o = if_id_valid_i && !stall_o;", "assign id_ex_valid_o = if_id_valid_i;", SC)
D6 = m("x0 accepted as producer", " && (rd_i != 5'd0)", "", HC)
D7 = m("Unused rs field taken as source", "= use_i && valid_i", "= valid_i", HC)
D8 = m("Producer in an empty slot accepted", "use_i && valid_i && permitted_i", "use_i && permitted_i", HC)
D9 = m("Store data not forwarded", "ex_mem_d.store_data       = ex_rs2_value;", "ex_mem_d.store_data       = id_ex_q.rs2_value;", C)
D10 = m("Store bytes not given to the next load", "if (hit_o && wstrb_i[i])", "if (1'b0 && wstrb_i[i])", SF)
D11 = m("Write-back value not given to ID", [".rs_i(rs1), .valid_i(mem_wb_valid)", ".rs_i(rs2), .valid_i(mem_wb_valid)"], [".rs_i(rs1), .valid_i(1'b0)", ".rs_i(rs2), .valid_i(1'b0)"], C)
CAMPAIGN = [D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D11]
lui = m("LUI treated as a reader of rs1", "7'h13, 7'h03, 7'h67: use_rs1_o", "7'h13, 7'h03, 7'h67, 7'h37: use_rs1_o", SU); sup = m("Suppressed producer accepted", "valid_i && permitted_i && write_i", "valid_i && write_i", HC)
early = m("Load forwarded from EX/MEM before its data exists", ["sel_a_o = ex_mem_ready_i ? 2'b10 : 2'b00", "sel_b_o = ex_mem_ready_i ? 2'b10 : 2'b00"], ["sel_a_o = 2'b10", "sel_b_o = 2'b10"], FS); mux = m("Operand mux inputs exchanged", ["2'b10:   value_o = ex_mem_i;", "2'b01:   value_o = mem_wb_i;"], ["2'b10:   value_o = mem_wb_i;", "2'b01:   value_o = ex_mem_i;"], OM)
rs2 = m("Stall does not look at rs2", "(need_rs1 || need_rs2)", "need_rs1", SC); pcgo = m("PC moves during a stall", "assign pc_en_o       = !stall_o;", "assign pc_en_o       = 1'b1;", SC); whole = m("Store gives the whole word, not its bytes", "if (hit_o && wstrb_i[i])", "if (hit_o)", SF); word = m("Store given to a load of another word", " && (raddr_i == waddr_i)", "", SF)
addr = m("Address source not forwarded", ".rs1_data_i(ex_rs1_value)", ".rs1_data_i(id_ex_q.rs1_value)", C); flow = m("Branch and JALR operand not forwarded", ".rs1_i(ex_rs1_value)", ".rs1_i(id_ex_q.rs1_value)", C)
noclear = m("Reset does not clear ID/EX valid", ".W($bits(id_ex_d) + 12)) u_id_ex (\n    .clk_i(clk_i), .rst_ni(rst_ni)", ".W($bits(id_ex_d) + 12)) u_id_ex (\n    .clk_i(clk_i), .rst_ni(1'b1)", C)
def prog(i, suite, mut, **k): return dict(dict(id=i, src=SRC, tb=TB, sva=SVA, top="tb_hazard", plus=["+SUITE=" + suite], synth="edurv32_hazard_core", waves=W, keep=[f"trace_{suite}_rtl.csv", f"stages_{suite}_rtl.csv"], mutants=mut, nosynth=True), **k)
ALLB = [SU, HC, FS, OM, SC, SF]; blk = lambda i, src, top, synth, waves, mut: dict(id=i, src=src, tb=[x for x in ALLB if x not in src] + BL, sva=[], top=top, synth=synth, waves=waves, mutants=mut)
TESTS = [
 blk("RTL15-001", [SU, HC], "tb_source_compare", "edurv32_hazard_compare", ["op", "sup", "u", "eu", "use_i", "v", "p", "w", "rs", "rd", "m", "em"], [D6, D7, D8, sup, lui]),
 blk("RTL15-002", [HC, FS, OM], "tb_forward", "edurv32_forward_select", ["u", "a", "b", "f1", "d1", "f2", "d2", "sa", "sb", "ea", "eb"], [D2, D1, early, mux]),
 blk("RTL15-003", [HC, SC], "tb_stall", "edurv32_stall_control", ["f", "a", "b", "d", "o", "e"], [D3, D4, D5, rs2, pcgo]),
 blk("RTL15-004", [SF], "tb_store_forward", "edurv32_store_forward", ["rd", "wr", "a", "b", "s", "m", "d", "q", "e"], [D10, whole, word]),
 prog("RTL15-004 Stores", "store", [D9, whole, addr]),
 prog("RTL15-005", "matrix", [flow, addr, sva(D1), sva(D2)], nosynth=False),
 prog("RTL15-005 Boundary", "boundary", [sup, pcgo, sva(D6), sva(D7)]),
 dict(prog("RTL15-005 Reset", "golden", [noclear, sva(noclear)]), tb=RT, top="tb_hazard_reset", keep=["reset_depth_rtl.csv"]),
 prog("RTL15-005 Dependent random", "dense", [D2, rs2, early]), prog("RTL15-005 Dependent random, empty slots", "dense_idle", [D8, D11]),
 prog("RTL15-005 Chapter 14 programs", "old14", [D3]), prog("RTL15-005 Chapter 11 random", "bulk", [D11]), prog("RTL15-005 Far addresses", "old_far", [addr]),
 prog("RTL15-005 Defects", "campaign", [*CAMPAIGN, *map(sva, (D3, D4, D5, D8))]),
 prog("HDS15-001", "golden", [D1, D2, sva(D1)]),
 prog("ISA15 Programs", "isa", [D1, D3, D9, flow]),
 dict(prog("ISA15 Control hazards", "outside", []), sva=BASE),
]
