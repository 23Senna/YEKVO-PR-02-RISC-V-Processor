# CH07 predictions (written and committed before any CH07 result was seen)

| Question | Prediction |
|---|---|
| What must be remembered to fetch B after A? | The address of the current instruction, 32 bits |
| PC 0x100, no redirect | 0x104 |
| PC 0xFFFFFFFC, no redirect | 0x00000000 |
| BEQ, PC 0x100, 7 and 7, offset -8 | Taken, 0xF8 |
| BEQ, PC 0x100, 7 and 8, offset -8 | Not taken, 0x104 |
| BLT and BLTU with FFFFFFFF and 1 | BLT taken, BLTU not taken |
| JAL, PC 0x200, offset 0x20 | Target 0x220, link 0x204 |
| JALR, PC 0x300, rs1 0x1001, offset 4 | Raw 0x1005, target 0x1004, link 0x304 |

## Encodings predicted by hand

| Instruction | Word |
|---|---|
| bne x5, x6, -8 | 0xFE629CE3 |
| blt x10, x11, +16 | 0x00B54863 |
| bltu x10, x11, +16 | 0x00B56863 |
| jal x1, +32 | 0x020000EF |
| jalr x0, 4(x1) | 0x00408067 |
| jal x0, +6 | 0x0060006F |

## Program-order trace

Registers: x5 = 3, x6 = 3, x7 = 4, x10 = FFFFFFFF, x11 = 1, x12 = 0x44.

| Address | Instruction | Predicted next |
|---|---|---|
| 0x00 to 0x08 | three ordinary instructions | 0x04, 0x08, 0x0C |
| 0x0C | beq x5, x6, +8 | 0x14, taken |
| 0x14 | beq x5, x7, +8 | 0x18, not taken |
| 0x18 | jal x1, +24 | 0x30, link 0x1C |
| 0x30 | blt x10, x11, +8 | 0x38, taken |
| 0x38 | bne x5, x7, -28 | 0x1C, taken backward |
| 0x1C | bltu x10, x11, +8 | 0x20, not taken |
| 0x20 | bge x11, x10, +8 | 0x28, taken |
| 0x28 | jalr x0, 1(x12) | 0x44, raw 0x45 |
| 0x44 | bgeu x10, x11, +8 | 0x4C, taken |
| 0x4C | jal x0, +6 | Candidate 0x52, misaligned; the slice stays at 0x4C |

## First divergence of each defect in this trace

| Defect | Predicted address | Predicted wrong value |
|---|---|---|
| PC + 8 | 0x00 | Next 0x08 |
| Branch base is PC + 4 | 0x0C | Next 0x18 |
| B immediate shifted again | 0x0C | Next 0x1C |
| Branch decision inverted | 0x0C | Next 0x10 |
| Link equals the target | 0x0C | Link 0x14 |
| JALR bit 0 not cleared | 0x28 | Next 0x45 |
| BLT unsigned | 0x30 | Next 0x34 |
| Misalignment not reported | 0x4C | The PC moves to 0x52 |
