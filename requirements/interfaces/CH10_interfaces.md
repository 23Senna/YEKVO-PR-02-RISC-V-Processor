# CH10 interface tables

| Module | Port | Direction | Width | Meaning |
|---|---|---|---|---|
| edurv32_mem_decode | opcode_i, funct3_i | in | 7, 3 | Chapter 6 fields |
| edurv32_mem_decode | is_load_o, is_store_o, size_o, load_unsigned_o | out | 1, 1, 2, 1 | Size 0 = byte, 1 = halfword, 2 = word |
| edurv32_mem_decode | supported_o, illegal_o | out | 1 | Legal load or store; bad funct3 |
| edurv32_load_unit | mem_rdata_i, byte_offset_i, size_i, unsigned_i | in | 32, 2, 2, 1 | Aligned memory word and selection |
| edurv32_load_unit | load_data_o | out | 32 | Extended value for rd |
| edurv32_store_unit | rs2_data_i, byte_offset_i, size_i | in | 32, 2, 2 | Source and position |
| edurv32_store_unit | mem_wdata_o, mem_wstrb_o | out | 32, 4 | Data in its lanes, one enable bit per byte |
| edurv32_mem_path | is_load_i, is_store_i, supported_i, size_i, effective_addr_i | in | - | Decoded access and address |
| edurv32_mem_path | mem_addr_o, mem_read_o, mem_write_o, access_misaligned_o | out | 32, 1, 1, 1 | Aligned address, requests, rejected access |
| edurv32_mem_compose | Chapter 9 status, memory decode, access_misaligned_i | in | - | Inputs of the final status |
| edurv32_mem_compose | supported_o, deferred_o, illegal_o, load_commit_o | out | 1 | Final status; load value goes to rd |
| edurv32_mem_core | clk_i, rst_ni, run_i, instruction_i, mem_rdata_i | in | 1, 1, 1, 32, 32 | Same-cycle read data |
| edurv32_mem_core | mem_addr_o, mem_read_o, mem_write_o, mem_wdata_o, mem_wstrb_o | out | 32, 1, 1, 32, 4 | Local data-memory port |
| edurv32_mem_core | pc_o, values, status, rf_commit_o | out | - | As in Chapter 9 |
| edurv32_teaching_memory | read port, write port with four byte enables | - | - | 4 KB; address bits above 11 are ignored |

## Local memory port, frozen for Chapters 10 and 11

| Rule | Value |
|---|---|
| Byte order | Little-endian: offset 0 is bits [7:0], offset 3 is bits [31:24] |
| Address | Effective address with bits [1:0] = 0 |
| Read | Data returns in the same cycle |
| Write | At the rising clock edge, only the enabled bytes |
