# CH14 interface tables

| Module | Port | Direction | Width | Meaning |
|---|---|---|---|---|
| edurv32_pipe_reg | clk_i, rst_ni | in | 1 | Rising edge; asynchronous active-low reset |
| edurv32_pipe_reg | en_i | in | 1 | 1: take valid and payload together; 0: keep both |
| edurv32_pipe_reg | valid_i, valid_o | in, out | 1 | The slot contains an instruction |
| edurv32_pipe_reg | payload_i, payload_o | in, out | W | All fields of one instruction |
| edurv32_pipe_front | fetch_valid_i, if_id_i, if_id_valid_o, if_id_o | in, out | 1, 64 | IF/ID boundary |
| edurv32_pipe_front | id_ex_i, id_ex_valid_o, id_ex_o | in, out | 192, 1 | ID/EX boundary |
| edurv32_pipe_back | id_ex_valid_i, ex_mem_i, ex_mem_valid_o, ex_mem_o | in, out | 1, 178 | EX/MEM boundary |
| edurv32_pipe_back | mem_wb_i, mem_wb_valid_o, mem_wb_o | in, out | 208, 1 | MEM/WB boundary |
| edurv32_pipe_commit_gate | valid_i, illegal_i, deferred_i, access_misaligned_i, target_misaligned_i | in | 1 | State of the instruction in WB |
| edurv32_pipe_commit_gate | rf_write_i, rd_i, store_i | in | 1, 5, 1 | What the instruction wants to change |
| edurv32_pipe_commit_gate | commit_ok_o, rf_we_o, mem_we_o | out | 1 | Permission to commit, to write a register, to write memory |

## edurv32_pipeline_core

| Port | Direction | Width | Meaning |
|---|---|---|---|
| clk_i, rst_ni | in | 1 | As above; reset gives PC 0 and five empty stages |
| fetch_valid_i | in | 1 | 1: fetch an instruction; 0: put an empty slot into the pipeline |
| imem_addr_o, imem_rdata_i | out, in | 32 | Instruction memory, zero-wait |
| dmem_raddr_o, dmem_read_o, dmem_rdata_i | out, out, in | 32, 1, 32 | Read port, used in MEM, answer in the same cycle |
| dmem_waddr_o, dmem_write_o, dmem_wdata_o, dmem_wstrb_o | out | 32, 1, 32, 4 | Write port, used in WB |
| supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o | out | 1 | Exactly one is 1 when WB has an instruction, else all 0 |
| commit_valid_o, commit_pc_o, commit_insn_o, commit_next_pc_o | out | 1, 32, 32, 32 | Commit record |
| commit_rd_we_o, commit_rd_addr_o, commit_rd_data_o | out | 1, 5, 32 | Register write of the commit |
| stage_valid_o | out | 5 | IF, ID, EX, MEM, WB contain an instruction; for trace only |

## Fields of the stage boundaries and their users

| Field | IF/ID | ID/EX | EX/MEM | MEM/WB | Used for | HDS |
|---|---|---|---|---|---|---|
| valid | x | x | x | x | Permission for reads and writes | HDS-PL-005, 018 |
| pc | x | x | x | x | AUIPC and targets in EX; commit record | HDS-PL-011, 030 |
| instr | x | x | x | x | Decode in ID; commit record | HDS-PL-011, 030 |
| rs1_value, imm | | x | | | ALU and target in EX | HDS-PL-012, 023 |
| rs2_value, store_data | | x | x | x | ALU in EX; store in WB | HDS-PL-013, 027 |
| alu_op, a_sel, b_sel, wb_sel | | x | | | Calculation in EX | HDS-PL-012 |
| is_branch, is_jal, is_jalr, funct3 | | x | | | Next address in EX | HDS-PL-012 |
| rd | | x | x | x | Register number in WB | HDS-PL-026 |
| rf_write | | x | x | x | Register write in WB | HDS-PL-025 |
| is_load, is_store, mem_size, load_unsigned | | x | x | | Memory path in MEM | HDS-PL-024 |
| result | | | x | | Value for rd, or address for MEM | HDS-PL-013 |
| next_pc | | | x | x | PC after the commit | HDS-PL-P02 |
| data | | | | x | Value for rd in WB | HDS-PL-026 |
| store, store_addr, store_strobe | | | | x | Memory write in WB | HDS-PL-027, 029 |
| Chapter 9 and 10 status, internal_illegal, target_misaligned | | x | x | | Final status in MEM | HDS-PL-034 |
| Five final status bits | | | | x | Commit gate | HDS-PL-025, 034 |

target_misaligned starts in EX/MEM. Every field has a user in a later stage. Two user signals have no field: fetch_valid_i itself becomes valid, and the final status is made in MEM.

## Review notes for RTL14-002

Every field of IF/ID and ID/EX was compared with the stages behind it.

| Question | Finding |
|---|---|
| Field without a later user? | None. pc is used in EX and in the commit record. instr is used in ID; after ID it is only kept for the commit record. |
| Could a field be removed? | instr after ID/EX, if the commit record does not need the instruction word. It is kept, because the trace comparison uses it. |
| Later user without a field? | None. fetch_valid_i becomes valid, and the final status is made in MEM. |
| Field from the wrong instruction? | Not in the repaired RTL: 2,000 cycles with different neighbors. The defect "ID/EX takes the PC of the younger token" is detected. |

Review by a second person: OPEN.
