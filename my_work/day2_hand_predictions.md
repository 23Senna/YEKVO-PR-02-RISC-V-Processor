# Day 2 - My own predictions by hand

Work these out on paper, without AI and without looking at the report. The numbers here are new, so they are not in the report. Write "Not yet" if you cannot answer one.

Date: 31 December 2026

## 1. Next address (Chapter 7), PC = 0x200

| Instruction | Register values | Next PC | Link (only for jumps) |
|---|---|---|---|
| add x3, x1, x2 | - | 0x204 | - |
| beq x1, x2, +12 | x1 = 4, x2 = 4 | 0x20C | - |
| bne x1, x2, +12 | x1 = 4, x2 = 4 | 0x204 | - |
| beq x1, x2, -16 | x1 = 4, x2 = 4 | 0x1F0 | - |
| jal x1, +0x40 | - | 0x240 | 0x204 |
| jalr x1, 5(x5) | x5 = 0x500 | 0x504 | 0x204 |

## 2. Signed and unsigned branches (Chapter 7), x1 = 0xFFFFFFFE, x2 = 3

| Branch | Taken or not taken |
|---|---|
| blt x1, x2 | Taken |
| bltu x1, x2 | Not taken |
| bge x1, x2 | Not taken |
| bgeu x1, x2 | Taken |

## 3. Routes (Chapter 8). Write "not used" where it fits

| Instruction | ALU input A (rs1 or PC) | ALU input B (rs2 or immediate) | Value written to rd |
|---|---|---|---|
| sub | rs1 | rs2 | ALU result (rs1 - rs2) |
| andi | rs1 | immediate | ALU result (rs1 & imm) |
| lui | not used | immediate | immediate (upper 20 bits << 12) |
| auipc | PC | immediate | ALU result (PC + imm) |
| jal | not used | not used | PC + 4 |
| bne | rs1 | rs2 | not used |

## 4. Status in Chapter 9: supported, deferred or illegal

| Instruction | My answer |
|---|---|
| xor | supported |
| sltiu | supported |
| lh | supported |
| sb | supported |
| ecall | deferred |
| the word 0xFFFFFFFF | illegal |

## 5. Loads (Chapter 10), x5 = 0x200, the word at 0x200 is 0x8899AABB

| Instruction | Value in x7 (8 hex digits), or misaligned |
|---|---|
| lb x7, 0(x5) | Not yet |
| lbu x7, 1(x5) | Not yet |
| lh x7, 2(x5) | Not yet |
| lhu x7, 0(x5) | Not yet |
| lw x7, 0(x5) | Not yet |
| lw x7, 2(x5) | Not yet |

## 6. Stores (Chapter 10), x5 = 0x200, x6 = 0x12345678, the word at 0x200 is 0x00000000 before each store

| Instruction | Byte strobe (4 bits) | Word at 0x200 after the store |
|---|---|---|
| sb x6, 3(x5) | Not yet | Not yet |
| sh x6, 0(x5) | Not yet | Not yet |
| sw x6, 0(x5) | Not yet | Not yet |

## Comparison

Checked against the tested reference models. The answers above are unchanged.

| Question | Correct? | Note |
|---|---|---|
| 1. Next address | Yes, all 6 next addresses and both links | - |
| 2. Signed and unsigned branches | Yes, all 4 correct | - |
| 3. Routes | 4 of 6 rows correct | lui: ALU input B is also not used, because the immediate goes straight to rd. bne: this design compares in the separate branch comparator, so both ALU inputs are not used |
| 4. Status | 4 of 6 correct | lh and sb are deferred in Chapter 9. They become supported in Chapter 10 |
| 5. Loads | Not answered yet | To be studied |
| 6. Stores | Not answered yet | To be studied |
