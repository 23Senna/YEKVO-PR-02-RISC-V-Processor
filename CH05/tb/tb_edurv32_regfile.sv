module tb_edurv32_regfile;
  `include "tb_common.svh"
  logic clk = 0, we = 0; logic [4:0] ra1 = 0, ra2 = 0, wa = 0; logic [31:0] wd = 0, rd1, rd2, b1, b2, a1, a2;
  int fd, fo, fc, n = 0, w, unknown_seen = 0, cov [0:13], r1n [0:31], r2n [0:31], wn [0:31], idx = 0;
  string name [0:13];
  always #5 clk = ~clk;
  edurv32_regfile dut (.clk_i(clk), .raddr1_i(ra1), .raddr2_i(ra2), .rdata1_o(rd1), .rdata2_o(rd2), .we_i(we), .waddr_i(wa), .wdata_i(wd));
  always @(posedge clk) begin // coverage and known-control monitor, sampled at the active edge
    if ((^{we, wa, ra1, ra2}) === 1'bx) unknown_seen++;
    else begin
      cov[0] += int'(ra1 == 0); cov[1] += int'(ra2 == 0); cov[2] += int'(ra1 == 31); cov[3] += int'(ra2 == 31); cov[4] += int'(we && wa == 1); cov[5] += int'(we && wa == 31); cov[6] += int'(we && wa == 0);
      cov[7] += int'(ra1 == ra2); cov[8] += int'(ra1 != ra2); cov[9] += int'(we && wa == ra1); cov[10] += int'(we && wa == ra2); cov[11] += int'(we && wa == ra1 && wa == ra2); cov[12] += int'(!we); cov[13] += int'(we);
      r1n[ra1]++; r2n[ra2]++; if (we) wn[wa]++;
    end
  end
  initial begin
    name[0] = "port 1 reads x0"; name[1] = "port 2 reads x0"; name[2] = "port 1 reads x31"; name[3] = "port 2 reads x31"; name[4] = "write x1"; name[5] = "write x31"; name[6] = "attempt to write x0";
    name[7] = "both ports same address"; name[8] = "ports different addresses"; name[9] = "write address equals port 1"; name[10] = "write address equals port 2"; name[11] = "write address equals both"; name[12] = "write disabled"; name[13] = "write enabled";
    for (int i = 0; i < 14; i++) cov[i] = 0;
    for (int i = 0; i < 32; i++) begin r1n[i] = 0; r2n[i] = 0; wn[i] = 0; end
    fd = $fopen("vec/regfile.txt", "r"); fo = $fopen("regfile_trace.csv", "w");
    $fwrite(fo, "cycle,we,waddr,wdata,raddr1,raddr2,before1,before2,after1,after2\n");
    while ($fscanf(fd, "%d %d %h %d %d %h %h %h %h", w, wa, wd, ra1, ra2, b1, b2, a1, a2) == 9) begin
      we = w[0]; #1;
      chk(64'(rd1), 64'(b1), $sformatf("port 1 before edge, cycle %0d ra1=%0d we=%0d wa=%0d", n, ra1, we, wa)); chk(64'(rd2), 64'(b2), $sformatf("port 2 before edge, cycle %0d ra2=%0d we=%0d wa=%0d", n, ra2, we, wa));
      if (n < 60) $fwrite(fo, "%0d,%0d,%0d,%h,%0d,%0d,%h,%h,", n, we, wa, wd, ra1, ra2, rd1, rd2);
      @(posedge clk); #1;
      chk(64'(rd1), 64'(a1), $sformatf("port 1 after edge, cycle %0d ra1=%0d we=%0d wa=%0d", n, ra1, we, wa)); chk(64'(rd2), 64'(a2), $sformatf("port 2 after edge, cycle %0d ra2=%0d we=%0d wa=%0d", n, ra2, we, wa));
      if (n < 60) $fwrite(fo, "%h,%h\n", rd1, rd2);
      n++; @(negedge clk); #1;
    end
    $fclose(fo); we = 0; chk(64'(unknown_seen), 0, "no unknown control in the normal campaign");
`ifndef VERILATOR // four-state part: unknown controls must stay visible
    ra1 = 5'bx; ra2 = 5'bx; #1 chk(64'((^rd1) === 1'bx), 1, "unknown address 1 gives unknown data"); chk(64'((^rd2) === 1'bx), 1, "unknown address 2 gives unknown data");
    @(posedge clk); #1 chk(64'(unknown_seen), 1, "monitor reports the unknown address");
    @(negedge clk); ra1 = 1; ra2 = 2; we = 1'bx; @(posedge clk); #1 chk(64'(unknown_seen), 2, "monitor reports the unknown write enable");
`endif
    fc = $fopen("regfile_coverage.csv", "w"); $fwrite(fc, "coverage_point,hits\n");
    for (int i = 0; i < 14; i++) begin $fwrite(fc, "%s,%0d\n", name[i], cov[i]); chk(64'(cov[i] > 0), 1, {"coverage: ", name[i]}); end
    for (int i = 0; i < 32; i++) if (r1n[i] > 0 && r2n[i] > 0 && wn[i] > 0) idx++;
    $fwrite(fc, "indices read on both ports and written,%0d of 32\n", idx); $fclose(fc); chk(64'(idx), 32, "every index exercised");
    finish_test();
  end
endmodule
