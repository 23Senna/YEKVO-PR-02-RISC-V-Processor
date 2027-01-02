// Instruction owner. The word is present in the same cycle, as the Chapter 17 core needs it. A fetch outside the ROM returns 0, which is an illegal instruction.
module edurv32_boot_rom #(parameter FILE = "") (
  /* verilator lint_off UNUSEDSIGNAL */   // bits 1:0 of a fetch address are 0
  input  logic [31:0] addr_i,
  /* verilator lint_on UNUSEDSIGNAL */
  output logic [31:0] rdata_o
);
  localparam int ROM_BITS = edurv32_soc_pkg::ROM_BITS;
  localparam logic [31:0] ROM_BASE = edurv32_soc_pkg::ROM_BASE;
  logic [31:0] words [0:(1 << (ROM_BITS - 2)) - 1];
  initial if (FILE != "") $readmemh(FILE, words);
  assign rdata_o = addr_i[31:ROM_BITS] == ROM_BASE[31:ROM_BITS] ? words[addr_i[ROM_BITS-1:2]] : 32'd0;
endmodule
