SEED = 20261229
PRE = [["python3", "CH01/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH01/model"]]
R, B = "CH01/rtl/", "CH01/tb/"
W = R + "ch01_width_review.sv"
TESTS = [
 dict(id="RTL01-001", src=[R + "edurv32_logic_unit.sv"], tb=[B + "tb_edurv32_logic_unit.sv"], top="tb_edurv32_logic_unit", synth="edurv32_logic_unit",
      waves=["a_i", "b_i", "and_o", "or_o", "xor_o", "not_a_o", "nand_o", "nor_o", "xnor_o"],
      mutants=[dict(name="XOR replaced by OR", file=R + "edurv32_logic_unit.sv", old="xor_o   = a_i ^ b_i", new="xor_o   = a_i | b_i")]),
 dict(id="RTL01-002", src=[R + "edurv32_mask_unit.sv"], tb=[B + "tb_edurv32_mask_unit.sv"], top="tb_edurv32_mask_unit", synth="edurv32_mask_unit", waves=["op_i", "a_i", "b_i", "result_o", "e"],
      mutants=[dict(name="Wrong operation selected: XOR code gives OR", file=R + "edurv32_mask_unit.sv", old="a_i ^ b_i", new="a_i | b_i")]),
 dict(id="RTL01-003", src=[W], tb=[B + "tb_ch01_width_review.sv"], top="tb_ch01_width_review", synth="ch01_width_review", waves=["a_i", "b_i", "sum_o", "sext_o", "lt_signed_o", "next_zero_o", "avg_o"],
      mutants=[dict(name="Case 1 implicit truncation", file=W, old="sum_o       = {1'b0, a_i} + {1'b0, b_i}", new="sum_o       = {1'b0, a_i + b_i}"),
               dict(name="Case 2 unintended zero extension", file=W, old="{{24{a_i[7]}}, a_i}", new="32'(a_i)"),
               dict(name="Case 3 mixed signed and unsigned", file=W, old="$signed(a_i) < $signed(b_i)", new="$signed(a_i) < b_i"),
               dict(name="Case 4 unsized constant", file=W, old="(a_i + 8'd1) == 8'd0", new="(a_i + 1) == 0"),
               dict(name="Case 5 narrow intermediate", file=W, old="8'(({1'b0, a_i} + {1'b0, b_i}) >> 1)", new="(a_i + b_i) >> 1")]),
 dict(id="Bitfield Inspector", src=[R + "edurv32_bit_mask.sv"], tb=[B + "tb_edurv32_bit_mask.sv"], top="tb_edurv32_bit_mask", synth="edurv32_bit_mask", keep=["bitfield_crosscheck.csv"], waves=["word_i", "mask_i", "masked_o", "nonzero_o", "e"],
      mutants=[dict(name="Mask width: upper 16 mask bits lost", file=R + "edurv32_bit_mask.sv", old="word_i & mask_i", new="word_i & WIDTH'(mask_i[15:0])")]),
]
