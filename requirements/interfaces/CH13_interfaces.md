# CH13 interface tables

| Module | Port | Direction | Width | Meaning |
|---|---|---|---|---|
| edurv32_mc_controller | clk_i, rst_ni | in | 1 | Rising edge; asynchronous active-low reset to FETCH |
| edurv32_mc_controller | is_memory_i, early_unhandled_i, mem_complete_i | in | 1 | Load or store; deferred or illegal; memory has answered |
| edurv32_mc_controller | phase_o | out | 3 | 0 FETCH, 1 DECODE, 2 EXECUTE, 3 MEMORY, 4 COMMIT, 5 to 7 invalid |
| edurv32_mc_controller | ir_we_o, operand_we_o, exec_we_o, mem_phase_o, mdr_we_o, commit_o | out | 1 | One owner per phase |
| edurv32_mc_controller | invalid_state_o | out | 1 | The state code is 5, 6 or 7 |
| edurv32_mc_state | clk_i, rst_ni | in | 1 | As above; reset clears all registers |
| edurv32_mc_state | ir_we_i, operand_we_i, exec_we_i, mdr_we_i, release_i | in | 1 | Write enables; release_i clears instr_valid_q |
| edurv32_mc_state | instr_i, pc_i, rs1_value_i, rs2_value_i, imm_i, exec_value_i, mem_rdata_i | in | 32 | Values to keep |
| edurv32_mc_state | cond_i | in | 1 | Redirect decision |
| edurv32_mc_state | instr_valid_q, cond_q | out | 1 | An instruction is active; stored decision |
| edurv32_mc_state | instr_q, instr_pc_q, a_q, b_q, imm_q, exec_q, mdr_q | out | 32 | Temporary registers |
| edurv32_mc_commit_gate | commit_i, accept_i, rf_write_i, store_i | in | 1 | COMMIT phase; accepted; register write and store wanted |
| edurv32_mc_commit_gate | rf_we_o, mem_write_o, pc_we_o | out | 1 | Released effects |

## edurv32_multicycle_core

The ports have the same names, directions and widths as edurv32_singlecycle_core. One output is added.

| Port | Direction | Width | Difference from Chapter 11 |
|---|---|---|---|
| phase_o | out | 3 | New, for trace and debugging only |
| mem_read_o | out | 1 | 1 only in MEMORY |
| mem_write_o, mem_wstrb_o | out | 1, 4 | Not 0 only in COMMIT |
| supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o | out | 1 | 0 outside COMMIT |
| commit_valid_o, commit_rd_we_o | out | 1 | 1 only in COMMIT |
