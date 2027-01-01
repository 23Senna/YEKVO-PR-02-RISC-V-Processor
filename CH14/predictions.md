# CH14 predictions (written and committed before any CH14 RTL run)

## Cycles

Without empty slots: cycles = instructions + 4. With empty slots: last fetch cycle + 4.

| Instructions | Cycles | CPI |
|---|---|---|
| 1 | 5 | 5.00 |
| 2 | 6 | 3.00 |
| 5 | 9 | 1.80 |
| 20 | 24 | 1.20 |

## Golden trace: PC 1000, x2 = 10, x6 = F0F0F0F0, x7 = 0FF00FF0, x10 = 80

| Cycle | IF | ID | EX | MEM | WB |
|---|---|---|---|---|---|
| 1 | I0 | - | - | - | - |
| 2 | I1 | I0 | - | - | - |
| 3 | I2 | I1 | I0 | - | - |
| 4 | - | I2 | I1 | I0 | - |
| 5 | - | - | I2 | I1 | I0 |
| 6 | - | - | - | I2 | I1 |
| 7 | - | - | - | - | I2 |

| Word | Instruction | Commit | Cycle |
|---|---|---|---|
| 00710293 | addi x5, x2, 7 | x5 = 00000011 (17) | 5 |
| 007344B3 | xor x9, x6, x7 | x9 = FF00FF00 | 6 |
| 00356613 | ori x12, x10, 3 | x12 = 00000083 | 7 |

## ISA14-001: x20 = 64, x21 = 7, x22 = 80000000, x23 = 12345678, x24 = 0F0F00FF

| Word | Instruction | Result | Commit cycle |
|---|---|---|---|
| 00B00093 | addi x1, x0, 11 | 0000000B | 5 |
| 015A0133 | add x2, x20, x21 | 0000006B | 6 |
| 417B01B3 | sub x3, x22, x23 | 6DCBA988 | 7 |
| FFFC4213 | xori x4, x24, -1 | F0F0FF00 | 8 |
| 004A1293 | slli x5, x20, 4 | 00000640 | 9 |
| 016AB333 | sltu x6, x21, x22 | 00000001 | 10 |
| 123453B7 | lui x7, 0x12345 | 12345000 | 11 |
| 018BF433 | and x8, x23, x24 | 02040078 | 12 |
| 018A64B3 | or x9, x20, x24 | 0F0F00FF | 13 |
| 00001517 | auipc x10, 0x1 | 00001024 | 14 |

## ISA14-002: x10 = 80, word 80 = 80FF7F01, word 84 = 9ABC80DE

| Word | Instruction | Address | Result | Commit cycle |
|---|---|---|---|---|
| 00052083 | lw x1, 0(x10) | 80 | 80FF7F01 | 5 |
| 001A0113 | addi x2, x20, 1 | - | 00000065 | 6 |
| 00550183 | lb x3, 5(x10) | 85 | FFFFFF80 | 7 |
| 015A4233 | xor x4, x20, x21 | - | 00000063 | 8 |
| 00655283 | lhu x5, 6(x10) | 86 | 00009ABC | 9 |
| 01408333 | add x6, x1, x20 | - | 80FF7F65 | 10 |
| 415183B3 | sub x7, x3, x21 | - | FFFFFF79 | 11 |
| 00052003 | lw x0, 0(x10) | 80 | x0 stays 0 | 12 |
| 01428433 | add x8, x5, x20 | - | 00009B20 | 13 |

Distances: x1 is written by I0 and read by I5 (5 slots), x3 by I2 and read by I6 (4 slots), x5 by I4 and read by I8 (4 slots). All are at least 4.

## ISA14-003: x10 = 80, x11 = A1B2C3D4, x12 = 11223344, x13 = 55667788, x14 = 99AABBCC

| Word | Instruction | Word address | Strobe | Data | Commit cycle |
|---|---|---|---|---|---|
| 00B50023 | sb x11, 0(x10) | 80 | 0001 | 000000D4 | 5 |
| 00C500A3 | sb x12, 1(x10) | 80 | 0010 | 00004400 | 6 |
| 00D50323 | sb x13, 6(x10) | 84 | 0100 | 00880000 | 7 |
| 00E51423 | sh x14, 8(x10) | 88 | 0011 | 0000BBCC | 8 |
| 00B51723 | sh x11, 14(x10) | 8C | 1100 | C3D40000 | 9 |
| 00C52823 | sw x12, 16(x10) | 90 | 1111 | 11223344 | 10 |
| FED52E23 | sw x13, -4(x10) | 7C | 1111 | 55667788 | 11 |

Final words: 7C = 55667788, 80 = 80FF44D4, 84 = 9A8880DE, 88 = 0000BBCC, 8C = C3D40000, 90 = 11223344.

## Outside the profile

| Exercise | Program | Correct result | Result of this pipeline | Solved in |
|---|---|---|---|---|
| ISA14-004 | add x3, x1, x2; add x4, x3, x3 (5, 10, old x3 = 33) | x4 = 1E | x4 = 66 (old x3) | Chapter 15 |
| extra | lw x3, 0(x10); addi x4, x3, 1 | x4 = 80FF7F02 | x4 = 34 (old x3) | Chapter 15 |
| extra | sw x11, 0(x10); lw x4, 0(x10) | x4 = A1B2C3D4 | x4 = 80FF7F01 (old word) | Chapter 15 |
| ISA14-005 | beq x2, x2, +24, then addi x3 to x8 | only x8 changes | x3, x4, x5, x6 also change; the target commits in cycle 10 | Chapter 16 |
| extra | ecall; addi x3, x0, 1 | stop | x3 = 1 | Chapter 16 |

In ISA14-005 the branch is in WB in cycle 5. The instructions 4, 8, C and 10 are then in MEM, EX, ID and IF. The target 18 is fetched in cycle 6.

## Three cores

| Program | Instructions | Single-cycle | Multi-cycle | Pipeline with empty slots |
|---|---|---|---|---|
| A | 5 | 5 | 20 | 18 |
| B | 9 | 9 | 42 | 20 |
| C | 9 | 9 | 36 | 37 |
| ISA14-001 | 10 | 10 | 40 | 14 |

## Defects

First difference of each checker: CH14/expected/mutations.csv. Program order: golden, stores, mixed, idle, jal_misaligned.

- Defects 3, 6 and 7 are not visible in the checked bundle fields, only in commits.
- Defect 5 (an empty slot may write) is not visible in the commits, because x31 is not compared before the next commit. The invariant checker sees it at once.
- Defect 1 (IF/ID valid not reset) is not in the table. It needs a reset with a filled pipeline and is tested in RTL14-005 Reset.

## Size of the pipeline state

Bits with valid: IF/ID 65, ID/EX 193, EX/MEM 179, MEM/WB 209. Total 646.
