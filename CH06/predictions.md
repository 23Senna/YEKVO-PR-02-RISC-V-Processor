# CH06 predictions (written and committed before any CH06 run or assembler use)

| Question | Prediction |
|---|---|
| 0x00C283B3 | opcode 0110011, rd 7, funct3 0, rs1 5, rs2 12, funct7 0: add x7, x5, x12 |
| ADD to SUB | Only bit 30 changes: 0x40C283B3 |
| addi x5, x0, 2047 | 0x7FF00293 |
| addi x5, x0, -2048 | 0x80000293, immediate 0xFFFFF800 |
| addi x5, x6, -1 | 0xFFF30293 |
| sw x12, 8(x5) | 0x00C2A423 |
| beq x5, x12, +16 | 0x00C28863 |
| lui x7, 0x12345 | 0x123453B7 |
| jal x1, +2048 | 0x001000EF |
| srai x10, x11, 4 | 0x4045D513 |
| Gate: x5 = 7, x12 = 11, 0x00C283B3 | ADD, result 18, rd = 7 as information only |

## Smallest activating word for each defect

| Defect | Prediction |
|---|---|
| rs1 read from [24:20] | Any word with different rs1 and rs2, such as 0x00C283B3 |
| B-immediate bits swapped | A branch offset with only one of the swapped bits set |
| SUB decoded as ADD | 0x40C283B3 |
| Missing sign extension | Any negative immediate, such as -1 |
