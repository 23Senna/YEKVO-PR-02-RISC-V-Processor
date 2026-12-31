SEED = 20261231
PRE = [["python3", "CH08/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH08/model"], ["python3", "CH08/toolchain/crosscheck.py"]]
R, B, V = "CH08/rtl/edurv32_", "CH08/tb/", "CH08/sva/"
A, O, W, D, P, S = (R + x + ".sv" for x in ("alu_a_select", "alu_b_select", "wb_select", "datapath_select", "single_cycle_datapath", "controlled_slice"))
PATH = ["CH04/rtl/edurv32_alu.sv", "CH05/rtl/edurv32_regfile.sv", A, O, W, D, P]
FLOW = ["CH06/rtl/edurv32_instruction_fields.sv", "CH06/rtl/edurv32_imm_gen.sv", *("CH07/rtl/edurv32_" + x + ".sv" for x in ("pc", "branch_compare", "control_flow"))]
SP = [V + "select_sva.sv", V + "datapath_sva.sv", "CH05/sva/regfile_sva.sv"]; SF = [V + "slice_sva.sv", "CH06/sva/fields_sva.sv", "CH06/sva/imm_sva.sv", "CH07/sva/pc_sva.sv", "CH07/sva/control_flow_sva.sv"]
def m(f, n, a, b, **k): return dict(file=f, name=n, old=a, new=b, **k)
swap = m(A, "rs1 and PC swapped on ALU-A", ["= rs1_data_i;", "= pc_i;", "= TMP;"], ["= TMP;", "= rs1_data_i;", "= pc_i;"])
rs2 = m(O, "ALU-B always uses rs2", "sel_i ? imm_i : rs2_data_i", "rs2_data_i"); imm = m(O, "ALU-B always uses the immediate", "sel_i ? imm_i : rs2_data_i", "imm_i")
walu = m(W, "Link route returns the ALU result", "= link_i", "= alu_result_i"); hard = m(W, "Write-back always the ALU result", ["= link_i", "= imm_i"], ["= alu_result_i", "= alu_result_i"])
pcl = m(D, "Link is PC instead of PC + 4", "pc_i + 32'd4", "pc_i"); wrs2 = m(D, "Immediate write-back uses rs2 data", ".link_i(link), .imm_i(imm_i)", ".link_i(link), .imm_i(rs2_data_i)")
quiet = m(W, "wb_sel 3 accepted silently", "default: illegal_o = 1'b1", "default: illegal_o = 1'b0"); commit = m(P, "Illegal control still writes rd", "rf_we_i && !illegal_o", "rf_we_i")
early = m(P, "New rd value reaches rs1 before the edge", ".rs1_data_i(rs1_data_o)", ".rs1_data_i((rf_we_i && rd_addr_i == rs1_addr_i) ? rs1_data_o + alu_b_o : rs1_data_o)")
x0 = m(P, "Result for x0 bypassed to a source", ".rs1_data_i(rs1_data_o)", ".rs1_data_i((rf_we_i && rd_addr_i == 5'd0 && rs1_addr_i == 5'd0) ? imm_i : rs1_data_o)")
TESTS = [
 dict(id="RTL8-001", src=[A], tb=[B + "tb_selects.sv"], sva=[], top="tb_alu_a_select", synth="edurv32_alu_a_select", waves=["a", "p", "s", "y", "e", "ill"], mutants=[swap, m(A, "Codes 2 and 3 accepted silently", "default: illegal_o = 1'b1", "default: illegal_o = 1'b0")]),
 dict(id="RTL8-002", src=[O], tb=[B + "tb_selects.sv"], sva=[], top="tb_alu_b_select", synth="edurv32_alu_b_select", waves=["a", "i", "s", "y", "e"], mutants=[rs2, imm]),
 dict(id="RTL8-003", src=[W], tb=[B + "tb_selects.sv"], sva=[], top="tb_wb_select", synth="edurv32_wb_select", waves=["a", "l", "i", "s", "y", "e", "ill"], mutants=[walu, quiet]),
 dict(id="RTL8-004", src=PATH, tb=[B + "tb_datapath.sv"], sva=SP, top="tb_datapath", synth="edurv32_single_cycle_datapath", waves=["clk", "a1", "rd", "imm", "d1", "d2", "opa", "opb", "eb", "y", "wb", "we", "ill"], keep=["route_trace.csv"],
      mutants=[m(D, "ALU-B wired to rs2 while the immediate is selected", ".imm_i(imm_i), .sel_i(alu_b_sel_i)", ".imm_i(rs2_data_i), .sel_i(alu_b_sel_i)"), commit, early, x0, dict(commit, name="Illegal control still writes rd (assertion run)", tool="verilator")]),
 dict(id="RTL8-005", src=PATH + FLOW + [S], tb=[B + "tb_slice.sv"], sva=SP + SF, top="tb_slice", synth="edurv32_controlled_slice", waves=["clk", "word", "pc", "opa", "ea", "opb", "y", "wb", "nxt", "ill", "wrote"], keep=["controlled_slice_trace.csv"],
      mutants=[swap, rs2, imm, hard, pcl, wrs2, quiet, m(S, "Illegal control accepted by the slice", "commit_i && !illegal_o && !target_misaligned_o", "commit_i && !target_misaligned_o"), early, x0, m(S, "Misaligned jump still writes the link", "rf_we_i && accept", "rf_we_i && commit_i && !illegal_o")]),
]
