// Which register fields does this instruction really read? An unhandled instruction reads nothing.
module edurv32_source_use (
  input  logic [6:0] opcode_i,
  input  logic       supported_i,
  output logic       use_rs1_o,
  output logic       use_rs2_o
);
  always_comb begin
    use_rs1_o = 1'b0;
    use_rs2_o = 1'b0;
    if (supported_i) begin
      case (opcode_i)
        7'h33, 7'h23, 7'h63: begin   // register-register, store, branch
          use_rs1_o = 1'b1;
          use_rs2_o = 1'b1;
        end
        7'h13, 7'h03, 7'h67: use_rs1_o = 1'b1;   // immediate, load, JALR
        default: ;                               // LUI, AUIPC, JAL read no register
      endcase
    end
  end
endmodule
