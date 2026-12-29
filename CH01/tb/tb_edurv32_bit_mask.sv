module tb_edurv32_bit_mask;
  `include "tb_common.svh"
  logic [31:0] word_i, mask_i, masked_o, e; logic nonzero_o, en; int fd, fo;
  edurv32_bit_mask #(.WIDTH(32)) dut (.*);
  initial begin
    fd = $fopen("vec/bit_mask.txt", "r"); fo = $fopen("bitfield_crosscheck.csv", "w");
    $fwrite(fo, "input_word,mask,model_masked,rtl_masked,model_nonzero,rtl_nonzero,match\n");
    while ($fscanf(fd, "%h %h %h %h", word_i, mask_i, e, en) == 4) begin
      #1; chk(64'({nonzero_o, masked_o}), 64'({en, e}), $sformatf("word=%h mask=%h {nonzero,masked}", word_i, mask_i));
      $fwrite(fo, "%h,%h,%h,%h,%b,%b,%s\n", word_i, mask_i, e, masked_o, en, nonzero_o, ({nonzero_o, masked_o} === {en, e}) ? "yes" : "NO");
    end
    $fclose(fo); finish_test();
  end
endmodule
