# HDS CH13 Multi-cycle core

The book prints the rows 011 to 020, 031 to 040 and 041 to 050 with shifted numbers. The numbers below follow the order of the sentences.

| ID | Requirement (summary of the book's table) | Test | Assertion |
|---|---|---|---|
| HDS-MC-001 | Same architectural result as Chapter 11 for every accepted instruction | RTL13-005, NB13-002 | - |
| HDS-MC-002 | At most one active instruction | RTL13-005 | a_instr_pc |
| HDS-MC-003 | FETCH captures the instruction | RTL13-002, RTL13-005 | a_valid |
| HDS-MC-004 | FETCH captures its PC | RTL13-002, RTL13-005 | a_instr_pc |
| HDS-MC-005 | The captured instruction stays stable until COMMIT or reset | RTL13-002, NB13-004 | a_instr_hold, a_hold_instr |
| HDS-MC-006 | DECODE uses the captured instruction, not the memory input | RTL13-005 (wrong input outside FETCH) | a_instr_hold |
| HDS-MC-007 | DECODE captures the source operands | RTL13-002, NB13-004 | a_hold_operands |
| HDS-MC-008 | DECODE captures the immediate | RTL13-002, RTL13-005 | a_hold_operands |
| HDS-MC-009 | Temporary registers are not visible to software | RTL13-005 (only trace ports added) | - |
| HDS-MC-010 | No new instruction before COMMIT is complete | NB13-004 | a_instr_hold |
| HDS-MC-011 | Reset gives FETCH and removes the unfinished instruction | RTL13-005 Reset | a_reset |
| HDS-MC-012 | FETCH goes to DECODE | RTL13-001 | a_fetch |
| HDS-MC-013 | A supported instruction goes from DECODE to EXECUTE | RTL13-001 | a_decode |
| HDS-MC-014 | Deferred or illegal may go from DECODE to COMMIT, with its status | RTL13-001, RTL13-005 Stops | a_decode_early |
| HDS-MC-015 | EXECUTE captures result, address, comparison or next address | RTL13-003, NB13-004 | a_hold_exec |
| HDS-MC-016 | Load and store visit MEMORY | RTL13-001, NB13-004 | a_visit_memory |
| HDS-MC-017 | Other supported classes go from EXECUTE to COMMIT | RTL13-001 | a_skip_memory |
| HDS-MC-018 | MEMORY goes to COMMIT only when memory is complete | RTL13-001 Waits | a_memory_wait, a_memory_done |
| HDS-MC-019 | Zero-wait memory: complete in the MEMORY phase | RTL13-005 | a_memory_done |
| HDS-MC-020 | COMMIT goes to FETCH | RTL13-001 | a_commit_fetch |
| HDS-MC-021 | Register write only in COMMIT | RTL13-004, NB13-004 | a_no_early_effect, a_commit_only |
| HDS-MC-022 | Store only in COMMIT | RTL13-004, NB13-004 | a_no_early_effect, a_commit_only |
| HDS-MC-023 | PC update only in COMMIT | RTL13-004, NB13-004 | a_pc_hold |
| HDS-MC-024 | No effect in the phases before COMMIT | RTL13-005 | a_no_early_effect |
| HDS-MC-025 | COMMIT releases effects only for an accepted instruction | RTL13-004 | a_accept_only, a_unhandled |
| HDS-MC-026 | Deferred, illegal and misaligned: no register, memory or PC change | RTL13-005 Stops | a_unhandled, a_unhandled_pc |
| HDS-MC-027 | Write-back code 3 stays reserved | RTL13-005 | a_code3 |
| HDS-MC-028 | A load to x0 still reads memory | RTL13-005 Boundary | a_load_reads |
| HDS-MC-029 | A store never writes a register | RTL13-005 | a_store_no_rf |
| HDS-MC-030 | Fall-through PC = captured PC + 4 | RTL13-005 | a_next_pc |
| HDS-MC-031 | Load and store address as in Chapter 10 | RTL13-005 | a_address |
| HDS-MC-032 | Load data are captured in MEMORY, before the register write | RTL13-003, NB13-004 | a_hold_mdr, a_read_phase |
| HDS-MC-033 | Load extraction and extension as in Chapter 10 | RTL13-005, ISA13-002 | - |
| HDS-MC-034 | Store address, data and strobes as in Chapter 10 | RTL13-005, ISA13-003 | - |
| HDS-MC-035 | Targets as in Chapter 7 | RTL13-005, ISA13-004 | a_next_pc |
| HDS-MC-036 | A target may be known early but becomes the PC only in COMMIT | NB13-004, ISA13-004 | a_pc_hold |
| HDS-MC-037 | A misaligned target keeps its own status and does not redirect | RTL13-005 Stops, ISA13-004 | a_unhandled_pc |
| HDS-MC-038 | No memory-ready port is added | interface table | - |
| HDS-MC-039 | Future: keep the instruction and the registers while memory waits | RTL13-001 Waits (controller only) | a_memory_wait |
| HDS-MC-040 | Memory delay must not change the result | not tested in the core: no wait input exists | - |
| HDS-MC-041 | Compare architectural state only at COMMIT | RTL13-005 | - |
| HDS-MC-042 | Check the phase sequence of every class | RTL13-005 | a_fetch to a_commit_fetch |
| HDS-MC-043 | 4 cycles, 5 for load and store, 3 for a status known in DECODE | RTL13-005, ISA13 | - |
| HDS-MC-044 | Controller outputs are fixed for every state | RTL13-001 (all 64 cases) | a_one_owner |
| HDS-MC-045 | An invalid state is safe and reported as illegal | RTL13-001, RTL13-005 Invalid | - |
| HDS-MC-046 | The architectural model does not know the phases | CH11/model/step_model.py | - |
| HDS-MC-047 | A separate schedule model predicts the phases | CH13/model/schedule.py | - |
| HDS-MC-048 | Defects: early effect, wrong phase, old value, wrong commit data | NB13-004, RTL13-005 | - |
| HDS-MC-049 | PASS is not proof of a pipeline, timing or product quality | 13.11 | - |
| HDS-MC-050 | Interface or meaning changes need a decision record | ADR-CH13-001, ADR-CH13-002 | - |

## Project rules added in this chapter

| ID | Rule | Test | Assertion |
|---|---|---|---|
| HDS-MC-P01 | exec_q holds the next address for a branch or jump; cond_q = 1 means redirect | RTL13-005 | a_next_pc |
| HDS-MC-P02 | Status outputs are 0 outside COMMIT, and exactly one is 1 in COMMIT | RTL13-005 | a_status |
| HDS-MC-P03 | The memory data register is written only by an accepted load | RTL13-005 | a_hold_mdr |
| HDS-MC-P04 | A misaligned load or store takes 5 cycles and makes no request; a misaligned target takes 4 | RTL13-005 Stops | a_unhandled |
| HDS-MC-P05 | An invalid state removes the valid flag, so the next COMMIT reports illegal and changes nothing | RTL13-005 Invalid | - |

## Scope

Done: the 37 instructions of the profile in 3, 4 or 5 cycles, one instruction at a time, zero-wait memory.

Not done: overlap, forwarding, stalls, traps, CSR, wait states in the core, timing closure, FPGA, ASIC.
