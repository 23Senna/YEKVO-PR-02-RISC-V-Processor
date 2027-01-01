# HDS CH11 Complete single-cycle core

| ID | Requirement (summary of the book's table) | Test | Assertion |
|---|---|---|---|
| HDS-CORE-001 | Instruction address = PC | RTL11-003, RTL11-004 | a_fetch |
| HDS-CORE-002 | Instruction word returns in the same cycle | RTL11-003 | - |
| HDS-CORE-003 | PC is 0 after reset | RTL11-003 | a_reset |
| HDS-CORE-004 | Only the Chapter 5 register file keeps x0 at 0 | RTL11-004 Boundary | a_load_x0 |
| HDS-CORE-005 | Fields and immediates come from Chapter 6, unchanged | RTL11-003 | - |
| HDS-CORE-006 | Non-memory control comes from Chapter 9, unchanged | RTL11-003 | - |
| HDS-CORE-007 | Loads and stores use the deferred class of Chapter 9 without changing it | RTL11-001 | a_memory |
| HDS-CORE-008 | Chapter 8 selector meanings are kept | RTL11-004 | - |
| HDS-CORE-009 | Write-back code 3 stays reserved | RTL11-005 | a_code3 |
| HDS-CORE-010 | Load and store address = rs1 + immediate | RTL11-004, RTL11-005 | a_address |
| HDS-CORE-011 | The address uses the existing ALU addition | RTL11-004 | a_address |
| HDS-CORE-012 | Branch, JAL and JALR follow Chapter 7 | RTL11-004 | a_next_pc |
| HDS-CORE-013 | The memory port follows Chapter 10 | RTL11-004 | a_no_bad_memory |
| HDS-CORE-014 | A load to x0 still reads memory | RTL11-004, RTL11-005 | a_load_reads |
| HDS-CORE-015 | A store never writes a register | RTL11-005 | a_store_no_rf_commit |
| HDS-CORE-016 | Load data enters through the second selector | RTL11-002, RTL11-004 | - |
| HDS-CORE-017 | FENCE, ECALL and EBREAK stay deferred | RTL11-001, RTL11-004 Stops | - |
| HDS-CORE-018 | Unknown or malformed encodings are illegal | RTL11-004 Stops, RTL11-005 | - |
| HDS-CORE-019 | Accepted = supported and no fault | RTL11-002 | a_accept, a_supported_commits |
| HDS-CORE-020 | An accepted instruction moves the PC to the Chapter 7 next PC | RTL11-004 | a_next_pc |
| HDS-CORE-021 | Any other status holds the PC | RTL11-004 Stops | a_hold_pc |
| HDS-CORE-022 | Any other status blocks the register write | RTL11-002, RTL11-004 Stops | a_no_bad_rf_commit, a_write |
| HDS-CORE-023 | Any other status blocks the memory write | RTL11-004 Stops | a_no_bad_memory |
| HDS-CORE-024 | Data misalignment is reported separately | RTL11-001, RTL11-004 Stops | - |
| HDS-CORE-025 | Target misalignment is reported separately | RTL11-001, RTL11-004 Stops | - |
| HDS-CORE-026 | The five final status values exclude each other | RTL11-001 | a_onehot, a_status_onehot |
| HDS-CORE-027 | An internal illegal route, operation or immediate kind gives illegal | RTL11-001 | a_internal |
| HDS-CORE-028 | A load commits the extended value; a load to x0 only reads | RTL11-004 | a_load_x0 |
| HDS-CORE-029 | Other instructions commit the Chapter 8 value | RTL11-002, RTL11-004 | - |
| HDS-CORE-030 | A store shows data and strobes and changes no register | RTL11-004 | a_store_no_rf_commit |
| HDS-CORE-031 | The trace reports PC and instruction in every cycle | RTL11-004 | a_fetch |
| HDS-CORE-032 | The trace reports a register commit with rd and data | RTL11-004 | - |
| HDS-CORE-033 | The trace separates a load read from a store write | RTL11-004 | - |
| HDS-CORE-034 | Outputs are known for every controlled input | RTL11-004 Random | - (X check in the testbench) |
| HDS-CORE-035 | The program model is independent of the RTL | NB11-001, NB11-003 | - |
| HDS-CORE-036 | The first divergence is compared, not only the end result | NB11-002, RTL11-004 | - |
| HDS-CORE-037 | Required defects give FAIL, and PASS after repair | RTL11-005 | - |
| HDS-CORE-038 | Zero-wait memories are a project decision | ADR-CH11-001 | - |
| HDS-CORE-039 | No claim about traps, CSR, cache, MMU, bus timing or ASIC timing | Scope statement | - |
| HDS-CORE-040 | Chapters 4 to 10 do not change silently | RTL11-003 (hash check) | - |

## Scope

Done: all 37 RV32I instructions of the profile, one per clock cycle, with zero-wait memories.

Not done: FENCE, ECALL, EBREAK, traps, CSR, caches, bus handshake, timing closure, FPGA, ASIC.
