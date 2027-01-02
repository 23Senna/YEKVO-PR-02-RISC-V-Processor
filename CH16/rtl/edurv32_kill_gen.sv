// Younger-token kill generator. The stage order gives the age: IF is younger than ID, ID than EX, EX than MEM.
// A redirect from EX removes IF and ID. A stop from MEM removes IF, ID and EX. The owner and older instructions are never removed.
// Combinational; the valid bits belong to the pipeline registers.
module edurv32_kill_gen (
  input  logic redirect_i,   // owner in EX
  input  logic stop_i,       // owner in MEM: unhandled instruction
  output logic kill_if_o,
  output logic kill_id_o,
  output logic kill_ex_o
);
  assign kill_if_o = redirect_i || stop_i;
  assign kill_id_o = redirect_i || stop_i;
  assign kill_ex_o = stop_i;
endmodule
