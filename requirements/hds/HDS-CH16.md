# HDS CH16 Control hazards: redirect and removal

HDS-CH-001 to 040 are printed next to their sentences in the book. The numbers 041 to 050 are printed shifted; here they follow the order of the sentences.

| ID | Requirement (summary of the book's table) | Test | Assertion |
|---|---|---|---|
| HDS-CH-001 | Branches and jumps keep their RISC-V meaning | RTL16-005, ISA16-001 to 005 | - |
| HDS-CH-002 | Only a valid, permitted branch or jump changes the PC | RTL16-001 | a_redirect_owner |
| HDS-CH-003 | The decision stays with its own instruction | RTL16-005 (control checker) | a_redirect_owner |
| HDS-CH-004 | The target is the one that RISC-V defines | RTL16-005, NB16-001 | a_redirect_pc |
| HDS-CH-005 | A branch that is not taken continues with PC + 4 | ISA16-002 | a_not_taken, a_next_fetch |
| HDS-CH-006 | A taken branch replaces PC + 4 by its target | ISA16-001 | a_redirect_pc |
| HDS-CH-007 | JAL goes to its target and writes the link | ISA16-004 | a_owner_survives |
| HDS-CH-008 | JALR goes to (rs1 + immediate) with bit 0 cleared | RTL16-004 (owners), RTL16-005 Boundary | a_redirect_pc |
| HDS-CH-009 | A younger instruction gets no permission only because it was fetched earlier | NB16-001, RTL16-004 | a_rejected_commit |
| HDS-CH-010 | Commits equal the sequential model | RTL16-005 | - |
| HDS-CH-011 | Qualification: valid, class and permission | RTL16-001 | a_redirect_owner |
| HDS-CH-012 | An empty, removed or unhandled instruction never redirects | RTL16-001, RTL16-005 Defects | a_rejected_redirect |
| HDS-CH-013 | The condition uses operands after forwarding | ISA16-005 | - |
| HDS-CH-014 | A waiting branch does not redirect early | NB16-003, ISA16-005 | a_redirect_no_stall |
| HDS-CH-015 | The next PC distinguishes sequential and redirect | RTL16-003 | a_redirect_pc, a_next_fetch |
| HDS-CH-016 | Redirect and target come from the same instruction | RTL16-001, RTL16-005 Defects | a_redirect_owner |
| HDS-CH-017 | A redirect wins over the acceptance of younger instructions | RTL16-003 | a_kill_if_id |
| HDS-CH-018 | Older instructions are not removed | RTL16-002, RTL16-005 | a_older_survive |
| HDS-CH-019 | The owner continues with its own status | ISA16-004, RTL16-005 Defects | a_owner_survives |
| HDS-CH-020 | Redirect, owner and target are visible | RTL16-005 (trace ports) | - |
| HDS-CH-021 | Every younger instruction on the rejected path loses its permission | RTL16-002, RTL16-004 | a_kill_if_id |
| HDS-CH-022 | Younger is derived from the stage order | RTL16-002 | a_kill_cause |
| HDS-CH-023 | Permission is removed before an effect is possible | NB16-002, RTL16-004 | a_kill_if_id, a_rejected_rf |
| HDS-CH-024 | A removed instruction does not become another instruction | RTL16-005 (bundle checker) | a_move_instr, a_rd_owner |
| HDS-CH-025 | Old bits of a removed instruction authorise nothing | RTL16-004 | a_invalid_no_rf_write, a_invalid_no_mem_write |
| HDS-CH-026 | A younger instruction removed by an older redirect has no effect | HDS16-001, RTL16-004 | a_rejected_rf, a_rejected_store, a_rejected_read |
| HDS-CH-027 | No register write by a removed instruction | RTL16-004, ISA16-001 | a_rejected_rf |
| HDS-CH-028 | No store by a removed instruction; the target path continues | RTL16-004, ISA16-003 | a_rejected_store |
| HDS-CH-029 | No instruction is doubled | RTL16-005 | a_move_valid |
| HDS-CH-030 | No older instruction is lost | RTL16-005 | a_older_survive, a_accepted_reports |
| HDS-CH-031 | The redirect acts at the clock edge after EX | NB16-002 | a_redirect_pc |
| HDS-CH-032 | After the edge no rejected instruction is valid in ID/EX | RTL16-003, RTL16-005 | a_kill_if_id |
| HDS-CH-033 | The target is fetched in the next cycle | NB16-002, RTL16-005 | a_redirect_pc |
| HDS-CH-034 | With a stall at the same time the removal wins, and nothing blocks | NB16-003, RTL16-003 Cases | a_stall_holds_ifid, a_kill_if_id |
| HDS-CH-035 | Empty slots after a redirect follow the rules of Chapter 14 | RTL16-005 | a_move_valid |
| HDS-CH-036 | Reset gives no redirect and no removal | RTL16-005 Reset | a_reset_clean |
| HDS-CH-037 | An unhandled branch or jump neither redirects nor removes others as a branch | RTL16-005 Boundary | a_rejected_redirect |
| HDS-CH-038 | The oracle knows no flush | CH11 step model, NB16-001 | - |
| HDS-CH-039 | No claim about prediction, traps, interrupts, out-of-order | ADR-CH16-001, ADR-CH16-002 | - |
| HDS-CH-040 | No claim about FPGA, timing, test structures, tape-out | This file, Scope | - |
| HDS-CH-041 | The architectural model predicts only the accepted path | CH11 step model | - |
| HDS-CH-042 | The authority model gives owner, accepted path, age and time of removal | CH16/model/authority.py | - |
| HDS-CH-043 | Directed tests compare with both models | ISA16-001 to 005, RTL16-003 Cases | - |
| HDS-CH-044 | Boundary tests | RTL16-005 Boundary, RTL16-005 Reset | - |
| HDS-CH-045 | Random programs with branches; unsupported cases are classified | RTL16-005, RTL16-005 Flow, empty slots | - |
| HDS-CH-046 | Assertions | CH16/sva | all |
| HDS-CH-047 | Coverage of type, direction, occupancy, depth, stall, rejected effect | RTL16-005 (control_coverage.csv) | - |
| HDS-CH-048 | Typical defects are detected | RTL16-005 Defects | - |
| HDS-CH-049 | The first difference separates six kinds of errors | RTL16-005 Defects (checker_matrix.csv) | - |
| HDS-CH-050 | Tools, commands, revisions, seeds, programs and paths are recorded | evidence/CH16 | - |

## Project additions

| ID | Requirement | Test | Assertion |
|---|---|---|---|
| HDS-CH-P01 | An unhandled instruction stops the program: it removes all younger instructions, reports its status, changes nothing and its own PC is fetched again | RTL16-005 Boundary, RTL16-003 Cases | a_stop_pc, a_kill_ex |
| HDS-CH-P02 | A stop has priority over a redirect and over a stall | RTL16-003, RTL16-005 Boundary | a_redirect_or_stop, a_stop_pc |
| HDS-CH-P03 | A taken branch or jump to PC + 4 also removes the two younger instructions; the target is fetched again | RTL16-005 Boundary | a_kill_if_id |

## Closed from Chapters 14 and 15

HDS-PL-038 and HDS-DH-040 (wrong path after a redirect) are solved. The distance of 5 slots after a PC change is no longer needed. No rule for the distance between instructions remains.

## Kinds of first differences (HDS-CH-049)

| Kind | Field in the checker |
|---|---|
| Decision | redirect with a valid owner |
| Target | target, fetch_pc |
| Qualification | redirect from an empty, removed or unhandled instruction |
| Age and removal | kill |
| State update | valid bit one cycle after a correct kill |
| Side effect | rd_we or mem_write in an empty slot |

## Scope

Done: branches, JAL, JALR and the stop rule for the five-stage core with zero-wait memory.

Not done: prediction, traps, interrupts, CSR, wait states, timing closure, FPGA, ASIC.
