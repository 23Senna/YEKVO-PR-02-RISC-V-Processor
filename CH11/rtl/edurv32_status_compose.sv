// Joins the unchanged Chapter 9 status, the Chapter 10 memory status and the alignment results into one final status.
module edurv32_status_compose (
  input  logic ch9_supported_i,
  input  logic ch9_deferred_i,
  input  logic ch9_illegal_i,
  input  logic is_memory_i,
  input  logic mem_supported_i,
  input  logic mem_illegal_i,
  input  logic access_misaligned_i,
  input  logic target_misaligned_i,
  input  logic internal_illegal_i,
  output logic raw_supported_o,
  output logic supported_o,
  output logic deferred_o,
  output logic illegal_o,
  output logic access_misaligned_o,
  output logic target_misaligned_o
);
  assign raw_supported_o     = ch9_supported_i || mem_supported_i;
  assign illegal_o           = ch9_illegal_i || mem_illegal_i || internal_illegal_i;
  assign deferred_o          = ch9_deferred_i && !is_memory_i && !illegal_o; // a load or store is no longer deferred
  assign access_misaligned_o = access_misaligned_i && mem_supported_i && !illegal_o;
  assign target_misaligned_o = target_misaligned_i && ch9_supported_i && !illegal_o;
  assign supported_o         = raw_supported_o && !(illegal_o || deferred_o || access_misaligned_o || target_misaligned_o);
endmodule
