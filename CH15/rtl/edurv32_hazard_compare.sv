// One source against one older instruction: is this instruction the producer of the value?
module edurv32_hazard_compare (
  input  logic       use_i,
  input  logic [4:0] rs_i,
  input  logic       valid_i,
  input  logic       permitted_i,   // no error status
  input  logic       write_i,
  input  logic [4:0] rd_i,
  output logic       match_o
);
  assign match_o = use_i && valid_i && permitted_i && write_i && (rd_i != 5'd0) && (rd_i == rs_i);
endmodule
