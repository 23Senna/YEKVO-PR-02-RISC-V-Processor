SEED = 20261229
PRE = [["python3", "CH06/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH06/model"], ["python3", "CH06/toolchain/crosscheck.py"]]
R, B, V = "CH06/rtl/edurv32_", "CH06/tb/", "CH06/sva/"
F, I, D, S = (R + x + ".sv" for x in ("instruction_fields", "imm_gen", "alu_decode", "decode_slice"))
EX = ["CH05/rtl/edurv32_regfile.sv", "CH04/rtl/edurv32_alu.sv", "CH05/rtl/edurv32_rf_alu_slice.sv"]
def m(f, n, a, b, **k): return dict(file=f, name=n, old=a, new=b, **k)
rs1 = m(F, "rs1 taken from [24:20]", "rs1_o    = instruction_i[19:15]", "rs1_o    = instruction_i[24:20]"); alias = m(D, "SUB decoded as ADD (funct7 ignored)", "alu_operation_o = ALU_SUB", "alu_operation_o = ALU_ADD")
Bi = "instruction_i[7], instruction_i[30:25], instruction_i[11:8], 1'b0"
W = ["opcode", "funct3", "funct7", "code", "is_imm", "valid", "illegal"]
TESTS = [
 dict(id="RTL6-001", src=[F], tb=[B + "tb_fields.sv"], sva=[V + "fields_sva.sv"], top="tb_fields", synth="edurv32_instruction_fields", waves=["word", "op", "rd", "f3", "rs1", "e1", "rs2", "f7"],
      mutants=[rs1, m(F, "rd taken from the wrong slice [12:8]", "instruction_i[11:7]", "instruction_i[12:8]")]),
 dict(id="RTL6-002", src=[I], tb=[B + "tb_imm_gen.sv"], sva=[V + "imm_sva.sv"], top="tb_imm_gen", synth="edurv32_imm_gen", waves=["word", "kind", "imm", "e", "ill"], keep=["imm_crosscheck.csv"],
      mutants=[m(I, "B immediate drops instruction bit 7", Bi, Bi.replace("instruction_i[7]", "1'b0")), m(I, "B immediate bits swapped", Bi, Bi.replace("instruction_i[7], instruction_i[30:25]", "instruction_i[30], instruction_i[7], instruction_i[29:25]")),
               m(I, "B immediate loses the low zero (assertion run)", Bi, Bi.replace("1'b0", "1'b1"), tool="verilator"), m(I, "I immediate not sign-extended", "{{20{instruction_i[31]}}, instruction_i[31:20]}", "{20'b0, instruction_i[31:20]}")]),
 dict(id="RTL6-003", src=[D], tb=[B + "tb_alu_decode_op.sv"], sva=[V + "decode_sva.sv"], top="tb_alu_decode_op", synth="edurv32_alu_decode", waves=W,
      mutants=[alias, m(D, "SRA decoded as SRL", "{F7_ALT,  3'b101}: alu_operation_o = ALU_SRA", "{F7_ALT,  3'b101}: alu_operation_o = ALU_SRL"), m(D, "LOAD marked as arithmetic illegal", "      endcase\n    end\n  end", "      endcase\n    end else if (opcode_i == 7'b0000011) illegal_o = 1'b1;\n  end")]),
 dict(id="RTL6-004", src=[D], tb=[B + "tb_alu_decode_imm.sv"], sva=[V + "decode_sva.sv"], top="tb_alu_decode_imm", synth="edurv32_alu_decode", waves=W,
      mutants=[m(D, "Malformed SLLI accepted", "if (funct7_i == F7_ZERO) alu_operation_o = ALU_SLL", "if (1'b1) alu_operation_o = ALU_SLL"), m(D, "SRAI decoded as SRL", "alu_operation_o = ALU_SRA;\n          else", "alu_operation_o = ALU_SRL;\n          else")]),
 dict(id="RTL6-005 Slice", src=[F, D, *EX, S], tb=[B + "tb_decode_slice.sv"], sva=[V + "fields_sva.sv", V + "decode_sva.sv", "CH05/sva/regfile_sva.sv", "CH04/sva/alu_sva.sv"], top="tb_decode_slice", synth="edurv32_decode_slice", keep=["word_to_alu_trace.csv"],
      waves=["clk", "word", "rd", "rs1", "rs2", "d1", "d2", "code", "valid", "illegal", "r", "er"], mutants=[alias, rs1]),
]
