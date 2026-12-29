module edurv32_mux #(
  parameter int unsigned NUM   = 4,
  parameter int unsigned WIDTH = 32,
  localparam int unsigned SELW = (NUM > 1) ? $clog2(NUM) : 1
) (
  input  logic [NUM*WIDTH-1:0] data_i,
  input  logic [SELW-1:0]      sel_i,
  output logic [WIDTH-1:0]     y_o,
  output logic                 sel_illegal_o
);
  if (NUM < 2 || NUM > 16 || WIDTH < 1) begin : g_bad_config
    $error("edurv32_mux: NUM must be 2..16 and WIDTH at least 1");
  end

  always_comb begin
    y_o           = '0;
    sel_illegal_o = 1'b1;
    for (int unsigned i = 0; i < NUM; i++) begin
      if (sel_i == SELW'(i)) begin
        y_o           = data_i[i*WIDTH +: WIDTH];
        sel_illegal_o = 1'b0;
      end
    end
  end
endmodule
