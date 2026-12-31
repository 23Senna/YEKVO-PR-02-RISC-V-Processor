// funct3[2:1] selects the relation and funct3[0] inverts it.
module edurv32_branch_compare (
  input  logic [31:0] rs1_i,
  input  logic [31:0] rs2_i,
  input  logic [2:0]  funct3_i,
  output logic        taken_o,
  output logic        illegal_o
);
  logic equal, less_signed, less_unsigned, relation;

  assign equal         = (rs1_i == rs2_i);
  assign less_signed   = ($signed(rs1_i) < $signed(rs2_i));
  assign less_unsigned = (rs1_i < rs2_i);

  always_comb begin
    relation  = 1'b0;
    illegal_o = 1'b0;
    unique case (funct3_i[2:1])
      2'b00:   relation = equal;
      2'b10:   relation = less_signed;
      2'b11:   relation = less_unsigned;
      default: illegal_o = 1'b1;
    endcase
  end

  assign taken_o = !illegal_o && (relation ^ funct3_i[0]);
endmodule
