module edurv32_wb_select (
  input  logic [31:0] alu_result_i,
  input  logic [31:0] link_i,
  input  logic [31:0] imm_i,
  input  logic [1:0]  sel_i,
  output logic [31:0] data_o,
  output logic        illegal_o
);
  always_comb begin
    data_o    = 32'b0;
    illegal_o = 1'b0;
    case (sel_i)
      2'd0:    data_o    = alu_result_i;
      2'd1:    data_o    = link_i;
      2'd2:    data_o    = imm_i;
      default: illegal_o = 1'b1;
    endcase
  end
endmodule
