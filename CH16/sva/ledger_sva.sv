// Shadow authority ledger (RTL16-004). Every fetched instruction gets a number in program order of the fetch. The shadow pipeline never removes anything;
// it only marks a number as rejected when an older owner changes the PC. Any effect of a rejected number is an error. It does not use the kill signals.
module edurv32_ledger_sva (input logic clk_i, rst_ni, fetch_valid_i, stall_o, redirect_o, stop_o, rf_we, dmem_write_o, dmem_read_o, commit_valid_o, supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o);
  typedef struct packed {logic v, bad; logic [31:0] n;} tok_t;
  tok_t id, ex, me, wb; logic [31:0] n, cut; logic act;
  assign act = redirect_o || stop_o; assign cut = stop_o ? me.n : ex.n;                            // number of the owner
  function automatic tok_t mark(input tok_t t); mark = t; if (act && t.v && t.n > cut) mark.bad = 1'b1; endfunction
  always_ff @(posedge clk_i or negedge rst_ni)
    if (!rst_ni) begin id <= '0; ex <= '0; me <= '0; wb <= '0; n <= 32'd1; end
    else begin
      wb <= mark(me); me <= mark(ex);
      if (stall_o) begin id <= mark(id); ex <= '0; end
      else begin ex <= mark(id); id <= mark('{v: fetch_valid_i, bad: 1'b0, n: n}); if (fetch_valid_i) n <= n + 32'd1; end
    end
  default disable iff (!rst_ni);
  a_rejected_rf:       assert property (@(posedge clk_i) rf_we |-> wb.v && !wb.bad);
  a_rejected_store:    assert property (@(posedge clk_i) dmem_write_o |-> wb.v && !wb.bad);
  a_rejected_commit:   assert property (@(posedge clk_i) commit_valid_o || supported_o || deferred_o || illegal_o || access_misaligned_o || target_misaligned_o |-> wb.v && !wb.bad);
  a_rejected_read:     assert property (@(posedge clk_i) dmem_read_o |-> me.v && !me.bad);
  a_rejected_redirect: assert property (@(posedge clk_i) redirect_o |-> ex.v && !ex.bad);
  a_accepted_reports:  assert property (@(posedge clk_i) wb.v && !wb.bad |-> supported_o || deferred_o || illegal_o || access_misaligned_o || target_misaligned_o);
endmodule
bind edurv32_control_core edurv32_ledger_sva u_ledger (.*);
