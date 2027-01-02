// Memory responsibility: one request in MEM for a load or a store, load value and final status. Address, data, byte enable and write intent come from EX/MEM only.
// A store writes in MEM. Nothing older can remove it: the instruction in WB was already accepted in MEM.
module edurv32_core_memory (
  input  logic                      valid_i,
  input  edurv32_pipe_pkg::ex_mem_t ex_mem_i,
  input  logic [31:0]               dmem_rdata_i,
  output logic                      dmem_req_o,
  output logic                      dmem_we_o,
  output logic [31:0]               dmem_addr_o,     // word address; all request signals are 0 without a request
  output logic [31:0]               dmem_wdata_o,
  output logic [3:0]                dmem_be_o,
  output logic                      accept_o,        // final status is supported (valid is not included)
  output edurv32_pipe_pkg::mem_wb_t mem_wb_o
);
  logic [31:0] word_addr, store_word, load_data;
  logic [3:0]  strobes;
  logic        read_raw, write_raw, access_misaligned_raw, raw_supported;
  edurv32_mem_path u_mem_path (
    .is_load_i(ex_mem_i.is_load), .is_store_i(ex_mem_i.is_store), .supported_i(ex_mem_i.mem_supported), .size_i(ex_mem_i.mem_size), .effective_addr_i(ex_mem_i.result),
    .mem_addr_o(word_addr), .mem_read_o(read_raw), .mem_write_o(write_raw), .access_misaligned_o(access_misaligned_raw)
  );
  edurv32_store_unit u_store (.rs2_data_i(ex_mem_i.store_data), .byte_offset_i(ex_mem_i.result[1:0]), .size_i(ex_mem_i.mem_size), .mem_wdata_o(store_word), .mem_wstrb_o(strobes));
  edurv32_load_unit u_load (.mem_rdata_i(dmem_rdata_i), .byte_offset_i(ex_mem_i.result[1:0]), .size_i(ex_mem_i.mem_size), .unsigned_i(ex_mem_i.load_unsigned), .load_data_o(load_data));
  edurv32_status_compose u_status (
    .ch9_supported_i(ex_mem_i.base_supported), .ch9_deferred_i(ex_mem_i.base_deferred), .ch9_illegal_i(ex_mem_i.base_illegal), .is_memory_i(ex_mem_i.is_load || ex_mem_i.is_store), .mem_supported_i(ex_mem_i.mem_supported), .mem_illegal_i(ex_mem_i.mem_illegal),
    .access_misaligned_i(access_misaligned_raw), .target_misaligned_i(ex_mem_i.target_misaligned), .internal_illegal_i(ex_mem_i.internal_illegal),
    .raw_supported_o(raw_supported), .supported_o(mem_wb_o.supported), .deferred_o(mem_wb_o.deferred), .illegal_o(mem_wb_o.illegal), .access_misaligned_o(mem_wb_o.access_misaligned), .target_misaligned_o(mem_wb_o.target_misaligned)
  );
  edurv32_commit_compose u_compose (
    .raw_supported_i(raw_supported), .deferred_i(mem_wb_o.deferred), .illegal_i(mem_wb_o.illegal), .access_misaligned_i(mem_wb_o.access_misaligned), .target_misaligned_i(mem_wb_o.target_misaligned),
    .legacy_rf_we_i(ex_mem_i.rf_write), .legacy_wb_i(ex_mem_i.result), .load_i(ex_mem_i.is_load), .load_data_i(load_data), .accept_o(accept_o), .rf_we_o(mem_wb_o.rf_write), .rf_wdata_o(mem_wb_o.data)
  );
  assign dmem_req_o   = valid_i && accept_o && (read_raw || write_raw);
  assign dmem_we_o    = valid_i && accept_o && write_raw;
  assign dmem_addr_o  = dmem_req_o ? word_addr : 32'd0;
  assign dmem_wdata_o = dmem_we_o ? store_word : 32'd0;
  assign dmem_be_o    = dmem_we_o ? strobes : 4'b0000;
  assign mem_wb_o.pc           = ex_mem_i.pc;
  assign mem_wb_o.instr        = ex_mem_i.instr;
  assign mem_wb_o.next_pc      = accept_o ? ex_mem_i.next_pc : ex_mem_i.pc;   // an unhandled instruction does not advance
  assign mem_wb_o.rd           = ex_mem_i.rd;
  assign mem_wb_o.store        = write_raw;
  assign mem_wb_o.store_addr   = word_addr;
  assign mem_wb_o.store_data   = store_word;
  assign mem_wb_o.store_strobe = strobes;
endmodule
