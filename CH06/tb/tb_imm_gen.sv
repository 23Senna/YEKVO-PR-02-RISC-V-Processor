module tb_imm_gen;
  `include "tb_common.svh"
  logic [31:0] word, imm, e; logic [2:0] kind; logic ill, ei; int fd, fo, n = 0;
  edurv32_imm_gen dut (.instruction_i(word), .imm_kind_i(kind), .imm_o(imm), .illegal_kind_o(ill));
  initial begin
    fd = $fopen("vec/imm.txt", "r"); fo = $fopen("imm_crosscheck.csv", "w"); $fwrite(fo, "word,kind,expected,actual,match\n");
    while ($fscanf(fd, "%h %d %h %b", word, kind, e, ei) == 4) begin
      #1; chk(64'({ill, imm}), 64'({ei, e}), $sformatf("word=%h kind=%0d {illegal,immediate}", word, kind));
      if (n < 200) $fwrite(fo, "%h,%0d,%h,%h,%s\n", word, kind, e, imm, imm === e ? "yes" : "NO"); n++;
    end
    $fclose(fo); finish_test();
  end
endmodule
