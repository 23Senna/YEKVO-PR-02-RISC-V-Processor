// Combines the unchanged Chapter 9 status with the memory extension.
module edurv32_mem_compose (
  input  logic ch9_supported_i,
  input  logic ch9_deferred_i,
  input  logic ch9_illegal_i,
  input  logic mem_supported_i,
  input  logic mem_illegal_i,
  input  logic is_load_i,
  input  logic access_misaligned_i,
  output logic supported_o,
  output logic deferred_o,
  output logic illegal_o,
  output logic load_commit_o
);
  logic memory_ok;
  assign memory_ok     = mem_supported_i && !access_misaligned_i;
  assign supported_o   = ch9_supported_i || memory_ok;
  assign deferred_o    = ch9_deferred_i && !mem_supported_i && !mem_illegal_i;
  assign illegal_o     = ch9_illegal_i || mem_illegal_i;
  assign load_commit_o = memory_ok && is_load_i;
endmodule
