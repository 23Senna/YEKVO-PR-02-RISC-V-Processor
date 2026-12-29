# CH06 Engineering Confidence Check - Instruction Encoding and Decode

To be answered by the participant, without AI and without looking at the worked examples.
Write Yes or Not yet. Status until then: OPEN.

| No | Statement | Participant answer |
|---|---|---|
| 1 | I can explain why register specifiers remain in stable instruction positions. | |
| 2 | I can extract opcode, rd, funct3, rs1, rs2, and funct7 from a 32-bit word. | |
| 3 | I can draw the R, I, S, B, U, and J formats from memory and then verify them against the normative specification. | |
| 4 | I can reconstruct I-, S-, B-, U-, and J-type immediate values. | |
| 5 | I can explain why instruction bit 31 matters to sign extension. | |
| 6 | I can explain why reconstructed B/J immediates have bit 0 zero. | |
| 7 | I can distinguish field extraction from semantic field use. | |
| 8 | I can distinguish arithmetic-decode legality from global instruction legality. | |
| 9 | I can decode all ten RV32I OP operations used by the frozen Chapter 4 ALU. | |
| 10 | I can decode the Chapter 6 OP-IMM arithmetic subset without inventing SUBI. | |
| 11 | I can explain how funct7 separates ADD/SUB and SRL/SRA. | |
| 12 | I can implement fixed field extraction in synthesizable RTL. | |
| 13 | I can implement the immediate generator and defend every bit placement. | |
| 14 | I can implement the bounded arithmetic decoder without changing the frozen ALU map. | |
| 15 | I can build an independent Python oracle rather than copying RTL. | |
| 16 | I can perform randomized semantic encode/decode round trips. | |
| 17 | I can write and explain alignment and sign-extension assertions. | |
| 18 | I can inject and detect field, immediate, and function-decode defects. | |
| 19 | I can decode 0x00C283B3 and trace it through the Chapter 5 register file into the Chapter 4 ALU. | |
| 20 | I can explain why identifying rd does not yet mean writeback exists. | |
| 21 | I can explain why OP-IMM intent does not yet mean the operand mux and complete datapath exist. | |
| 22 | I can review AI-generated decoder logic against normative field and encoding evidence. | |
