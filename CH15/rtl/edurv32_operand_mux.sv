// Delivers the selected operand value to EX.
module edurv32_operand_mux (
  input  logic [1:0]  sel_i,
  input  logic [31:0] id_ex_i,
  input  logic [31:0] mem_wb_i,
  input  logic [31:0] ex_mem_i,
  output logic [31:0] value_o
);
  always_comb begin
    case (sel_i)
      2'b10:   value_o = ex_mem_i;
      2'b01:   value_o = mem_wb_i;
      default: value_o = id_ex_i;
    endcase
  end
endmodule
