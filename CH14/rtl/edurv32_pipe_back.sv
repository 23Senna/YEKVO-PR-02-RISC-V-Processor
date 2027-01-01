// EX/MEM and MEM/WB boundaries.
module edurv32_pipe_back (
  input  logic                      clk_i,
  input  logic                      rst_ni,
  input  logic                      en_i,
  input  logic                      id_ex_valid_i,
  input  edurv32_pipe_pkg::ex_mem_t ex_mem_i,
  output logic                      ex_mem_valid_o,
  output edurv32_pipe_pkg::ex_mem_t ex_mem_o,
  input  edurv32_pipe_pkg::mem_wb_t mem_wb_i,
  output logic                      mem_wb_valid_o,
  output edurv32_pipe_pkg::mem_wb_t mem_wb_o
);
  edurv32_pipe_reg #(.W($bits(ex_mem_i))) u_ex_mem (
    .clk_i(clk_i), .rst_ni(rst_ni), .en_i(en_i), .valid_i(id_ex_valid_i), .payload_i(ex_mem_i), .valid_o(ex_mem_valid_o), .payload_o(ex_mem_o)
  );
  edurv32_pipe_reg #(.W($bits(mem_wb_i))) u_mem_wb (
    .clk_i(clk_i), .rst_ni(rst_ni), .en_i(en_i), .valid_i(ex_mem_valid_o), .payload_i(mem_wb_i), .valid_o(mem_wb_valid_o), .payload_o(mem_wb_o)
  );
endmodule
