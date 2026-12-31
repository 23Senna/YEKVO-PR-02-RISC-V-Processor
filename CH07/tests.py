SEED = 20261231
PRE = [["python3", "CH07/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH07/model"], ["python3", "CH07/toolchain/crosscheck.py"]]
R, B, V = "CH07/rtl/edurv32_", "CH07/tb/", "CH07/sva/"
P, K, C, F, S = (R + x + ".sv" for x in ("pc", "branch_compare", "control_decode", "control_flow", "cf_slice"))
UP = ["CH06/rtl/edurv32_instruction_fields.sv", "CH06/rtl/edurv32_imm_gen.sv", "CH05/rtl/edurv32_regfile.sv"]
A = [V + "control_flow_sva.sv", V + "pc_sva.sv", V + "slice_sva.sv", "CH06/sva/fields_sva.sv", "CH06/sva/imm_sva.sv", "CH05/sva/regfile_sva.sv"]
def m(f, n, a, b, **k): return dict(file=f, name=n, old=a, new=b, **k)
blt = m(K, "BLT compared as unsigned", "($signed(rs1_i) < $signed(rs2_i))", "(rs1_i < rs2_i)")
mask = m(F, "JALR bit 0 not cleared", "is_jalr_i ? {sum[31:1], 1'b0} : sum", "sum")
base = m(F, "Branch and JAL base is PC + 4", "is_jalr_i ? rs1_i : pc_i", "is_jalr_i ? rs1_i : sequential_pc")
link = m(F, "Link equals the target", "link_o              = sequential_pc", "link_o              = next_pc_o")
inc = m(F, "PC advances by 8", "pc_i + 32'd4", "pc_i + 32'd8")
twice = m(F, "B immediate shifted again", "base + imm_i", "base + (is_branch_i ? imm_i << 1 : imm_i)")
inv = m(F, "Branch decision inverted", "is_branch_i && condition", "is_branch_i && !condition")
mis = m(F, "Misalignment not reported", "redirect_o && (target[1:0] != 2'b00)", "1'b0")
many = ("More than one class accepted", "overlap || (is_branch_i", "(is_branch_i")
T = ["clk", "rst_n", "pc", "word", "nxt", "link", "taken", "redir", "mis", "ill"]
TESTS = [
 dict(id="RTL7-001", src=[P], tb=[B + "tb_pc.sv"], sva=[V + "pc_sva.sv"], top="tb_pc", synth="edurv32_pc", waves=["clk", "rst_n", "nxt", "pc"],
      mutants=[m(P, "Reset made synchronous", "posedge clk_i or negedge rst_ni", "posedge clk_i"), m(P, "Update on the falling edge", "posedge clk_i", "negedge clk_i"), m(P, "Wrong reset value", "32'h0000_0000", "32'h0000_0004")]),
 dict(id="RTL7-002", src=[K], tb=[B + "tb_branch_compare.sv"], top="tb_branch_compare", synth="edurv32_branch_compare", waves=["a", "b", "f3", "taken", "et", "illegal"], keep=["branch_table.csv"],
      mutants=[blt, m(K, "funct3 010 and 011 accepted", "default: illegal_o = 1'b1", "default: relation = equal")]),
 dict(id="RTL7-003", src=[K, F], tb=[B + "tb_control_flow.sv"], sva=[A[0]], top="tb_control_flow", synth="edurv32_control_flow", waves=["pc", "a", "imm", "f3", "br", "jal", "jalr", "nxt", "en", "link", "redir", "mis", "ill"],
      mutants=[mask, m(F, *many), m(F, many[0] + " (assertion run)", *many[1:], tool="verilator"), mis, link, base, m(F, "JALR funct3 not checked", " || (is_jalr_i && funct3_i != 3'b000)", "")]),
 dict(id="RTL7-004", src=[*UP, K, C, F, P, S], tb=[B + "tb_cf_slice.sv"], sva=A, top="tb_cf_slice", synth="edurv32_cf_slice", waves=["clk", "commit", "word", "pc", "d1", "d2", "imm", "nxt", "en", "taken", "redir", "ill"],
      mutants=[m(S, "Branch uses the I immediate", "is_branch_o ? IMM_B : is_jal_o", "is_jal_o"), m(S, "rs2 data taken from rs1", ".rs2_i(rs2_data_o)", ".rs2_i(rs1_data_o)"), m(S, "Misaligned target committed", "!illegal_o && !target_misaligned_o", "!illegal_o"), m(C, "JALR opcode not decoded", "opcode_i == 7'b1100111", "1'b0")]),
 dict(id="RTL7-005", src=[*UP, K, C, F, P, S], tb=[B + "tb_cf_trace.sv"], sva=A, top="tb_cf_trace", synth="edurv32_cf_slice", waves=T, keep=["program_order_trace.csv"],
      mutants=[base, inc, twice, inv, link, mask, blt, mis]),
]
