SEED = 20261231
PRE = [["python3", "CH09/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH09/model"], ["python3", "CH09/toolchain/crosscheck.py"]]
R, B, V = "CH09/rtl/edurv32_", "CH09/tb/", "CH09/sva/"
C, N = R + "control_unit.sv", R + "nonmem_core.sv"; DEC = "CH06/rtl/edurv32_alu_decode.sv"
SRC = ["CH04/rtl/edurv32_alu.sv", "CH05/rtl/edurv32_regfile.sv", *("CH06/rtl/edurv32_" + x + ".sv" for x in ("instruction_fields", "imm_gen", "alu_decode")), *("CH07/rtl/edurv32_" + x + ".sv" for x in ("pc", "branch_compare", "control_flow")),
       *("CH08/rtl/edurv32_" + x + ".sv" for x in ("alu_a_select", "alu_b_select", "wb_select", "datapath_select", "single_cycle_datapath", "controlled_slice")), C, N]
SVA = [V + "control_sva.sv", V + "core_sva.sv", "CH08/sva/select_sva.sv", "CH08/sva/datapath_sva.sv", "CH08/sva/slice_sva.sv", "CH07/sva/control_flow_sva.sv", "CH07/sva/pc_sva.sv", "CH06/sva/fields_sva.sv", "CH06/sva/imm_sva.sv", "CH05/sva/regfile_sva.sv"]
def m(n, a, b, f=C, **k): return dict(file=f, name=n, old=a, new=b, **k)
opimm = m("OP-IMM selects rs2", "writes_rd = 1'b1; alu_b_sel_o = 1'b1; end                         // OP-IMM", "writes_rd = 1'b1; end // OP-IMM")
lui = m("LUI selects the ALU result", "wb_sel_o = WB_IMM; end", "end"); auipc = m("AUIPC selects rs1", "alu_a_sel_o = A_PC; ", "")
jal = m("JAL writes the target", "imm_kind_o = IMM_J; wb_sel_o = WB_LINK; end", "imm_kind_o = IMM_J; alu_a_sel_o = A_PC; alu_b_sel_o = 1'b1; end")
br = m("BRANCH writes a register", "supported_o = relation_ok; imm_kind_o = IMM_B;", "supported_o = relation_ok; writes_rd = 1'b1; imm_kind_o = IMM_B;")
f3 = m("JALR accepts any funct3", "supported_o = (funct3_i == 3'b000)", "supported_o = 1'b1"); load = m("LOAD classified as illegal", "7'b0000011: deferred_o = 1'b1;", "7'b0000011: deferred_o = 1'b0;")
unk = m("Unknown opcode classified as deferred", "default: ;", "default: deferred_o = 1'b1;"); add = m("ALU ADD code renumbered", "ALU_ADD = 4'd0", "ALU_ADD = 4'd1")
sva = lambda d: dict(d, name=d["name"] + " (assertion run)", tool="verilator")
fake = m("LOAD executed as ADDI", "7'b0000011: deferred_o = 1'b1;", "7'b0000011: begin supported_o = 1'b1; writes_rd = 1'b1; alu_b_sel_o = 1'b1; end")
stop = m("Core commits a deferred instruction", "run_i && supported_o", "run_i", N)
W = ["clk", "word", "pc", "st", "k", "a", "b", "w", "we", "opa", "opb", "wb", "nxt", "wrote"]; WP = ["clk", "fw", *W[2:]]
D = dict(src=SRC, tb=[B + "tb_core.sv"], sva=SVA, synth="edurv32_nonmem_core")
TESTS = [
 dict(id="RTL9-001", src=[C], tb=[B + "tb_control_unit.sv"], sva=[V + "control_sva.sv"], top="tb_control_unit", synth="edurv32_control_unit", waves=["op", "f3", "v", "k", "y", "a", "b", "w", "we", "ewe", "st", "es"], mutants=[opimm, lui, auipc, jal, br, f3, load, unk, add]),
 dict(id="RTL9-002", src=[DEC, C], tb=[B + "tb_control_unit.sv"], sva=[V + "control_sva.sv"], top="tb_control_status", synth="edurv32_control_unit", mutants=[sva(br), sva(load), sva(f3)]),
 dict(id="RTL9-003", **D, top="tb_routes", waves=W, keep=["route_control_trace.csv"], mutants=[opimm, lui, auipc, m("Core passes the wrong ALU code", ".alu_operation_i(alu_operation_o)", ".alu_operation_i(4'd0)", N)]),
 dict(id="RTL9-004", **D, top="tb_flow", waves=W, keep=["branch_jump_trace.csv"], mutants=[br, jal, f3, m("JALR request not connected", ".is_jalr_i(is_jalr_o)", ".is_jalr_i(1'b0)", N)]),
 dict(id="RTL9-005", **D, top="tb_random", waves=WP, mutants=[opimm, lui, auipc, jal, br, add]),
 dict(id="RTL9-005 Program", **D, top="tb_mini", waves=WP, keep=["instruction_to_state_trace.csv"], mutants=[load, fake, stop, jal]),
]
