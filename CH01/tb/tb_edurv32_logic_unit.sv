module tb_edurv32_logic_unit;
  `include "tb_common.svh"
  logic a_i, b_i, and_o, or_o, xor_o, not_a_o, nand_o, nor_o, xnor_o;
  edurv32_logic_unit dut (.*);
  // {and,or,xor,not_a,nand,nor,xnor} for ab = 00,01,10,11, copied from the hand-made truth table
  logic [6:0] tt [0:3];
  initial begin
    tt[0] = 7'b0001111; tt[1] = 7'b0111100; tt[2] = 7'b0110100; tt[3] = 7'b1100001;
    for (int v = 0; v < 4; v++) begin
      {a_i, b_i} = v[1:0]; #1;
      chk(64'({and_o, or_o, xor_o, not_a_o, nand_o, nor_o, xnor_o}), 64'(tt[v]), $sformatf("a=%0b b=%0b outputs", a_i, b_i));
    end
    finish_test();
  end
endmodule
