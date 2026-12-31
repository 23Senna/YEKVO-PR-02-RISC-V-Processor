# CH08 predictions (written and committed before any CH08 run)

## Routes

| Instruction | ALU input A | ALU input B | Value for rd | Write rd? |
|---|---|---|---|---|
| ADD | rs1 | rs2 | ALU result | Yes |
| ADDI | rs1 | Immediate | ALU result | Yes |
| LUI | Not used | Not used | Immediate | Yes |
| AUIPC | PC | Immediate | ALU result | Yes |
| JAL, JALR | Not used | Not used | PC + 4 | Yes |
| BEQ | Not used | Not used | None | No |

## Values

| Case | Prediction |
|---|---|
| ADD, 7 and 11 | 18 |
| ADDI, 7 and 12 | 19 |
| AUIPC, PC 0x1000, immediate 0x12000 | 0x13000 |
| LUI, 0x12345 | 0x12345000 |
| Link, PC 0x200 | 0x204 |
| ADD x5, x5, x12 with 7 and 11 | Sources 7 and 11 before the edge, x5 = 18 after it |
| ADD x0, x5, x12 | Candidate 18, x0 stays 0 |
| wb_sel = 3 with write enable | Illegal, nothing is written |

## Encodings predicted by hand

| Instruction | Word |
|---|---|
| add x7, x5, x12 | 0x00C283B3 |
| addi x7, x5, 12 | 0x00C28393 |
| lui x10, 0x12345 | 0x12345537 |
| auipc x10, 0x12345 | 0x12345517 |
| jal x1, +32 | 0x020000EF |
| beq x5, x12, +16 | 0x00C28863 |
| lw x10, 12(x5) | 0x00C2A503 |
| sw x12, 16(x5) | 0x00C2A823 |

## Mini-project sequence

x5 = 7, x12 = 11 and x6 = 3 are written first, at PC 0x00, 0x04 and 0x08.

| Step | PC | Route | Prediction |
|---|---|---|---|
| 1 | 0x0C | ADD x7, x5, x12 | x7 = 18 |
| 2 | 0x10 | ADDI x8, x7, 4 | x8 = 22 |
| 3 | 0x14 | AUIPC x9, 0x12 | x9 = 0x12014 |
| 4 | 0x18 | LUI x10, 0x12345 | x10 = 0x12345000 |
| 5 | 0x1C | JAL x1, +8 | x1 = 0x20, next PC 0x24 |
| 6 | 0x24 | ADD x5, x5, x6 | x5 = 10 |
| 7 | 0x28 | ADD x0, x5, x6 | Candidate 13, x0 = 0 |
| 8 | 0x2C | ADD x7 with wb_sel = 3 | Illegal; x7 stays 18, PC stays 0x2C |

## Delay budget (hypothetical numbers from the book)

| Route | Prediction |
|---|---|
| OP, OP-IMM | 3.0 ns, the longest |
| AUIPC | 2.2 ns |
| Link | 1.0 ns |
| LUI | 0.5 ns |
