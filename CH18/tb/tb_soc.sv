// Whole-SoC test, cycle by cycle. Six checkers along the path of a request (table 18.4): fetch, request, ownership, target, external (TX line) and architecture (commit).
// Each reports its own first difference. Expected values come from CH18/model; the testbench only sets ROM words, RAM words and registers before a program starts.
module tb_soc #(parameter int DIV = 4);
  localparam int RW = 16384;
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, tx, stopped, lost; string SUITE, name; int fd, fo, fq, ni, nd, nr, nf, nx, nc, div, a, k, m, q, programs = 0, rows = 0, cycles = 0, sent = 0, requests = 0, cyc [0:RW-1], own [0:RW-1], fs [0:63], gone, halt_at; bit seen [0:5];
  logic [31:0] v, tp [0:RW-1], tw [0:RW-1], tn [0:RW-1], td [0:RW-1], ta [0:RW-1], tm [0:RW-1], regs [0:31], rom [0:255], mir [0:255], fin [0:255], w; logic [4:0] ts [0:RW-1], trd [0:RW-1]; logic [3:0] tb [0:RW-1]; logic twe [0:RW-1], tmr [0:RW-1], tmw [0:RW-1], r, line, acc; logic [7:0] fb [0:63], idx; logic [2:0] sel; logic [9:0] frame;
  always #5 clk = ~clk;
  edurv32_soc #(.UART_DIV(DIV)) dut (.clk_i(clk), .rst_ni(rst_n), .uart_tx_o(tx), .stopped_o(stopped), .unmapped_o(lost));
  // names for the waveforms
  wire [31:0] ia = dut.imem_addr, addr = dut.dmem_addr, wd = dut.dmem_wdata, rdat = dut.dmem_rdata, cpc = dut.commit_pc; wire req = dut.dmem_req, we = dut.dmem_we, sram = dut.sel_ram, suart = dut.sel_uart, none = dut.unmapped, take = dut.uart_accept, busy = dut.uart_busy; wire [3:0] be = dut.dmem_be; wire [4:0] st = dut.commit_status;
  function automatic string cname(input int c); return c == 0 ? "fetch" : c == 1 ? "request" : c == 2 ? "ownership" : c == 3 ? "target" : c == 4 ? "external" : "architecture"; endfunction
  function automatic string nm(input logic [4:0] s); return s == 5'b10000 ? "supported" : s == 5'b01000 ? "deferred" : s == 5'b00100 ? "illegal" : s == 5'b00010 ? "access_misaligned" : s == 5'b00001 ? "target_misaligned" : "none_or_several"; endfunction
  task automatic f(input int c, input string field, input logic [31:0] got, input logic [31:0] exp, input int cy);
    checks++; if (got !== exp) begin errors++; if (!seen[c]) begin seen[c] = 1; $display("MISMATCH t=%0t checker=%s program=%s cycle=%0d field=%s expected=%0h actual=%0h", $time, cname(c), name, cy, field, exp, got); end end
  endtask
  initial begin
    for (int i = 0; i < 6; i++) seen[i] = 0; if (!$value$plusargs("SUITE=%s", SUITE)) SUITE = "char";
    fd = $fopen({"vec/", SUITE, ".txt"}, "r"); fo = $fopen({"trace_", SUITE, "_rtl.csv"}, "w"); $fwrite(fo, "program,cycle,pc,instruction,status,next_pc,rd_we,rd,rd_data\n");
    fq = $fopen({"requests_", SUITE, "_rtl.csv"}, "w"); $fwrite(fq, "program,cycle,pc,write,address,byte_enable,write_data,read_data,sel_ram,sel_uart,unmapped,uart_accept,ram_word_before,ram_word_after\n");
    while ($fscanf(fd, " P %s %d %d %d %d %d %d %d", name, ni, nd, nr, nf, nx, nc, div) == 8) begin
      chk(64'(div), 64'(DIV), "clock cycles per bit"); programs++; rst_n = 0; #1; f(4, "tx_in_reset", 32'(tx), 1, 0); f(4, "flags_in_reset", 32'({stopped, lost}), 0, 0);
      for (int i = 0; i < 256; i++) begin rom[i] = 0; mir[i] = 0; fin[i] = 0; end
      for (int i = 0; i < ni; i++) begin void'($fscanf(fd, "%d %h", a, v)); rom[a] = v; end
      regs[0] = 0; for (int i = 1; i < 32; i++) begin void'($fscanf(fd, "%h", v)); regs[i] = v; end
      for (int i = 0; i < nd; i++) begin void'($fscanf(fd, "%d %h", a, v)); mir[a] = v; end
      for (int i = 0; i < nr; i++) void'($fscanf(fd, "%h %h %b %h %b %h %h %b %b %h %b %h %d %d", tp[i], tw[i], ts[i], tn[i], twe[i], trd[i], td[i], tmr[i], tmw[i], ta[i], tb[i], tm[i], own[i], cyc[i]));
      for (int i = 0; i < nf; i++) void'($fscanf(fd, "%d %h", fs[i], fb[i])); for (int i = 0; i < nx; i++) begin void'($fscanf(fd, "%d %h", a, v)); fin[a] = v; end
      for (int i = 0; i < 256; i++) begin dut.u_rom.words[i] = rom[i]; dut.u_ram.words[i] <= mir[i]; end for (int i = 1; i < 32; i++) dut.u_core.u_regfile.regs_q[i] <= regs[i];
      repeat (2) @(posedge clk); @(negedge clk); rst_n = 1; k = 0; m = 0; q = -1; gone = nc + 9; halt_at = nc + 9; for (int i = nr - 1; i >= 0; i--) begin if (own[i] == 3) gone = cyc[i]; if (!ts[i][4]) halt_at = cyc[i] + 1; end
      for (int c = 1; c <= nc; c++) begin
        #1; cycles++; w = ia < 32'h400 ? rom[ia[9:2]] : 32'd0; f(0, "instruction", dut.imem_rdata, w, c);
        // request: the instruction in MEM in this cycle
        while (m < nr && cyc[m] < c) m++; r = m < nr && cyc[m] == c && own[m] != 0;
        f(1, "req", 32'(req), 32'(r), c); f(1, "we", 32'(we), 32'(r && tmw[m]), c); f(1, "addr", addr, r ? ta[m] : 0, c); f(1, "be", 32'(be), r ? 32'(tb[m]) : 0, c); f(1, "wdata", wd, r ? tm[m] : 0, c);
        // ownership
        sel = !r ? 3'b000 : own[m] == 1 ? 3'b100 : own[m] == 2 ? 3'b010 : 3'b001; f(2, "sel_ram", 32'(sram), 32'(sel[2]), c); f(2, "sel_uart", 32'(suart), 32'(sel[1]), c); f(2, "unmapped", 32'(none), 32'(sel[0]), c);
        // target: UART register, then (after the clock edge) the RAM word
        acc = q + 1 < nf && fs[q+1] == c; f(3, "uart_accept", 32'(take), 32'(acc), c); if (acc) f(3, "uart_byte", 32'(dut.u_uart.wdata_i), 32'(fb[q+1]), c);
        // external: the TX line in every cycle
        line = 1'b1; if (q >= 0 && c <= fs[q] + 10 * DIV) begin frame = {1'b1, fb[q], 1'b0}; line = frame[(c - fs[q] - 1) / DIV]; end f(4, "tx", 32'(tx), 32'(line), c); f(4, "unmapped_flag", 32'(lost), 32'(c > gone), c); f(4, "stopped_flag", 32'(stopped), 32'(c > halt_at), c);
        if (acc) begin q++; sent++; end
        // architecture: the instruction in WB
        r = k < nr && cyc[k] + 1 == c; if (k < nr) f(5, "commit", 32'(st != 0), 32'(r), c);
        if (r) begin
          f(5, "pc", cpc, tp[k], c); f(5, "instruction", dut.commit_insn, tw[k], c); f(5, "status", 32'(st), 32'(ts[k]), c); f(5, "next_pc", dut.commit_next_pc, tn[k], c); f(5, "rd_we", 32'(dut.commit_rd_we), 32'(twe[k]), c); f(5, "rd", dut.commit_rd_we ? 32'(dut.commit_rd_addr) : 0, 32'(trd[k]), c);
          f(5, "rd_data", dut.commit_rd_we ? dut.commit_rd_data : 0, td[k], c); f(5, "store", 32'(dut.commit_store), 32'(tmw[k]), c);
          if (SUITE != "boot_real") $fwrite(fo, "%s,%0d,%h,%h,%s,%h,%b,%0d,%h\n", name, c, cpc, dut.commit_insn, nm(st), dut.commit_next_pc, dut.commit_rd_we, dut.commit_rd_we ? dut.commit_rd_addr : 5'd0, dut.commit_rd_we ? dut.commit_rd_data : 32'd0); if (twe[k]) regs[trd[k]] = td[k]; k++; rows++;
        end
        idx = addr[9:2]; r = req; v = dut.u_ram.words[idx]; if (r) requests++;
        if (r && (SUITE != "boot_real" || we)) $fwrite(fq, "%s,%0d,%h,%b,%h,%b,%h,%h,%b,%b,%b,%b,%h,", name, c, dut.u_core.ex_mem_q.pc, we, addr, be, wd, we ? 32'd0 : rdat, sram, suart, none, take, v);
        if (m < nr && cyc[m] == c && own[m] == 1 && tmw[m]) for (int i = 0; i < 4; i++) if (tb[m][i]) mir[ta[m][9:2]][8*i +: 8] = tm[m][8*i +: 8];
        acc = r && (SUITE != "boot_real" || we); @(posedge clk); #1; if (r) f(3, "ram_word", dut.u_ram.words[idx], mir[idx], c); if (acc) $fwrite(fq, "%h\n", dut.u_ram.words[idx]); @(negedge clk);
      end
      f(5, "commit_count", 32'(k), 32'(nr), nc); f(3, "frame_count", 32'(q + 1), 32'(nf), nc); for (int i = 1; i < 32; i++) f(5, "register_state", dut.u_core.u_regfile.regs_q[i], regs[i], nc);
      for (int i = 0; i < 256; i++) begin f(3, "final_ram", dut.u_ram.words[i], fin[i], nc); f(3, "mirror", mir[i], fin[i], nc); end
    end
    chk(64'(programs > 0 && rows >= programs), 1, "vector file read"); $display("programs=%0d instructions=%0d cycles=%0d requests=%0d uart_bytes=%0d", programs, rows, cycles, requests, sent); $fclose(fo); $fclose(fq); finish_test();
  end
endmodule
module tb_soc_real; tb_soc #(.DIV(edurv32_soc_pkg::UART_DIV)) u_tb (); endmodule   // the divisor of the board
