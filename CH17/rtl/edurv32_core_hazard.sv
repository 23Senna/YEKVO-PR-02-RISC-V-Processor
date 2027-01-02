// Data-hazard responsibility (Chapter 15): which value is fresh, and when must the instruction in ID wait. It owns no state.
module edurv32_core_hazard (
  input  logic       id_valid_i,          // consumer in ID
  input  logic       id_use_rs1_i,
  input  logic       id_use_rs2_i,
  input  logic [4:0] id_rs1_i,
  input  logic [4:0] id_rs2_i,
  input  logic       ex_valid_i,          // in EX: consumer, and producer of a load value
  input  logic       ex_load_i,
  input  logic       ex_mem_supported_i,
  input  logic [4:0] ex_rd_i,
  input  logic       ex_use_rs1_i,
  input  logic       ex_use_rs2_i,
  input  logic [4:0] ex_rs1_i,
  input  logic [4:0] ex_rs2_i,
  input  logic       mem_valid_i,         // producer in MEM
  input  logic       mem_permitted_i,
  input  logic       mem_rf_write_i,
  input  logic       mem_load_i,          // the value of a load is not yet in EX/MEM
  input  logic [4:0] mem_rd_i,
  input  logic       wb_valid_i,          // producer in WB
  input  logic       wb_permitted_i,
  input  logic       wb_write_i,
  input  logic [4:0] wb_rd_i,
  output logic       stall_o,
  output logic [1:0] fwd_a_o,             // 00 ID/EX, 01 MEM/WB, 10 EX/MEM
  output logic [1:0] fwd_b_o,
  output logic       wb_to_rs1_o,         // ID takes the value that is written in this cycle
  output logic       wb_to_rs2_o
);
  /* verilator lint_off PINCONNECTEMPTY */
  edurv32_stall_control u_stall (
    .if_id_valid_i(id_valid_i), .use_rs1_i(id_use_rs1_i), .use_rs2_i(id_use_rs2_i), .rs1_i(id_rs1_i), .rs2_i(id_rs2_i), .id_ex_valid_i(ex_valid_i), .id_ex_load_i(ex_load_i && ex_mem_supported_i), .id_ex_rd_i(ex_rd_i),
    .stall_o(stall_o), .pc_en_o(), .if_id_en_o(), .id_ex_valid_o()
  );
  /* verilator lint_on PINCONNECTEMPTY */
  edurv32_forward_select u_forward (
    .use_rs1_i(ex_use_rs1_i), .use_rs2_i(ex_use_rs2_i), .rs1_i(ex_rs1_i), .rs2_i(ex_rs2_i),
    .ex_mem_valid_i(mem_valid_i), .ex_mem_permitted_i(mem_permitted_i), .ex_mem_write_i(mem_rf_write_i || mem_load_i), .ex_mem_ready_i(!mem_load_i), .ex_mem_rd_i(mem_rd_i),
    .mem_wb_valid_i(wb_valid_i), .mem_wb_permitted_i(wb_permitted_i), .mem_wb_write_i(wb_write_i), .mem_wb_rd_i(wb_rd_i), .sel_a_o(fwd_a_o), .sel_b_o(fwd_b_o)
  );
  edurv32_hazard_compare u_wb_rs1 (.use_i(id_use_rs1_i), .rs_i(id_rs1_i), .valid_i(wb_valid_i), .permitted_i(wb_permitted_i), .write_i(wb_write_i), .rd_i(wb_rd_i), .match_o(wb_to_rs1_o));
  edurv32_hazard_compare u_wb_rs2 (.use_i(id_use_rs2_i), .rs_i(id_rs2_i), .valid_i(wb_valid_i), .permitted_i(wb_permitted_i), .write_i(wb_write_i), .rd_i(wb_rd_i), .match_o(wb_to_rs2_o));
endmodule
