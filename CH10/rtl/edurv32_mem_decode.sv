module edurv32_mem_decode (
  input  logic [6:0] opcode_i,
  input  logic [2:0] funct3_i,
  output logic       is_load_o,
  output logic       is_store_o,
  output logic [1:0] size_o,
  output logic       load_unsigned_o,
  output logic       supported_o,
  output logic       illegal_o
);
  logic legal;

  assign is_load_o  = (opcode_i == 7'b0000011);
  assign is_store_o = (opcode_i == 7'b0100011);
  // funct3[1:0] is the size (3 does not exist); funct3[2] means unsigned, only for byte and halfword loads
  assign legal           = (funct3_i[1:0] != 2'b11) && (!funct3_i[2] || (is_load_o && !funct3_i[1]));
  assign supported_o     = (is_load_o || is_store_o) && legal;
  assign illegal_o       = (is_load_o || is_store_o) && !legal;
  assign size_o          = supported_o ? funct3_i[1:0] : 2'd0;
  assign load_unsigned_o = supported_o && funct3_i[2];
endmodule
