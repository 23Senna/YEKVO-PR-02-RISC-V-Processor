// Moves the low bits of rs2 to the addressed byte lanes and enables exactly those lanes.
module edurv32_store_unit (
  input  logic [31:0] rs2_data_i,
  input  logic [1:0]  byte_offset_i,
  input  logic [1:0]  size_i,
  output logic [31:0] mem_wdata_o,
  output logic [3:0]  mem_wstrb_o
);
  logic [4:0] shift;
  assign shift = {byte_offset_i, 3'b000};

  always_comb begin
    case (size_i)
      2'd0:    begin mem_wdata_o = {24'b0, rs2_data_i[7:0]} << shift;  mem_wstrb_o = 4'b0001 << byte_offset_i; end
      2'd1:    begin mem_wdata_o = {16'b0, rs2_data_i[15:0]} << shift; mem_wstrb_o = 4'b0011 << byte_offset_i; end
      2'd2:    begin mem_wdata_o = rs2_data_i;                         mem_wstrb_o = 4'b1111; end
      default: begin mem_wdata_o = 32'b0;                              mem_wstrb_o = 4'b0000; end
    endcase
  end
endmodule
