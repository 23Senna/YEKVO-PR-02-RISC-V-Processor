SEED = 20261229
PRE = [["python3", "CH02/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH02/model"], ["bash", "CH02/reject_bad_config.sh"]]
R, B = "CH02/rtl/", "CH02/tb/"
M, D, P, C, F = (R + f"edurv32_{n}.sv" for n in ("mux", "decoder", "priority8", "compare", "field_router")); S = ["CH02/sva/edurv32_decoder_sva.sv"]
alias = dict(name="Decoder alias: index 31 drives line 30", file=D, old="onehot_o[index_i] = 1'b1", new="onehot_o[(M == 32 && &index_i) ? index_i - 1'b1 : index_i] = 1'b1")
TESTS = [
 dict(id="RTL02-001", src=[M], tb=[B + "tb_edurv32_mux.sv"], top="tb_edurv32_mux", synth="edurv32_mux", waves=["d4", "s4", "y4", "i4", "s3", "y3", "i3"],
      mutants=[dict(name="Selector mapping reversed", file=M, old="data_i[i*WIDTH +: WIDTH]", new="data_i[(NUM-1-i)*WIDTH +: WIDTH]"),
               dict(name="Illegal-selector flag removed", file=M, old="sel_illegal_o = 1'b1;", new="sel_illegal_o = 1'b0;")]),
 dict(id="RTL02-002", src=[D], tb=[B + "tb_edurv32_decoder.sv"], sva=S, top="tb_edurv32_decoder", synth="edurv32_decoder", waves=["enable_i", "index_i", "onehot_o", "small_o"],
      mutants=[alias, dict(name="Enable ignored (assertion run)", file=D, old="if (enable_i)", new="if (enable_i || 1'b1)", tool="verilator")]),
 dict(id="RTL02-003", src=[P], tb=[B + "tb_edurv32_priority8.sv"], top="tb_edurv32_priority8", synth="edurv32_priority8", waves=["request_i", "index_o", "valid_o"],
      mutants=[dict(name="Priority reversed", file=P, old="".join(f"    {'if      ' if i == 7 else 'else if '}(request_i[{i}]) index_o = 3'd{i};\n" for i in range(7, -1, -1)),
                    new="".join(f"    {'if      ' if i == 0 else 'else if '}(request_i[{i}]) index_o = 3'd{i};\n" for i in range(8)))]),
 dict(id="RTL02-004", src=[C], tb=[B + "tb_edurv32_compare.sv"], top="tb_edurv32_compare", synth="edurv32_compare", waves=["a_i", "b_i", "eq_o", "ltu_o", "lt_o"],
      mutants=[dict(name="Signed interpretation missing", file=C, old="$signed(a_i) < $signed(b_i)", new="a_i < b_i")]),
 dict(id="Field Router", src=[M, D, F], tb=[B + "tb_edurv32_field_router.sv"], sva=S, top="tb_edurv32_field_router", synth="edurv32_field_router", keep=["router_crosscheck.csv"],
      waves=["word", "sel_i", "field_o", "onehot_o", "illegal_o"],
      mutants=[dict(name="Swapped fields: rs1 and rs2", file=F, old="{rd_i, rs2_i, rs1_i}", new="{rd_i, rs1_i, rs2_i}"), alias]),
]
