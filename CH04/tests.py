SEED = 20261229
PRE = [["python3", "CH04/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH04/model"]]
R, B = "CH04/rtl/edurv32_", "CH04/tb/"
A = R + "alu.sv"
def m(f, n, a, b, **k): return dict(file=f, name=n, old=a, new=b, **k)
TESTS = [
 dict(id="RTL4-001", src=[R + "full_adder.sv"], tb=[B + "tb_full_adder.sv"], top="tb_full_adder", synth="edurv32_full_adder", waves=["a", "b", "c", "s", "co"],
      mutants=[m(R + "full_adder.sv", "Carry ignores the incoming carry", "(a_i & b_i) | (carry_i & (a_i ^ b_i))", "(a_i & b_i)")]),
 dict(id="RTL4-002", src=[R + "full_adder.sv", R + "ripple_adder.sv"], tb=[B + "tb_ripple_adder.sv"], top="tb_ripple_adder", synth="edurv32_ripple_adder", waves=["a", "b", "c", "s4", "co4", "s8", "co8"],
      mutants=[m(R + "ripple_adder.sv", "Carry chain cut into bit 2", ".carry_i(carry[i])", ".carry_i(i == 2 ? 1'b0 : carry[i])")]),
 dict(id="RTL4-003", src=[R + "addsub.sv"], tb=[B + "tb_addsub.sv"], top="tb_addsub", synth="edurv32_addsub", waves=["sub", "a", "b", "r", "c", "v", "r4", "c4", "v4"],
      mutants=[m(R + "addsub.sv", "Subtract without +1", "(WIDTH+1)'(subtract_i)", "(WIDTH+1)'(1'b0)"), m(R + "addsub.sv", "Carry used as overflow", "(a_i[WIDTH-1] == b_eff[WIDTH-1]) && (result_o[WIDTH-1] != a_i[WIDTH-1])", "carry_o")]),
 dict(id="RTL4-004", src=[R + "shift_compare.sv"], tb=[B + "tb_shift_compare.sv"], top="tb_shift_compare", synth="edurv32_shift_compare", waves=["op", "a", "b", "r", "er"],
      mutants=[m(R + "shift_compare.sv", "SRA fills with zero", "$signed(a_i) >>> b_i[4:0]", "a_i >> b_i[4:0]"), m(R + "shift_compare.sv", "SLT compares unsigned", "$signed(a_i) < $signed(b_i)", "a_i < b_i")]),
 dict(id="RTL4-005 ALU", src=[A], tb=[B + "tb_edurv32_alu.sv"], sva=["CH04/sva/alu_sva.sv"], top="tb_edurv32_alu", synth="edurv32_alu", waves=["operation_i", "a_i", "b_i", "result_o", "er", "zero_o", "negative_o", "carry_o", "overflow_o", "illegal_o"],
      mutants=[m(A, "Carry dependency broken at bit 16", "{1'b0, a_i} + {1'b0, b_effective} + 33'(subtract)", "{{1'b0, a_i[31:16]} + {1'b0, b_effective[31:16]}, a_i[15:0] + b_effective[15:0] + 16'(subtract)}"),
               m(A, "Subtract without +1", "33'(subtract)", "33'(1'b0)"),
               m(A, "Carry used as overflow", "overflow_o = add_overflow", "overflow_o = arithmetic[32]"),
               m(A, "SLT compares unsigned", "$signed(a_i) < $signed(b_i)", "a_i < b_i"),
               m(A, "SRA implemented as SRL", "$signed(a_i) >>> b_i[4:0]", "a_i >> b_i[4:0]"),
               m(A, "SLL uses six shift bits", "a_i << b_i[4:0]", "a_i << b_i[5:0]"),
               m(A, "OR code mapped to AND", "result_o = a_i | b_i", "result_o = a_i & b_i"),
               m(A, "Illegal default removed (assertion run)", "default:  illegal_o = 1'b1", "default:  result_o = arithmetic[31:0]", tool="verilator")]),
]
