// Request 7 has the highest priority.
module edurv32_priority8 (
  input  logic [7:0] request_i,
  output logic [2:0] index_o,
  output logic       valid_o
);
  always_comb begin
    index_o = 3'd0;
    valid_o = 1'b1;
    if      (request_i[7]) index_o = 3'd7;
    else if (request_i[6]) index_o = 3'd6;
    else if (request_i[5]) index_o = 3'd5;
    else if (request_i[4]) index_o = 3'd4;
    else if (request_i[3]) index_o = 3'd3;
    else if (request_i[2]) index_o = 3'd2;
    else if (request_i[1]) index_o = 3'd1;
    else if (request_i[0]) index_o = 3'd0;
    else valid_o = 1'b0;
  end
endmodule
