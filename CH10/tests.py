SEED = 20261231
PRE = [["python3", "CH10/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH10/model"], ["python3", "CH10/toolchain/crosscheck.py"]]
R, B, V = "CH10/rtl/edurv32_", "CH10/tb/", "CH10/sva/"; MEM = R + "teaching_memory.sv"
DEC, LD, ST, PATH, COMP, C = (R + x + ".sv" for x in ("mem_decode", "load_unit", "store_unit", "mem_path", "mem_compose", "mem_core"))
SRC = ["CH04/rtl/edurv32_alu.sv", "CH05/rtl/edurv32_regfile.sv", *("CH06/rtl/edurv32_" + x + ".sv" for x in ("instruction_fields", "imm_gen", "alu_decode")), *("CH07/rtl/edurv32_" + x + ".sv" for x in ("pc", "branch_compare", "control_flow")),
       *("CH08/rtl/edurv32_" + x + ".sv" for x in ("alu_a_select", "alu_b_select", "wb_select", "datapath_select")), "CH09/rtl/edurv32_control_unit.sv", DEC, LD, ST, PATH, COMP, C]
SVA = [*(V + x + "_sva.sv" for x in ("mem_decode", "load_unit", "store_unit", "mem_path", "core")), "CH09/sva/control_sva.sv", "CH08/sva/select_sva.sv", "CH07/sva/control_flow_sva.sv", "CH07/sva/pc_sva.sv", "CH06/sva/fields_sva.sv", "CH06/sva/imm_sva.sv", "CH05/sva/regfile_sva.sv"]
def m(n, a, b, f, **k): return dict(file=f, name=n, old=a, new=b, **k)
lb = m("LB zero-extends", "= !unsigned_i && selected_byte[7]", "= 1'b0", LD); lbu = m("LBU sign-extends", "= !unsigned_i && selected_byte[7]", "= selected_byte[7]", LD); lh = m("LH uses the wrong address bit", "byte_offset_i[1] ?", "byte_offset_i[0] ?", LD)
sb = m("SB strobe never shifts", "4'b0001 << byte_offset_i", "4'b0001", ST); sh = m("SH writes only the low lanes", ["{16'b0, rs2_data_i[15:0]} << shift", "4'b0011 << byte_offset_i"], ["{16'b0, rs2_data_i[15:0]}", "4'b0011"], ST); sw = m("SW strobes 0011", "4'b1111", "4'b0011", ST)
mis = m("Misaligned LW still reads", "supported_i && is_load_i && aligned", "supported_i && is_load_i", PATH)
zx = m("Offset zero-extended", ".imm_i(imm_o), .alu_result_i", ".imm_i(mem_supported ? {20'b0, imm_o[11:0]} : imm_o), .alu_result_i", C); x0 = m("Load to x0 cancels the read", "run_i && read_request", "run_i && read_request && rd != 5'd0", C)
c3 = m("Memory reuses write-back code 3", ".wb_sel_i(wb_sel)", ".wb_sel_i(load_commit_o ? 2'd3 : wb_sel)", C); srd = m("Store writes a register", "(rf_we || load_commit_o)", "(rf_we || mem_supported)", C)
sva = lambda d: dict(d, name=d["name"] + " (assertion run)", tool="verilator")
W = ["clk", "word", "pc", "st", "d1", "imm", "alu", "ma", "re", "we", "md", "strb", "mr", "ld", "wb", "wrote"]
D = dict(src=SRC, tb=[MEM, B + "tb_core.sv"], sva=SVA, synth="edurv32_mem_core")
TESTS = [
 dict(id="RTL10-001", src=[DEC], tb=[B + "tb_mem_decode.sv"], sva=[V + "mem_decode_sva.sv"], top="tb_mem_decode", synth="edurv32_mem_decode", waves=["op", "f3", "cls", "size", "u", "st", "et"],
      mutants=[m("Store with funct3 100 accepted", "(is_load_o && !funct3_i[1])", "!funct3_i[1]", DEC), m("Load funct3 110 accepted", "(is_load_o && !funct3_i[1])", "is_load_o", DEC), m("LBU treated as signed", "supported_o && funct3_i[2]", "1'b0", DEC)]),
 dict(id="RTL10-002", src=[LD], tb=[B + "tb_load_unit.sv"], sva=[V + "load_unit_sva.sv"], top="tb_load_unit", synth="edurv32_load_unit", waves=["rdata", "off", "size", "u", "y", "e"], mutants=[lb, lbu, lh, sva(lbu)]),
 dict(id="RTL10-003", src=[ST], tb=[MEM, B + "tb_store_unit.sv"], sva=[V + "store_unit_sva.sv"], top="tb_store_unit", synth="edurv32_store_unit", waves=["rs2", "off", "size", "wdata", "strb", "es", "rdata", "word1"], mutants=[sb, sh, sw, sva(sb), m("Memory ignores one strobe", "write_i && wstrb_i[2]", "write_i", MEM)]),
 dict(id="RTL10-004", src=[PATH], tb=[B + "tb_mem_path.sv"], sva=[V + "mem_path_sva.sv"], top="tb_mem_path", synth="edurv32_mem_path", waves=["cls", "s", "size", "ea", "a", "rq", "er", "mis", "em"],
      mutants=[mis, m("Halfword alignment not checked", "aligned = !effective_addr_i[0]", "aligned = 1'b1", PATH), m("Port address not aligned", "{effective_addr_i[31:2], 2'b00}", "effective_addr_i", PATH), sva(mis), sva(m("LW allowed at offset 2", "(effective_addr_i[1:0] == 2'b00)", "!effective_addr_i[0]", PATH))]),
 dict(id="RTL10-005", **D, top="tb_random", waves=W, mutants=[lbu, sh, zx, x0, c3, srd, mis]),
 dict(id="RTL10-005 Matrix", **D, top="tb_matrix", waves=W, keep=["load_store_trace.csv"], mutants=[lb, sw, m("Illegal store accepted as deferred", "assign illegal_o     = ch9_illegal_i || mem_illegal_i", "assign illegal_o     = ch9_illegal_i", COMP)]),
 dict(id="RTL10-005 Chapter 9", **D, top="tb_chapter9", waves=W, mutants=[m("Memory routes replace the Chapter 9 routes", "b_sel || mem_supported", "mem_supported", C)]),
 dict(id="RTL10-005 Program", **D, top="tb_mini", waves=["clk", "fw", *W[2:]], keep=["memory_program_trace.csv"], mutants=[lbu, sb, mis]),
]
