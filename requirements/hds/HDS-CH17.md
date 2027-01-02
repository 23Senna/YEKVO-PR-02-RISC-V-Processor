# HDS CH17 Processor integration (HDS-PI)

The numbers in tables 17.5 to 17.8 of the book are printed shifted. Here HDS-PI-001 to 050 follow the order of the sentences. HDS-PI-026 is then the sentence that the book selects in 17.4.

| ID | Requirement (summary of the book's table) | Test | Assertion |
|---|---|---|---|
| HDS-PI-001 | Supported instructions keep their RV32I meaning | RTL17-001 Program suites | - |
| HDS-PI-002 | Every responsibility has one owner | ARCH17-001 | - |
| HDS-PI-003 | Every connection has one meaning, independent of its name | ARCH17-002, RTL17-001 | - |
| HDS-PI-004 | Every connection has producer, consumer, width, qualification and time | ARCH17-002 | - |
| HDS-PI-005 | No input is open or taken from an old value | RTL17-001 | - |
| HDS-PI-006 | No signal has two drivers | RTL17-001 | - |
| HDS-PI-007 | An adapter does not change the meaning | RTL17-001 Program suites | a_if_id_pair, a_id_ex_same |
| HDS-PI-008 | The fields of one instruction stay together across a connection | RTL17-003, RTL17-004 | a_ex_mem_same, a_mem_wb_same |
| HDS-PI-009 | x0, byte order, decode and effects stay as before | Directed (x0, store, load) | a_x0 |
| HDS-PI-010 | Commits equal the sequential model | RTL17-001 Program suites | - |
| HDS-PI-011 | Each pipeline state has one owner and one next-state function | RTL17-002 | a_state_pc, a_state_if_id, a_state_id_ex, a_state_ex_mem, a_state_mem_wb |
| HDS-PI-012 | Advance, hold, empty slot, removal and reset follow one priority | RTL17-002 | a_state_if_id, a_state_pc |
| HDS-PI-013 | Reset gives a known PC and harmless state | RTL17-001 Reset | a_reset_all |
| HDS-PI-014 | Reset reaches every state that could have an effect | RTL17-001 Reset | a_reset_all |
| HDS-PI-015 | All fields are captured at the same clock edge | RTL17-003, RTL17-004 | a_if_id_pair, a_id_ex_same |
| HDS-PI-016 | A waiting instruction keeps its fields | Directed (load_use) | a_if_id_hold |
| HDS-PI-017 | An empty slot is valid = 0, not an invented instruction | RTL17-002 | a_state_id_ex |
| HDS-PI-018 | A removed instruction stays without permission | RTL17-002, Chapter 16 branches | a_kill, a_state_ex_mem |
| HDS-PI-019 | No instruction is lost or doubled | RTL17-001 Program suites | a_state_mem_wb |
| HDS-PI-020 | Instruction identity is visible for the checks | RTL17-003 (boundary trace) | - |
| HDS-PI-021 | All users of decode get the same instruction | Directed | a_id_ex_same |
| HDS-PI-022 | The select belongs to the reader in EX | DBG17-001 | a_operand_a, a_operand_b |
| HDS-PI-023 | Producer fields and value belong together | DBG17-001 | a_producer_a, a_producer_b |
| HDS-PI-024 | Redirect, target and removal have the same owner | RTL17-002 | a_redirect, a_kill |
| HDS-PI-025 | Address, data, byte enable, write and permission belong to one store | RTL17-003 | a_store_owner, a_request_addr, a_store_commit |
| HDS-PI-026 | Selected: every field that crosses a connection belongs to the intended instruction and arrives in the intended cycle | RTL17-003, RTL17-004, DBG17-001 | all a_*_same, a_operand_*, a_commit_owner |
| HDS-PI-027 | Register write enable, rd, value and trace come from one valid commit | RTL17-004 | a_commit_owner, a_commit_rf |
| HDS-PI-028 | Stall and redirect or stop follow the priority; nothing comes back | RTL17-002 | a_state_if_id |
| HDS-PI-029 | Forwarding gives no permission to write | RTL17-004 | a_commit_owner, a_wb_to_id |
| HDS-PI-030 | Status does not overtake its own instruction | DBG17-001 | a_mem_wb_same |
| HDS-PI-031 | The fetched word belongs to the fetch address | RTL17-001 Program suites | a_fetch, a_if_id_pair |
| HDS-PI-032 | Only a valid, permitted instruction in MEM makes a request | RTL17-003 | a_store_owner, a_load_owner |
| HDS-PI-033 | The loaded word belongs to the load in MEM/WB | RTL17-001 Directed | a_load_value |
| HDS-PI-034 | A wrong-path store makes no request | Chapter 16 branches | a_store_owner |
| HDS-PI-035 | A wrong-path instruction writes no register | Chapter 16 branches | a_commit_owner |
| HDS-PI-036 | The memory port is 0 when nothing is requested | RTL17-003 | a_request_idle |
| HDS-PI-037 | One commit port is enough to rebuild all effects | RTL17-004 | a_commit_store, a_commit_status |
| HDS-PI-038 | Observation does not change the function | RTL17-001 (row C42) | - |
| HDS-PI-039 | Wait states, caches, privilege, traps, prediction are outside | ADR-CH17-001, 002 | - |
| HDS-PI-040 | This result is not FPGA, timing, test or silicon evidence | Report 17.10.4 | - |
| HDS-PI-041 | The oracle has no cycles and does not import RTL | CH11/model/step_model.py | - |
| HDS-PI-042 | The schedule model gives stage, stall, removal, source, redirect, commit owner | CH17/model/integration.py | - |
| HDS-PI-043 | Tests for each producer/consumer connection | RTL17-001 Directed | - |
| HDS-PI-044 | Tests for reset, forwarding, stall, redirect, load, store, x0, empty slots and combinations | RTL17-001, coverage | - |
| HDS-PI-045 | Assertions for drivers, bundles, priority, effects | CH17/sva/core17_sva.sv | 32 assertions |
| HDS-PI-046 | Coverage of connections and pipeline events | integration_coverage.csv | - |
| HDS-PI-047 | Swapped, wrong-stage, missing, old, wrong-priority and unqualified connections are detected | DBG17-001 | - |
| HDS-PI-048 | The first difference is assigned to producer, connection, consumer, state or effect | DBG17-001 | - |
| HDS-PI-049 | Repair, then the full regression of Chapters 14 to 17 | DBG17-001 | - |
| HDS-PI-050 | Versions, commands, seeds, programs and paths are recorded | EVID17-001 | - |
