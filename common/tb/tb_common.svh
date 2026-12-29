// Shared self-checking helpers. A test passes only if every check matched and at least one ran.
int errors = 0;
int checks = 0;
task automatic chk(input logic [63:0] got, input logic [63:0] exp, input string what);
  checks++;
  if (got !== exp) begin
    errors++;
    if (errors <= 5)
      $display("MISMATCH t=%0t %s expected=%0h actual=%0h", $time, what, exp, got);
  end
endtask
task automatic finish_test();
  if (errors == 0 && checks > 0) $display("RESULT PASS checks=%0d", checks);
  else $display("RESULT FAIL checks=%0d errors=%0d", checks, errors);
  $finish;
endtask
initial if ($test$plusargs("VCD")) begin $dumpfile("wave.vcd"); $dumpvars; end
