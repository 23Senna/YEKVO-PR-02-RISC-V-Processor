# CH17 interface tables

Core boundary revision 1.0, frozen for Chapter 18. All internal connections: CH17/docs/connection_matrix.csv.

## edurv32_core

| Port | Direction | Width | Meaning | Time | Idle value |
|---|---|---|---|---|---|
| clk_i | in | 1 | Clock, rising edge | - | - |
| rst_ni | in | 1 | Reset, active low, acts without a clock edge, released after a falling edge in the tests | - | 1 |
| imem_addr_o | out | 32 | Address of the instruction, multiple of 4 | Always valid | PC |
| imem_rdata_i | in | 32 | Instruction at this address | Same cycle | - |
| dmem_req_o | out | 1 | The instruction in MEM is a valid, permitted load or store | MEM | 0 |
| dmem_we_o | out | 1 | Request is a store | MEM | 0 |
| dmem_addr_o | out | 32 | Word address (bits 1:0 = 0) | MEM | 0 |
| dmem_wdata_o | out | 32 | Store data in its byte lanes | MEM | 0 |
| dmem_be_o | out | 4 | Bytes to write; 0 for a load | MEM | 0 |
| dmem_rdata_i | in | 32 | Word at this address | Same cycle | - |
| commit_valid_o | out | 1 | A supported instruction commits | WB | 0 |
| commit_status_o | out | 5 | supported, deferred, illegal, access misaligned, target misaligned | WB | 0 |
| commit_pc_o, commit_insn_o, commit_next_pc_o | out | 32 | Identity and next PC | WB | not used |
| commit_rd_we_o, commit_rd_addr_o, commit_rd_data_o | out | 1, 5, 32 | Register write | WB | 0 |
| commit_store_o, commit_mem_addr_o, commit_mem_wdata_o, commit_mem_be_o | out | 1, 32, 32, 4 | Store of this instruction, done one cycle earlier | WB | not used |

Inside: PC and next PC, pipeline state, decode, register file, hazard, ALU, memory request, redirect, commit, trace. Outside: memories, clock source, board reset, peripherals, bus, caches, traps, test structures.

Limits: both memories answer in the same cycle, no wait states, no interrupt, no privilege, no prediction.

## Blocks

| Block | In | Out |
|---|---|---|
| edurv32_core_decode | IF/ID, two operand values | rs1, rs2, use bits, ID/EX bundle |
| edurv32_core_hazard | Reader fields of ID and EX; producer fields of EX, MEM, WB | stall, two selects for EX, two selects for ID |
| edurv32_core_execute | ID/EX, selects, two producer values | operands, taken, permitted, target, EX/MEM bundle |
| edurv32_core_redirect | Decision with owner PC, final status of MEM | redirect, target, stop, kill for IF, ID, EX |
| edurv32_core_memory | EX/MEM with valid bit, loaded word | memory request, permission, MEM/WB bundle |
| edurv32_core_commit | MEM/WB fields with valid bit | permission, register write, store, status |
| edurv32_flow_next, edurv32_pipe_reg, edurv32_pc, edurv32_regfile, edurv32_operand_mux | as in Chapters 5, 7, 14, 15, 16 | unchanged |
