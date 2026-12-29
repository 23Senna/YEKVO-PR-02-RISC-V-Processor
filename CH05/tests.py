SEED = 20261229
PRE = [["python3", "CH05/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH05/model"]]
R, B = "CH05/rtl/edurv32_", "CH05/tb/"
F = R + "regfile.sv"; S = ["CH05/sva/regfile_sva.sv"]; ALU = "CH04/rtl/edurv32_alu.sv"
def m(f, n, a, b, **k): return dict(file=f, name=n, old=a, new=b, **k)
x0 = ("Writable x0", ["we_i && (waddr_i != 5'd0)", "if (raddr1_i == 5'd0) rdata1_o = 32'h0000_0000;\n    else                  rdata1_o", "if (raddr2_i == 5'd0) rdata2_o = 32'h0000_0000;\n    else                  rdata2_o"], ["we_i", "rdata1_o", "rdata2_o"])
port2 = m(F, "Port 2 uses the port 1 address", "regs_q[raddr2_i]", "regs_q[raddr1_i]")
W = ["clk", "we", "wa", "wd", "ra1", "ra2", "rd1", "rd2"]
TESTS = [
 dict(id="RTL5-001", src=[R + "bank_1r1w.sv"], tb=[B + "tb_bank_1r1w.sv"], top="tb_bank_1r1w", synth="edurv32_bank_1r1w", waves=["clk", "we", "wa", "wd", "ra", "rd"],
      mutants=[m(R + "bank_1r1w.sv", "Write enable ignored", "if (we_i) mem_q", "mem_q"), m(R + "bank_1r1w.sv", "Write on the falling edge", "posedge", "negedge")]),
 dict(id="RTL5-002", src=[R + "bank_2r1w.sv"], tb=[B + "tb_bank_2r1w.sv"], top="tb_bank_2r1w", synth="edurv32_bank_2r1w", waves=W,
      mutants=[m(R + "bank_2r1w.sv", "Port 2 uses the port 1 address", "mem_q[raddr2_i]", "mem_q[raddr1_i]")]),
 dict(id="RTL5-003", src=[F], tb=[B + "tb_regfile_x0.sv"], sva=S, top="tb_regfile_x0", synth="edurv32_regfile", waves=W, mutants=[m(F, *x0), m(F, x0[0] + " (assertion run)", *x0[1:], tool="verilator")]),
 dict(id="RTL5-004", src=[F], tb=[B + "tb_edurv32_regfile.sv"], sva=S, top="tb_edurv32_regfile", synth="edurv32_regfile", waves=W, keep=["regfile_trace.csv", "regfile_coverage.csv"],
      mutants=[m(F, "Read bypasses the write (wrong collision)", "else                  rdata1_o = regs_q[raddr1_i]", "else                  rdata1_o = (we_i && waddr_i == raddr1_i) ? wdata_i : regs_q[raddr1_i]"),
               m(F, *x0), port2, m(F, "Write enable ignored", "we_i && (waddr_i", "(waddr_i"), m(F, "Write index off by one", "regs_q[waddr_i] <=", "regs_q[waddr_i + 5'd1] <="),
               m(F, "Unknown address masked as zero", "if (raddr1_i == 5'd0)", "if (raddr1_i == 5'd0 || $isunknown(raddr1_i))")]),
 dict(id="RTL5-005 Slice", src=[F, ALU, R + "rf_alu_slice.sv"], tb=[B + "tb_rf_alu_slice.sv"], sva=S + ["CH04/sva/alu_sva.sv"], top="tb_rf_alu_slice", synth="edurv32_rf_alu_slice", keep=["slice_trace.csv"],
      waves=["clk", "we", "wa", "wd", "rs1", "rs2", "d1", "d2", "op", "r", "er", "ill"],
      mutants=[port2, m(R + "rf_alu_slice.sv", "ALU operands swapped", ".a_i(rs1_data_o), .b_i(rs2_data_o)", ".a_i(rs2_data_o), .b_i(rs1_data_o)"), m(F, "Write index off by one", "regs_q[waddr_i] <=", "regs_q[waddr_i + 5'd1] <=")]),
]
