import importlib.util
from pathlib import Path
_s = importlib.util.spec_from_file_location("t11", Path(__file__).resolve().parents[1] / "CH11/tests.py"); T11 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T11)
SEED = 20270101
PRE = [["python3", "CH14/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH14/model"], ["python3", "CH14/toolchain/isa_check.py"]]
POST = [("RTL14-005", "three cores, schedule and coverage, python", ["python3", "CH14/toolchain/trace_check.py"]), ("NB14-004", "first difference of each checker, icarus", ["python3", "CH14/toolchain/checkers.py"])]
R, B, V = "CH14/rtl/edurv32_", "CH14/tb/", "CH14/sva/"; PK, PR, FR, BK, CG, C = (R + x + ".sv" for x in ("pipe_pkg", "pipe_reg", "pipe_front", "pipe_back", "pipe_commit_gate", "pipeline_core"))
SRC = T11.FROZEN + [T11.ST, T11.CM, PK, PR, FR, BK, CG, C]; MEMS = ["CH11/tb/edurv32_imem_model.sv", B + "edurv32_dmem_1r1w_model.sv"]; TB, RT, BL = MEMS + [B + "tb_pipeline.sv"], MEMS + [B + "tb_pipe_reset.sv"], [B + "tb_pipe_blocks.sv"]
BASE = [V + x + "_sva.sv" for x in ("pipe_reg", "pipe_gate", "pipeline")] + [x for x in T11.SVA if x != "CH11/sva/core_sva.sv"]; SVA = BASE + [V + "profile_sva.sv"]
W = ["clk", "rst_n", "sv", "ia", "cpc", "we", "rd", "wb", "mr", "ra", "mw", "wa", "md", "strb", "st"]
def m(n, a, b, f=C): return dict(file=f, name=n, old=a, new=b)
sva = lambda d: dict(d, name=d["name"] + " (assertion run)", tool="verilator")
# defects of book table 14.23 and of the golden trace
D1 = m("IF/ID valid not reset", ".clk_i(clk_i), .rst_ni(rst_ni), .en_i(en_i), .valid_i(fetch_valid_i)", ".clk_i(clk_i), .rst_ni(1'b1), .en_i(en_i), .valid_i(fetch_valid_i)", FR)
D2 = m("ID/EX rd held from the previous token", [".rd_o(id_ex_d.rd)", "  // EX\n"], [".rd_o()", "  assign id_ex_d.rd = id_ex_q.rd;\n"])
D3 = m("EX/MEM write control from the younger token", "ex_mem_d.rf_write         = id_ex_q.rf_write;", "ex_mem_d.rf_write         = id_ex_d.rf_write;")
D4 = m("MEM/WB valid one cycle late", [") u_mem_wb (", ".valid_i(ex_mem_valid_o)"], [") u_mem_wb (", ".valid_i(late_q)"], BK); D4["old"].append("endmodule"); D4["new"].append("  logic late_q;\n  always_ff @(posedge clk_i or negedge rst_ni) if (!rst_ni) late_q <= 1'b0; else late_q <= ex_mem_valid_o;\nendmodule")
D5 = m("Empty WB slot may write", "rf_we_o     = commit_ok_o && rf_write_i", "rf_we_o     = !illegal_i && !deferred_i && !access_misaligned_i && !target_misaligned_i && rf_write_i", CG)
D6 = m("Store strobe of the next token", "dmem_write_o ? mem_wb_q.store_strobe", "dmem_write_o ? mem_wb_d.store_strobe & {4{ex_mem_q.is_store}}")
D7 = m("Commit PC of the next token", "commit_pc_o      = mem_wb_q.pc;", "commit_pc_o      = ex_mem_q.pc;")
D8 = m("Target status dropped at EX/MEM", ".target_misaligned_o(ex_mem_d.target_misaligned), .illegal_o(flow_illegal)\n  );", ".target_misaligned_o(), .illegal_o(flow_illegal)\n  );\n  assign ex_mem_d.target_misaligned = 1'b0;")
D9 = m("MEM/WB rd from the ID/EX register", "mem_wb_d.rd                = ex_mem_q.rd;", "mem_wb_d.rd                = id_ex_q.rd;")
D10 = m("MEM/WB rd from the decoder", "mem_wb_d.rd                = ex_mem_q.rd;", "mem_wb_d.rd                = id_ex_d.rd;")
D11 = m("MEM/WB bundle one cycle late", [".valid_i(ex_mem_valid_o), .payload_i(mem_wb_i)", "endmodule"], [".valid_i(late_v), .payload_i(late_p)", "  logic late_v; edurv32_pipe_pkg::mem_wb_t late_p;\n  edurv32_pipe_reg #(.W($bits(mem_wb_i))) u_late (.clk_i(clk_i), .rst_ni(rst_ni), .en_i(1'b1), .valid_i(ex_mem_valid_o), .payload_i(mem_wb_i), .valid_o(late_v), .payload_o(late_p));\nendmodule"], BK)
CAMPAIGN = [D2, D3, D4, D5, D6, D7, D8, D9, D10, D11]
def prog(i, suite, mut, **k): return dict(dict(id=i, src=SRC, tb=TB, sva=SVA, top="tb_p_" + suite, synth="edurv32_pipeline_core", waves=W, keep=[f"trace_{suite}_rtl.csv", f"stages_{suite}_rtl.csv"], mutants=mut, nosynth=True), **k)
hold = m("Valid updates during hold", "end else if (en_i) begin\n      valid_o   <= valid_i;\n      payload_o <= payload_i;\n    end", "end else begin\n      valid_o   <= valid_i;\n      if (en_i) payload_o <= payload_i;\n    end", PR); noclear = m("Reset does not clear valid", "      valid_o   <= 1'b0;\n", "", PR)
young = m("ID/EX takes the PC of the younger token", ".payload_i(id_ex_i)", ".payload_i({if_id_i.pc, id_ex_i[$bits(id_ex_i)-33:0]})", FR); vskip = m("ID/EX valid taken from the fetch slot", ".valid_i(if_id_valid_o)", ".valid_i(fetch_valid_i)", FR)
swap = m("MEM/WB takes the rd of the younger token", ".payload_i(mem_wb_i)", ".payload_i({mem_wb_i[$bits(mem_wb_i)-1:80], ex_mem_i.rd, mem_wb_i[74:0]})", BK); drop = m("Last status bit dropped at MEM/WB", ".payload_i(mem_wb_i)", ".payload_i({mem_wb_i[$bits(mem_wb_i)-1:1], 1'b0})", BK)
bad = m("Illegal instruction commits", "valid_i && !illegal_i && ", "valid_i && ", CG); x0 = m("x0 may be written", "rf_write_i && (rd_i != 5'd0)", "rf_write_i", CG); est = m("Empty WB slot may store", "mem_we_o    = commit_ok_o && store_i", "mem_we_o    = !illegal_i && !deferred_i && !access_misaligned_i && !target_misaligned_i && store_i", CG)
idle = m("Idle fetch slot becomes an instruction", ".fetch_valid_i(fetch_valid_i), .if_id_i", ".fetch_valid_i(1'b1), .if_id_i"); pcearly = m("PC does not wait in an idle slot", "fetch_valid_i ? pc + 32'd4 : pc", "pc + 32'd4"); nored = m("No redirect at commit", "redirect ? mem_wb_q.next_pc : fetch", "1'b0 ? mem_wb_q.next_pc : fetch")
early = m("Register write in MEM", [".we_i(rf_we), .waddr_i(mem_wb_q.rd), .wdata_i(mem_wb_q.data)"], [".we_i(ex_mem_valid && rf_write), .waddr_i(ex_mem_q.rd), .wdata_i(final_data)"]); rs2y = m("EX/MEM store data from the younger token", "ex_mem_d.store_data       = id_ex_q.rs2_value;", "ex_mem_d.store_data       = id_ex_d.rs2_value;")
TESTS = [
 dict(id="RTL14-001", src=[PR], tb=[PK, FR, BK, CG, *BL], sva=[V + "pipe_reg_sva.sv"], top="tb_pipe_reg", synth="edurv32_pipe_reg", waves=["clk", "rst_n", "en", "v", "p", "vo", "po", "ev", "ep"], mutants=[hold, noclear, sva(hold)]),
 dict(id="RTL14-002", src=[PK, PR, FR], tb=[BK, CG, *BL], sva=[V + "pipe_reg_sva.sv"], top="tb_front", synth="edurv32_pipe_front", waves=["clk", "en", "v", "t", "v1", "a", "v2", "b"], mutants=[young, vskip]),
 dict(id="RTL14-003", src=[PK, PR, BK], tb=[FR, CG, *BL], sva=[V + "pipe_reg_sva.sv"], top="tb_back", synth="edurv32_pipe_back", waves=["clk", "en", "v", "t", "v1", "a", "v2", "b"], mutants=[swap, drop]),
 dict(id="RTL14-004", src=[CG], tb=[PK, PR, FR, BK, *BL], sva=[V + "pipe_gate_sva.sv"], top="tb_pipe_gate", synth="edurv32_pipe_commit_gate", waves=["i", "rd", "o", "e"], mutants=[D5, est, bad, x0, sva(D5), sva(est)]),
 prog("RTL14-005", "directed", [rs2y], nosynth=False),
 prog("RTL14-005 Boundary", "boundary", [idle, pcearly, sva(idle)]),
 dict(prog("RTL14-005 Reset", "directed", [D1, sva(D1)]), tb=RT, top="tb_pipe_reset", keep=["reset_depth_rtl.csv"]),
 prog("RTL14-005 Chapter 11 programs", "old", [nored]), prog("RTL14-005 Far addresses", "old_far", [nored]), prog("RTL14-005 Seeds", "seeds", [early]), prog("RTL14-005 Random with idle slots", "bulk", [D3]),
 prog("RTL14-005 Hazard-free random", "free", [D10]), prog("RTL14-005 Hazard-free random, idle slots", "free_idle", [D5]),
 dict(prog("RTL14-005 Three cores", "isa", [D3, m("Multi-cycle core loses operand B", "b_q   <= rs2_value_i", "b_q   <= b_q", "CH13/rtl/edurv32_mc_state.sv")]), src=SRC + [T11.C, *("CH13/rtl/edurv32_" + x + ".sv" for x in ("mc_controller", "mc_state", "mc_commit_gate", "multicycle_core"))], tb=MEMS + ["CH11/tb/edurv32_dmem_model.sv", B + "tb_three_cores.sv"], top="tb_three_cores", keep=["three_cores_rtl.csv"], waves=["clk", "rst_n", "sc_pc", "sc_cv", "mc_phase", "mc_cv", "p_sv", "p_cv", "p_pc"]),
 prog("NB14-004", "campaign", [*CAMPAIGN, *map(sva, (D2, D4, D5, D7, D9))]),
 prog("HDS14-001", "golden", [D9, D10, sva(D9)]),
 prog("ISA14 Programs", "isa", [D6, early]),
 dict(prog("ISA14 Outside the profile", "outside", []), sva=BASE),
]
