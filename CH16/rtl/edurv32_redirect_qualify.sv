// Redirect decision of the instruction in EX. Only a valid, permitted branch or jump that is not itself removed may change the PC.
// Decision, owner PC and target always come from the same instruction.
module edurv32_redirect_qualify (
  input  logic        valid_i,       // EX holds an instruction
  input  logic        permitted_i,   // it is supported and its target is legal
  input  logic        older_stop_i,  // an older unhandled instruction in MEM removes it
  input  logic        candidate_i,   // jump, or branch with a true condition
  input  logic [31:0] pc_i,
  input  logic [31:0] target_i,
  output logic        redirect_o,
  output logic [31:0] owner_pc_o,
  output logic [31:0] target_o
);
  assign redirect_o = valid_i && permitted_i && candidate_i && !older_stop_i;
  assign owner_pc_o = pc_i;
  assign target_o   = target_i;
endmodule
