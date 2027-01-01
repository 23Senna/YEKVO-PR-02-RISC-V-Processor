# HDS CH14 Five-stage pipeline

The book prints the rows 011 to 020, 021 to 030, 031 to 040 and 041 to 050 with shifted numbers, here and in Appendix D. The numbers below follow the order of the sentences. With this order HDS-PL-026 has the text that the book gives it in section 14.6.1.

| ID | Requirement (summary of the book's table) | Test | Assertion |
|---|---|---|---|
| HDS-PL-001 | Supported instructions keep their RISC-V meaning | RTL14-005, ISA14-001 to 003 | - |
| HDS-PL-002 | Instructions move through the stages in order | RTL14-005 | a_move_valid, a_move_pc |
| HDS-PL-003 | A younger instruction does not commit before an older one | RTL14-005, NB14-002 | a_move_pc |
| HDS-PL-004 | Commit can be distinguished from internal calculation | RTL14-005, NB14-002 | a_status |
| HDS-PL-005 | An empty slot never changes a register or memory | RTL14-004, NB14-004 | a_invalid_no_rf_write, a_invalid_no_mem_write |
| HDS-PL-006 | x0 stays 0 | RTL14-004, RTL14-005 Boundary | a_x0 |
| HDS-PL-007 | Load and store rules of Chapter 10 are kept | ISA14-002, ISA14-003, RTL14-005 | - |
| HDS-PL-008 | Illegal, deferred and misaligned have no effect | RTL14-004, RTL14-005 Boundary | a_status_no_effect, a_unhandled |
| HDS-PL-009 | The commit trace can be compared with the sequential model | RTL14-005, NB14-002 | - |
| HDS-PL-010 | The cycle schedule is not the definition of correct results | NB14-002 | - |
| HDS-PL-011 | IF/ID keeps PC, instruction and valid | RTL14-002 | a_move_pc |
| HDS-PL-012 | ID/EX keeps operands, control and status | RTL14-002 | a_move_instr, a_rd_owner |
| HDS-PL-013 | EX/MEM keeps result, identity, destination, intent, store data and status | RTL14-003 | a_rd_owner |
| HDS-PL-014 | MEM/WB keeps the final result and the pending side effect | RTL14-003 | a_rd_owner |
| HDS-PL-015 | One bundle belongs to one instruction | RTL14-002, RTL14-003, NB14-004 | a_move_pc, a_move_instr |
| HDS-PL-016 | A stage register changes only by its update, hold and reset rule | RTL14-001 | a_hold, a_update, a_reset |
| HDS-PL-017 | A held stage keeps data and control together | RTL14-001 | a_hold |
| HDS-PL-018 | An empty slot is shown by valid = 0, not by a special instruction | RTL14-005 (legal instruction on the input of empty slots) | a_invalid_no_rf_write |
| HDS-PL-019 | Data in an empty slot may be anything, but have no authority | RTL14-004, NB14-004 | a_invalid_no_rf_write, a_invalid_no_mem_write |
| HDS-PL-020 | No stage uses combinational data of a younger instruction | RTL14-002, RTL14-003, NB14-004 | a_rd_owner |
| HDS-PL-021 | IF creates instructions without a side effect | RTL14-005 | a_fetch |
| HDS-PL-022 | ID uses the instruction that is in ID | RTL14-005, NB14-004 | a_rd_owner |
| HDS-PL-023 | EX calculates for the instruction that is in EX | RTL14-005 (bundle checker) | - |
| HDS-PL-024 | MEM uses the memory rules for the instruction that is in MEM | RTL14-005, ISA14-002 | a_read_in_mem |
| HDS-PL-025 | WB allows side effects only for a valid and permitted instruction | RTL14-004 | a_invalid_no_rf_write, a_unhandled |
| HDS-PL-026 | Register destination and data belong to the same committed instruction | HDS14-001, NB14-004, RTL14-003 | a_rd_owner |
| HDS-PL-027 | Store address, data and strobe belong to the same committed store | ISA14-003, NB14-004 | - |
| HDS-PL-028 | No register write before commit | RTL14-005 | a_invalid_no_rf_write |
| HDS-PL-029 | No memory write before commit | RTL14-005 | a_invalid_no_mem_write |
| HDS-PL-030 | The commit record identifies the instruction | RTL14-005, NB14-002 | - |
| HDS-PL-031 | Reset empties all stages | RTL14-005 Reset | a_reset_no_commit |
| HDS-PL-032 | Reset suppresses register and memory writes | RTL14-005 Reset | a_reset_no_commit |
| HDS-PL-033 | After reset the first fetch is at PC 0 | RTL14-005 Reset | - |
| HDS-PL-034 | The status moves with its instruction | RTL14-003, RTL14-005 Boundary, NB14-004 | a_status |
| HDS-PL-035 | A suppressed instruction stays harmless even with old data | RTL14-004, RTL14-005 Boundary | a_unhandled |
| HDS-PL-036 | Each test says whether its program is inside the profile | NB14-003, all program tests | p_raw, p_mem, p_flow |
| HDS-PL-037 | RAW dependency on an unfinished result: Chapter 15 | ISA14-004 | p_raw |
| HDS-PL-038 | Taken control flow with younger instructions: Chapter 16 | ISA14-005 | p_flow |
| HDS-PL-039 | Tests outside the profile are not reported as unexplained failures | ISA14-004, ISA14-005 | - |
| HDS-PL-040 | The missing hazard support stays visible in documents, assertions and readiness | ADR-CH14-001, ISA14-004, ISA14-005 | p_raw, p_mem, p_flow |
| HDS-PL-041 | The architectural model knows no cycles | NB14-002 (Chapter 11 step model) | - |
| HDS-PL-042 | A separate schedule model predicts stages and commit cycles | NB14-001, RTL14-005 | a_move_valid |
| HDS-PL-043 | Directed tests compare commits with the architectural model | RTL14-005 | - |
| HDS-PL-044 | Boundary tests: fill, steady state, drain, reset, empty slots, status | RTL14-005 Boundary, RTL14-005 Reset | - |
| HDS-PL-045 | Random tests stay inside the profile, except for a rejection test | NB14-003, RTL14-005 Hazard-free random | p_raw, p_mem, p_flow |
| HDS-PL-046 | Assertions protect validity, order and side effects | RTL14-001, RTL14-004, RTL14-005 | all |
| HDS-PL-047 | Coverage of stages, classes, valid changes and commits | RTL14-005 (core_coverage.csv) | - |
| HDS-PL-048 | Representative stage, valid and commit defects are detected | NB14-004 | - |
| HDS-PL-049 | The first difference separates an architectural from a schedule error | NB14-004 | - |
| HDS-PL-050 | Tool versions, commands, revision, seeds and paths are recorded | evidence/CH14 | - |

## Project additions

| ID | Requirement | Test | Assertion |
|---|---|---|---|
| HDS-PL-P01 | A register may be read from 4 fetch slots after its writer; a load may read a word from 2 slots after a store to it | NB14-003, RTL14-005 Boundary | p_raw, p_mem |
| HDS-PL-P02 | A next PC other than PC + 4 is written when its instruction commits; the next instruction is fetched in the cycle after that | RTL14-005 Boundary | a_redirect, a_next_fetch |
| HDS-PL-P03 | An unhandled instruction gives its status in WB and its own PC as next PC | RTL14-005 Boundary | a_unhandled, a_redirect |
| HDS-PL-P04 | A load reads in MEM and a store writes in WB, possibly in the same cycle, so the data memory has a read port and a write port | RTL14-005, ISA14 Programs | a_read_in_mem |

## Scope

Done: the 37 instructions in five stages, with empty slots given from outside.

Not done: forwarding, stall (Chapter 15), flush, branch prediction (Chapter 16), wait states, traps, CSR, timing closure, FPGA, ASIC.
