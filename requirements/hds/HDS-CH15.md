# HDS CH15 Data hazards: forwarding and stall

The book tables print the numbers 001 to 050 shifted against the sentences. The numbers below follow the order of the sentences. With this order HDS-DH-026 has the text that the book gives it in section 15.4.

| ID | Requirement (summary of the book's table) | Test | Assertion |
|---|---|---|---|
| HDS-DH-001 | Dependent instructions keep their RISC-V meaning | RTL15-005, ISA15-001 to 005 | - |
| HDS-DH-002 | A RAW dependency exists only when the younger instruction really reads the value | NB15-001, RTL15-001 | a_stall_cause |
| HDS-DH-003 | The comparison uses the register numbers of the two instructions | RTL15-001 | a_rd_owner |
| HDS-DH-004 | A field that the instruction does not read makes no dependency | RTL15-001, RTL15-005 Boundary | a_fwd_a_default, a_fwd_b_default |
| HDS-DH-005 | x0 is never a producer | RTL15-001, RTL15-005 Boundary | a_fwd_a_exmem_is_eligible |
| HDS-DH-006 | Only a valid, permitted, older instruction with a register write is a producer | RTL15-001, RTL15-002 | a_fwd_a_exmem_is_eligible, a_fwd_a_memwb_is_youngest |
| HDS-DH-007 | The youngest older producer owns the value | NB15-003, RTL15-002, ISA15-002 | a_fwd_a_memwb_is_youngest |
| HDS-DH-008 | A younger instruction never supplies an older one | RTL15-005 (source checker) | a_move_pc |
| HDS-DH-009 | Forwarding is not a commit | RTL15-005 | a_invalid_no_rf_write |
| HDS-DH-010 | Commits equal the sequential model | RTL15-005 | - |
| HDS-DH-011 | A calculated result in EX/MEM is ready | NB15-002, RTL15-002 | a_fwd_a_exmem_is_eligible |
| HDS-DH-012 | A final value in MEM/WB is ready | NB15-002, RTL15-002 | a_fwd_a_memwb_is_youngest |
| HDS-DH-013 | A load value is not ready before the memory has answered | RTL15-002, ISA15-003 | a_fwd_a_exmem_is_eligible |
| HDS-DH-014 | After the wait the load value may be forwarded | ISA15-003 | a_fwd_a_memwb_is_youngest |
| HDS-DH-015 | Every producer class has an availability rule | NB15-002, RTL15-005 (matrix of 11 producers) | - |
| HDS-DH-016 | Address sources follow the same rule | RTL15-004 Stores, RTL15-005 | - |
| HDS-DH-017 | Store data come from the newest older producer | RTL15-004 Stores, ISA15-004 | - |
| HDS-DH-018 | Branch and jump operands may be forwarded; the wrong path belongs to Chapter 16 | ISA15-005 | p_flow |
| HDS-DH-019 | A suppressed instruction offers no value | RTL15-001, RTL15-002 | a_fwd_a_exmem_is_eligible |
| HDS-DH-020 | An empty slot is no producer, whatever its old fields contain | RTL15-001, RTL15-005 Dependent random, empty slots | a_fwd_a_exmem_is_eligible |
| HDS-DH-021 | Each used source is compared with all relevant older destinations | RTL15-002, RTL15-003 | a_fwd_a_default |
| HDS-DH-022 | Source-use information qualifies the comparison | RTL15-001 | a_stall_cause |
| HDS-DH-023 | Without a producer the operand comes from the register file path | RTL15-002 | a_fwd_a_default, a_fwd_b_default |
| HDS-DH-024 | EX/MEM has priority over MEM/WB | RTL15-002, HDS15-001 | a_fwd_a_memwb_is_youngest |
| HDS-DH-025 | MEM/WB supplies only when no younger producer exists | RTL15-002, HDS15-001 | a_fwd_a_memwb_is_youngest |
| HDS-DH-026 | The youngest legal older producer with a ready value supplies each used operand; if it is not ready, the reader waits | HDS15-001, NB15-003, RTL15-005 | all a_fwd, a_stall |
| HDS-DH-027 | A load in ID/EX that is read by the next instruction requests a stall | RTL15-003, ISA15-003 | a_stall_cause |
| HDS-DH-028 | A stall holds PC and IF/ID, lets older instructions continue and puts an empty slot into ID/EX | RTL15-003, NB15-004 | a_stall_holds_ifid, a_stall_injects_bubble |
| HDS-DH-029 | A stall doubles nothing | NB15-004, RTL15-005 | a_move_valid |
| HDS-DH-030 | A stall loses or changes nothing | NB15-004, RTL15-005 | a_stall_holds_ifid, a_move_if |
| HDS-DH-031 | x0 stays 0 and is ignored as producer | RTL15-005 Boundary | a_x0 |
| HDS-DH-032 | With several producers of one register the youngest wins | ISA15-002, RTL15-005 Boundary | a_fwd_a_memwb_is_youngest |
| HDS-DH-033 | Chains work without waiting for the register write | ISA15-001, RTL15-005 | - |
| HDS-DH-034 | The load-use wait is exactly one cycle with zero-wait memory | ISA15-003, NB15-004 | a_stall_one_cycle |
| HDS-DH-035 | Store data stay with their store | RTL15-004 Stores | - |
| HDS-DH-036 | The store address is forwarded separately from the store data | RTL15-004 Stores, RTL15-005 | - |
| HDS-DH-037 | No false dependency from immediate bits | RTL15-005 Boundary | a_fwd_b_default |
| HDS-DH-038 | A suppressed producer does not block an older valid one | RTL15-002 | - |
| HDS-DH-039 | Reset gives no stall and no forwarding | RTL15-005 Reset | a_reset_clean |
| HDS-DH-040 | No claim about redirect, flush and wrong path | ISA15 Control hazards, ADR-CH15-001 | p_flow |
| HDS-DH-041 | The architectural model knows no cycles and no forwarding | CH11 step model, NB15-002 | - |
| HDS-DH-042 | A separate model predicts producer, availability, forwarding and stall | CH15/model/availability.py | - |
| HDS-DH-043 | Commits, stalls and forwarding choices are compared | RTL15-005 | - |
| HDS-DH-044 | Boundary tests | RTL15-005 Boundary, RTL15-005 Reset | - |
| HDS-DH-045 | Random dependency chains; control hazards are classified | RTL15-005 Dependent random, ISA15 Control hazards | p_flow |
| HDS-DH-046 | Assertions | CH15/sva | all |
| HDS-DH-047 | Coverage of distance, source, stall, priority, operand, class | RTL15-005 (hazard_coverage.csv) | - |
| HDS-DH-048 | Typical defects are detected | RTL15-005 Defects | - |
| HDS-DH-049 | The first difference separates four kinds of errors | RTL15-005 Defects (checker_matrix.csv) | - |
| HDS-DH-050 | Tools, commands, revisions, seeds, programs and paths are recorded | evidence/CH15 | - |

## Project additions

| ID | Requirement | Test | Assertion |
|---|---|---|---|
| HDS-DH-P01 | The register file gives the old value in the write cycle, so ID takes the value from WB in that cycle (distance 3) | RTL15-005, NB15-002 | - |
| HDS-DH-P02 | A load in MEM directly after a store to the same word takes the stored bytes from WB | RTL15-004, RTL15-004 Stores | a_store_to_load |
| HDS-DH-P03 | While the pipeline waits, fetch_valid_i is not taken and must stay the same | RTL15-005 | a_next_fetch |

## Closed from Chapter 14

HDS-PL-037 (RAW dependency on an unfinished result) is solved by HDS-DH-001 to 039. The distances RAW = 4 and MEM = 2 of Chapter 14 are no longer needed. Only the distance after a change of the PC (5 slots) remains.

## Scope

Done: register dependencies and store-to-load dependencies of the 37 instructions, with zero-wait memory.

Not done: redirect and flush (Chapter 16), wait states, traps, CSR, timing closure, FPGA, ASIC.

## Changes after the first run

Only test files were changed: one assertion used a form that Verilator does not support, and three defects were moved to programs that can show them (two writers of one register; defects that the program profile hides are tested in the block test). The RTL was not changed.
