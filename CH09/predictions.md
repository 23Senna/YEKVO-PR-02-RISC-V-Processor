# CH09 predictions (written and committed before any CH09 run)

| Instruction | ALU input A | ALU input B | Value for rd | Status |
|---|---|---|---|---|
| ADD | rs1 | rs2 | ALU result | Supported |
| ADDI | rs1 | I immediate | ALU result | Supported |
| LUI | Not used | Not used | U immediate | Supported |
| AUIPC | PC | U immediate | ALU result | Supported |
| JAL, JALR | Not used | Not used | PC + 4 | Supported |
| BEQ | Not used | Not used | None, no write | Supported |
| LW, SW, FENCE, ECALL | Not used | Not used | None, no write | Deferred |
| JALR with funct3 001, BRANCH with funct3 010, opcode 0000000 | Not used | Not used | None, no write | Illegal |

## Encodings predicted by hand

| Instruction | Word |
|---|---|
| jalr x1, 8(x5) | 0x008280E7 |
| beq x5, x12, +16 | 0x00C28863 (bits [11:7] = 16) |
| lw x10, 12(x5) | 0x00C2A503 |

## Mini-project program

| PC | Instruction | Prediction |
|---|---|---|
| 0x00 | lui x1, 0x10 | x1 = 0x10000 |
| 0x04 | addi x1, x1, 5 | x1 = 0x10005 |
| 0x08 | addi x2, x0, 3 | x2 = 3 |
| 0x0C | add x3, x1, x2 | x3 = 0x10008 |
| 0x10 | sltu x4, x2, x3 | x4 = 1 |
| 0x14 | auipc x5, 0 | x5 = 0x14 |
| 0x18 | beq x4, x0, +8 | Not taken, next 0x1C |
| 0x1C | addi x6, x0, 9 | x6 = 9 |
| 0x20 | jal x7, +8 | x7 = 0x24, next 0x28 |
| 0x28 | addi x8, x7, 0 | x8 = 0x24 |
| 0x2C | beq x0, x0, +8 | Taken, next 0x34 |
| 0x34 | jalr x9, 40(x5) | x9 = 0x38, next 0x3C |
| 0x3C | lw x10, 12(x5) | Deferred: x10 not written, PC stays 0x3C |
