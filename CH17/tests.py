import importlib.util
from pathlib import Path
_s = importlib.util.spec_from_file_location("t16", Path(__file__).resolve().parents[1] / "CH16/tests.py"); T16 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T16); T11, m, sva = T16.T11, T16.m, T16.sva
SEED = 20270101
PRE = [["python3", "CH17/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH17/model"], ["python3", "CH17/toolchain/isa_check.py"]]
POST = [("DBG17-001", "first difference of each checker, icarus", ["python3", "CH17/toolchain/checkers.py"]), ("RTL17-001 Program suites", "schedule, requests and coverage, python", ["python3", "CH17/toolchain/trace_check.py"])]
R, B, V = "CH17/rtl/edurv32_", "CH17/tb/", "CH17/sva/"; BL = [R + x + ".sv" for x in ("core_decode", "core_hazard", "core_execute", "core_redirect", "core_memory", "core_commit")]; C = R + "core.sv"
SRC = [x for x in T16.SRC if x != T16.C and not x.endswith(("store_forward.sv", "pipe_front.sv", "pipe_back.sv"))] + BL + [C]; MEMS = ["CH11/tb/edurv32_imem_model.sv", B + "edurv32_dmem_1rw_model.sv"]; TB, RT = MEMS + [B + "tb_core17.sv"], MEMS + [B + "tb_core17_reset.sv"]
SVA = [V + "core17_sva.sv"] + T16.SVA[2:]; W = ["clk", "rst_n", "sv", "ia", "stall", "turn", "halt", "kill", "req", "mwe", "addr", "wd", "be", "st", "cpc", "we", "rd", "wb"]
d = lambda *a: m(*a, C)
# the twelve connection defects, same order as CH17/expected/mutations.csv. Every defect changes only edurv32_core.sv.
D1 = d("Commit rd from EX/MEM", ".rd_i(mem_wb_q.rd)", ".rd_i(ex_mem_q.rd)")
D2 = d("Forwarding selects A and B exchanged", ".fwd_a_i(fwd_a), .fwd_b_i(fwd_b)", ".fwd_a_i(fwd_b), .fwd_b_i(fwd_a)")
D3 = d("Removal of IF/ID not connected", ".kill_id_i(kill_id)", ".kill_id_i(1'b0)")
D4 = d("Stall has priority over stop and redirect", [".redirect_i(redirect), .target_i(redirect_target), .stop_i(stop)", ".kill_if_i(kill_if), .kill_id_i(kill_id)"], [".redirect_i(redirect && !stall), .target_i(redirect_target), .stop_i(stop && !stall)", ".kill_if_i(kill_if && !stall), .kill_id_i(kill_id && !stall)"])
D5 = d("Store data taken before forwarding", "  edurv32_pipe_reg #(.W($bits(ex_mem_d))) u_ex_mem (.clk_i(clk_i), .rst_ni(rst_ni), .en_i(1'b1), .valid_i(ex_mem_valid_d), .payload_i(ex_mem_d)", "  edurv32_pipe_pkg::ex_mem_t ex_mem_w;\n  always_comb begin ex_mem_w = ex_mem_d; ex_mem_w.store_data = id_ex_q.rs2_value; end\n  edurv32_pipe_reg #(.W($bits(ex_mem_d))) u_ex_mem (.clk_i(clk_i), .rst_ni(rst_ni), .en_i(1'b1), .valid_i(ex_mem_valid_d), .payload_i(ex_mem_w)")
D6 = d("Byte enable one cycle late", ".dmem_be_o(dmem_be_o),\n    .accept_o(mem_accept), .mem_wb_o(mem_wb_d)\n  );", ".dmem_be_o(be_now),\n    .accept_o(mem_accept), .mem_wb_o(mem_wb_d)\n  );\n  logic [3:0] be_now;\n  always_ff @(posedge clk_i or negedge rst_ni) if (!rst_ni) dmem_be_o <= 4'd0; else dmem_be_o <= be_now;")
D7 = d("Load value goes to the rd of ID/EX", "  edurv32_pipe_reg #(.W($bits(mem_wb_d))) u_mem_wb (.clk_i(clk_i), .rst_ni(rst_ni), .en_i(1'b1), .valid_i(ex_mem_valid), .payload_i(mem_wb_d)", "  edurv32_pipe_pkg::mem_wb_t mem_wb_w;\n  always_comb begin mem_wb_w = mem_wb_d; if (ex_mem_q.is_load) mem_wb_w.rd = id_ex_q.rd; end\n  edurv32_pipe_reg #(.W($bits(mem_wb_d))) u_mem_wb (.clk_i(clk_i), .rst_ni(rst_ni), .en_i(1'b1), .valid_i(ex_mem_valid), .payload_i(mem_wb_w)")
D8 = d("Memory request without the valid bit", [".dmem_req_o(dmem_req_o), .dmem_we_o(dmem_we_o)", ".mem_wb_o(mem_wb_d)\n  );"], [".dmem_req_o(), .dmem_we_o()", ".mem_wb_o(mem_wb_d)\n  );\n  assign dmem_req_o = ex_mem_q.is_load || ex_mem_q.is_store;\n  assign dmem_we_o = ex_mem_q.is_store;"])
D9 = d("Commit trace shows the write before the permission", "commit_rd_we_o     = rf_we;", "commit_rd_we_o     = mem_wb_q.rf_write;")
D10 = d("EX/MEM forwarding carries the MEM/WB value", ".mem_value_i(ex_mem_q.result)", ".mem_value_i(mem_wb_q.data)")
D11 = d("IF/ID takes the next PC", "if_id_d.pc    = pc;", "if_id_d.pc    = next_pc;")
D12 = d("Reset not connected to MEM/WB", "u_mem_wb (.clk_i(clk_i), .rst_ni(rst_ni)", "u_mem_wb (.clk_i(clk_i), .rst_ni(1'b1)")
CAMPAIGN = [D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D11]
opn = d("Loaded word not connected", ".dmem_rdata_i(dmem_rdata_i)", ".dmem_rdata_i()"); norst = d("Reset not connected to ID/EX", "u_id_ex (\n    .clk_i(clk_i), .rst_ni(rst_ni)", "u_id_ex (\n    .clk_i(clk_i), .rst_ni(1'b1)")
def prog(i, suite, mut, **k): return dict(dict(id=i, src=SRC, tb=TB, sva=SVA, top="tb_core17", plus=["+SUITE=" + suite], synth="edurv32_core", waves=W, keep=[f"{x}_{suite}_rtl.csv" for x in (("trace", "stages", "boundary") if suite in ("golden", "chain") else ("trace", "stages"))], mutants=mut, nosynth=True), **k)
TESTS = [
 dict(id="RTL17-001", py=["python3", "CH17/toolchain/connect_check.py"], src=[C, "CH17/docs/connection_matrix.csv", "CH17/toolchain/connect_check.py"], tb=[], tools=["python"], keep=["evidence/CH17/connection_check.csv"], mutants=[D2, D3, D1, D12, opn]),
 dict(prog("RTL17-001 Reset", "golden", [D12, norst, sva(D12)]), tb=RT, top="tb_core17_reset", keep=["reset_depth_rtl.csv"], nosynth=False),
 prog("RTL17-001 Directed", "directed", [D7, D10]),
 prog("RTL17-002", "cases", [D4, D3, sva(D4)]),
 prog("RTL17-002 Boundary", "boundary", [D4, D11]),
 prog("RTL17-003", "chain", [D6, D5, sva(D6), sva(D5), sva(D8)]),
 prog("RTL17-003 Chapter 15 stores", "old_store", [D5]),
 prog("RTL17-004", "chain", [D1, D9, sva(D1), sva(D9), sva(D7)]),
 prog("RTL17-001 Chapter 16 branches", "owners", [D8]), prog("RTL17-001 Random branches", "flow", [D1, D10]), prog("RTL17-001 Random mixed", "mixed", [D6]), prog("RTL17-001 Chapter 16 programs", "isa", [D3]), prog("RTL17-001 Chapter 15 programs", "old15", [D2]), prog("RTL17-001 Chapter 15 random", "dense", [D7]),
 prog("RTL17-001 Chapter 14 programs", "old14", [D9]), prog("RTL17-001 Chapter 11 random", "bulk", [D5]), prog("RTL17-001 Far addresses", "old_far", [D6]),
 prog("DBG17-001", "campaign", [*CAMPAIGN, *map(sva, (D2, D3, D10, D11))]),
 prog("ISA17-001", "golden", [D1, D2, sva(D1)]),
]
