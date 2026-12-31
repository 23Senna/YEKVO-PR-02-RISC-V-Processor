// Alignment check and memory request. A rejected access makes no request.
module edurv32_mem_path (
  input  logic        is_load_i,
  input  logic        is_store_i,
  input  logic        supported_i,
  input  logic [1:0]  size_i,
  input  logic [31:0] effective_addr_i,
  output logic [31:0] mem_addr_o,
  output logic        mem_read_o,
  output logic        mem_write_o,
  output logic        access_misaligned_o
);
  logic aligned, request;

  always_comb begin
    case (size_i)
      2'd0:    aligned = 1'b1;
      2'd1:    aligned = !effective_addr_i[0];
      2'd2:    aligned = (effective_addr_i[1:0] == 2'b00);
      default: aligned = 1'b0;
    endcase
  end
  assign request             = supported_i && (is_load_i || is_store_i);
  assign mem_addr_o          = {effective_addr_i[31:2], 2'b00};
  assign mem_read_o          = supported_i && is_load_i && aligned;
  assign mem_write_o         = supported_i && is_store_i && aligned;
  assign access_misaligned_o = request && !aligned;
endmodule
