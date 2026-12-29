module tb_edurv32_field_router;
  `include "tb_common.svh"
  logic [31:0] word, onehot_o, eh; logic [1:0] sel_i; logic [4:0] field_o, ef; logic illegal_o, ei; int fd, fo;
  edurv32_field_router dut (.rs1_i(word[19:15]), .rs2_i(word[24:20]), .rd_i(word[11:7]), .*);
  initial begin
    fd = $fopen("vec/router.txt", "r"); fo = $fopen("router_crosscheck.csv", "w");
    $fwrite(fo, "word,selector,model_field,rtl_field,model_onehot,rtl_onehot,model_illegal,rtl_illegal,match\n");
    while ($fscanf(fd, "%h %d %d %h %b", word, sel_i, ef, eh, ei) == 5) begin
      #1; chk(64'({illegal_o, field_o, onehot_o}), 64'({ei, ef, eh}), $sformatf("word=%h sel=%0d {illegal,field,onehot}", word, sel_i));
      $fwrite(fo, "%h,%0d,%0d,%0d,%h,%h,%b,%b,%s\n", word, sel_i, ef, field_o, eh, onehot_o, ei, illegal_o, ({illegal_o, field_o, onehot_o} === {ei, ef, eh}) ? "yes" : "NO");
    end
    $fclose(fo); finish_test();
  end
endmodule
