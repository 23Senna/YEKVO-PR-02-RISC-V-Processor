# CH08 Engineering Confidence Check - Single-Cycle Datapath

To be answered by the participant, without AI and without looking at the worked examples.
Write Yes or Not yet. Status until then: OPEN.

| No | Statement | Participant answer |
|---|---|---|
| 1 | I can explain the difference between datapath and control. | Yes |
| 2 | I can explain what "single-cycle" means in terms of architectural state transitions. | Yes |
| 3 | I can derive why ADD and ADDI require different ALU-B sources while using the same ADD function. | Yes |
| 4 | I can explain why AUIPC requires PC as ALU-A. | Yes |
| 5 | I can explain why JAL/JALR link requires a writeback source other than the ALU result. | Yes |
| 6 | I can explain why LUI can use direct immediate writeback. | Yes |
| 7 | I can state the complete Chapter 8 selector encoding table. | Not yet |
| 8 | I can distinguish ISA fields from internal datapath controls. | Yes |
| 9 | I can write and defend HDS-DP-001 through HDS-DP-017. | Not yet |
| 10 | I can build an independent route oracle without copying RTL mux structure. | Not yet |
| 11 | I can implement the selector block in synthesizable SystemVerilog with deterministic invalid behavior. | Not yet |
| 12 | I can integrate the frozen Chapter 5 register file and Chapter 4 ALU without changing either interface. | Not yet |
| 13 | I can explain rd=rs1/rs2 behavior using the frozen Chapter 5 collision semantics. | Yes |
| 14 | I can write directed tests for OP, OP-IMM, AUIPC-like, LUI-like, and link routes. | Not yet |
| 15 | I can build a randomized state scoreboard that checks intermediate and committed values. | Not yet |
| 16 | I can write route assertions and define meaningful coverage crosses. | Not yet |
| 17 | I can inject and detect operand-mux, writeback, link, illegal-control, and alias defects. | Not yet |
| 18 | I can suppress architectural commit on a known invalid Chapter 8 control and explain why that policy is bounded. | Not yet |
| 19 | I can identify representative single-cycle timing paths without claiming STA closure. | Not yet |
| 20 | I can state why load/store integration remains Chapter 10 scope. | Yes |
| 21 | I can review AI-generated datapath RTL against frozen interfaces and the HDS. | Not yet |
| 22 | I can state exactly what Chapter 8 evidence proves and what remains for Chapters 9-11 and ASIC implementation. | Not yet |
