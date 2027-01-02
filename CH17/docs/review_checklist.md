# CH17 review checklist of the top level and the schematic (table 17.13)

Checked with the listed evidence. The review by a second person is OPEN.

| Item | Question | Evidence | Result |
|---|---|---|---|
| External boundary | Ports equal to the frozen table? | CH17_interfaces.md, rows C01, C03, C30 to C32, C39, C40 | PASS, before the first run |
| State ownership | One owner and one next-state source? | priority_matrix.md, connect_check.py | PASS, before the first run |
| Bundle coherence | Fields move, wait and leave together? | a_if_id_pair, a_if_id_hold, a_id_ex_same, a_ex_mem_same, a_mem_wb_same | after the run |
| Decode fanout | All users get the same instruction? | C05, C07, C08, C11 | PASS, before the first run |
| Forwarding | Fields and value from the same producer? | C15 to C19, a_producer_a, a_producer_b | after the run |
| Stall | Reader waits, load continues? | C21, a_if_id_hold, a_state_ex_mem | after the run |
| Redirect and removal | Older decision wins over younger work? | C22 to C25, a_state_if_id | after the run |
| Memory | Address, data, byte enable, permission of one instruction? | C27 to C31, a_store_owner | after the run |
| Commit | Valid, rd, value, permission of one instruction? | C34 to C37, a_commit_owner | after the run |
| Reset | All valid bits harmless? | C40, a_reset_all | after the run |
| Observation | Trace has no effect on the function? | C39, C42: no path back into the core | PASS, before the first run |
| Scope | Unsupported cases written down? | ADR-CH17-001, ADR-CH17-002 | PASS, before the first run |
| Schematic | Every line has a row, every row a simpler view? | view_trace.csv | PASS, before the first run |
| Schematic | Can another person explain every path without the RTL? | - | OPEN |
