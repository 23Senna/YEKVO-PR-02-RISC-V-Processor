// IF/ID and ID/EX boundaries.
module edurv32_pipe_front (
  input  logic                     clk_i,
  input  logic                     rst_ni,
  input  logic                     en_i,
  input  logic                     fetch_valid_i,
  input  edurv32_pipe_pkg::if_id_t if_id_i,
  output logic                     if_id_valid_o,
  output edurv32_pipe_pkg::if_id_t if_id_o,
  input  edurv32_pipe_pkg::id_ex_t id_ex_i,
  output logic                     id_ex_valid_o,
  output edurv32_pipe_pkg::id_ex_t id_ex_o
);
  edurv32_pipe_reg #(.W($bits(if_id_i))) u_if_id (
    .clk_i(clk_i), .rst_ni(rst_ni), .en_i(en_i), .valid_i(fetch_valid_i), .payload_i(if_id_i), .valid_o(if_id_valid_o), .payload_o(if_id_o)
  );
  edurv32_pipe_reg #(.W($bits(id_ex_i))) u_id_ex (
    .clk_i(clk_i), .rst_ni(rst_ni), .en_i(en_i), .valid_i(if_id_valid_o), .payload_i(id_ex_i), .valid_o(id_ex_valid_o), .payload_o(id_ex_o)
  );
endmodule
