# CH11 interface tables

| Module | Port | Direction | Width | Meaning |
|---|---|---|---|---|
| edurv32_status_compose | ch9_supported_i, ch9_deferred_i, ch9_illegal_i | in | 1 | Chapter 9 status, unchanged |
| edurv32_status_compose | is_memory_i, mem_supported_i, mem_illegal_i | in | 1 | Chapter 10 memory decode |
| edurv32_status_compose | access_misaligned_i, target_misaligned_i, internal_illegal_i | in | 1 | Alignment results; any illegal route, operation or immediate kind |
| edurv32_status_compose | supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o | out | 1 | Final status, exactly one is 1 |
| edurv32_status_compose | raw_supported_o | out | 1 | Supported by Chapter 9 or 10, before the fault checks |
| edurv32_commit_compose | raw_supported_i, four fault inputs | in | 1 | Decide the acceptance |
| edurv32_commit_compose | legacy_rf_we_i, legacy_wb_i, load_i, load_data_i | in | 1, 32, 1, 32 | The two sources for rd |
| edurv32_commit_compose | accept_o, rf_we_o, rf_wdata_o | out | 1, 1, 32 | Accepted; register write; value |

## edurv32_singlecycle_core (frozen for later comparison)

| Port | Direction | Width | Meaning |
|---|---|---|---|
| clk_i, rst_ni | in | 1 | Rising edge; asynchronous active-low reset, PC = 0 |
| imem_addr_o, imem_rdata_i | out, in | 32 | Fetch address = PC; word in the same cycle |
| mem_addr_o, mem_read_o, mem_write_o, mem_wdata_o, mem_wstrb_o | out | 32, 1, 1, 32, 4 | Chapter 10 memory port |
| mem_rdata_i | in | 32 | Read word in the same cycle |
| supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o | out | 1 | Final status |
| commit_valid_o, commit_pc_o, commit_insn_o | out | 1, 32, 32 | Accepted instruction of this cycle |
| commit_rd_we_o, commit_rd_addr_o, commit_rd_data_o | out | 1, 5, 32 | Register commit; 0 for x0 |

The port list in book section 11.4.2 prints some memory widths in the wrong order, for example mem_write_o with 32 bits. The widths of the listing in 11.5.3 are used.

## Trace row

program, cycle, pc, instruction, status, next_pc, rd_we, rd, rd_data, mem_read, mem_write, mem_addr, mem_wstrb, mem_wdata. Fields without meaning are written as 0. next_pc is the fetch address after the clock edge.
