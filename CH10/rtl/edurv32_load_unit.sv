// Selects the addressed byte or halfword of an aligned word and extends it to 32 bits.
module edurv32_load_unit (
  input  logic [31:0] mem_rdata_i,
  input  logic [1:0]  byte_offset_i,
  input  logic [1:0]  size_i,
  input  logic        unsigned_i,
  output logic [31:0] load_data_o
);
  logic [7:0]  selected_byte;
  logic [15:0] selected_half;
  logic        byte_fill, half_fill;

  always_comb begin
    case (byte_offset_i)
      2'd0:    selected_byte = mem_rdata_i[7:0];
      2'd1:    selected_byte = mem_rdata_i[15:8];
      2'd2:    selected_byte = mem_rdata_i[23:16];
      default: selected_byte = mem_rdata_i[31:24];
    endcase
  end
  assign selected_half = byte_offset_i[1] ? mem_rdata_i[31:16] : mem_rdata_i[15:0];
  assign byte_fill     = !unsigned_i && selected_byte[7];
  assign half_fill     = !unsigned_i && selected_half[15];

  always_comb begin
    case (size_i)
      2'd0:    load_data_o = {{24{byte_fill}}, selected_byte};
      2'd1:    load_data_o = {{16{half_fill}}, selected_half};
      2'd2:    load_data_o = mem_rdata_i;
      default: load_data_o = 32'b0;
    endcase
  end
endmodule
