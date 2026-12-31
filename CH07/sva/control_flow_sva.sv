module edurv32_control_flow_sva (input logic [31:0] pc_i, next_pc_o, link_o, input logic is_branch_i, is_jal_i, is_jalr_i, branch_taken_o, redirect_o, target_misaligned_o, illegal_o);
  always_comb begin
    a_link:       assert final (link_o == pc_i + 32'd4);
    a_default:    assert final (redirect_o || next_pc_o == pc_i + 32'd4);
    a_misaligned: assert final (target_misaligned_o == (redirect_o && next_pc_o[1:0] != 2'b00));
    a_illegal:    assert final (!illegal_o || !(redirect_o || branch_taken_o));
    a_jalr_bit0:  assert final (!(is_jalr_i && redirect_o) || !next_pc_o[0]);
    a_overlap:    assert final ($onehot0({is_branch_i, is_jal_i, is_jalr_i}) || illegal_o);
  end
endmodule
bind edurv32_control_flow edurv32_control_flow_sva u_sva (.*);
