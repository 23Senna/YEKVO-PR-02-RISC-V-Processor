# CH07 Engineering Confidence Check - Program Counter and Control Flow

To be answered by the participant, without AI and without looking at the worked examples.
Write Yes or Not yet. Status until then: OPEN.

| No | Statement | Participant answer |
|---|---|---|
| 1 | I can explain why the PC is architectural execution state, not merely a counter. | Yes |
| 2 | I can derive the default PC+4 transition for the current 32-bit RV32I baseline. | Yes |
| 3 | I can distinguish sequential, conditional, direct-jump, and indirect-jump next-PC sources. | Yes |
| 4 | I can state all six Chapter 7 branch conditions. | Yes |
| 5 | I can explain why BLT/BLTU and BGE/BGEU require different signedness contracts. | Yes |
| 6 | I can compute a taken branch target from current PC and the reconstructed B-immediate. | Not yet |
| 7 | I can compute JAL target and link separately. | Not yet |
| 8 | I can compute JALR target and apply the required bit-zero clearing rule. | Not yet |
| 9 | I can explain why Chapter 7 reports misalignment without claiming complete exception handling. | Yes |
| 10 | I can justify the project-specific PC reset value separately from the Chapter 5 no-reset register-file decision. | Yes |
| 11 | I can write an independent Python control-flow oracle. | Not yet |
| 12 | I can implement the PC state, branch comparator, and next-PC combinational block in synthesizable SystemVerilog. | Not yet |
| 13 | I can write directed tests for taken and not-taken outcomes. | Not yet |
| 14 | I can build seeded random comparison against the oracle. | Not yet |
| 15 | I can write invariants for PC+4, link generation, redirect, and JALR low-bit behavior. | Not yet |
| 16 | I can inject and detect wrong increment, wrong target base, signedness, JALR-mask, link, and priority defects. | Not yet |
| 17 | I can integrate Chapter 6 fields, Chapter 5 operands, and Chapter 7 control flow without changing frozen interfaces. | Not yet |
| 18 | I can identify the new single-cycle timing path candidate. | Not yet |
| 19 | I can review AI-generated control-flow RTL against the HDS rather than trusting plausible code. | Not yet |
| 20 | I can state exactly what Chapter 7 evidence proves and what remains for datapath, exceptions, synthesis, STA, and physical sign-off. | Not yet |
