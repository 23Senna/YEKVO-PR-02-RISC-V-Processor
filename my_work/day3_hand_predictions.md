# Day 3 - My own predictions by hand

Work these out on paper, without AI and without looking at the report. The numbers here are new, so they are not in the report. Write "Not yet" if you cannot answer one.

Date: 2 January 2027

## 1. What one instruction changes (Chapter 11)

PC = 0x300, x1 = 0x14, x2 = 6, the memory word at 0x14 is 0x55. Every row starts again from these values. Write "none" if nothing is written.

| Instruction | Register written and its value | Memory written (address and value) | Next PC |
|---|---|---|---|
| sub x3, x1, x2 | x3 = 0x0E | none | 0x304 |
| lw x3, 0(x1) | x3 = 0x55 | none | 0x304 |
| sw x2, 0(x1) | none | 0x14 = 0x6 | 0x304 |
| beq x1, x2, +8 | none | none | 0x304 |
| jal x5, +0x20 | x5 = 0x304 | none | 0x320 |
| add x0, x1, x2 | none | none | 0x304 |

## 2. When the core stops (Chapter 11), PC = 0x300, x1 = 0x16

Status is one of: supported, deferred, illegal, misaligned.

| Instruction | Status | Is anything written? (Yes or No) | Next PC |
|---|---|---|---|
| lw x3, 0(x1) | misaligned | No | 0x300 |
| ecall | deferred | No | 0x300 |
| the word 0xFFFFFFFF | illegal | No | 0x300 |
| lh x3, 0(x1) | supported | Yes (x3) | 0x304 |

## 3. The five layers (Chapter 12)

Write Normative, Project, Executable, Implementation or Evidence.

| Document | Layer |
|---|---|
| The official RISC-V instruction manual | Normative |
| A page that says: we decided to reset the PC to 0 | Project |
| A Python program that calculates the expected result | Executable |
| The SystemVerilog file of the ALU | Implementation |
| A saved log that ends with PASS | Evidence |

## 4. Clock cycles in the multi-cycle core (Chapter 13)

Memory answers immediately.

| Instruction | Number of clock cycles |
|---|---|
| add | 4 |
| lw | 5 |
| sw | 4 |
| beq | 3 |
| ecall | 2 |

| A program with 6 add, 2 lw and 2 sw | My answer |
|---|---|
| Total clock cycles | 42 |
| CPI | 4.2 |

## 5. The five-stage pipeline (Chapter 14), 8 independent instructions, no empty slots

The first instruction is in IF in cycle 1.

| Question | My answer |
|---|---|
| In which cycle does instruction 1 commit (WB)? | 5 |
| In which cycle does instruction 8 commit (WB)? | 12 |
| CPI of the 8 instructions | 1.5 |
| Which instruction is in EX in cycle 6? | Instruction 4 |
| Which instruction is in WB in cycle 6? | Instruction 2 |

## 6. May the second instruction come directly after the first one in this pipeline? (Chapter 14)

| First | Second | Yes or No |
|---|---|---|
| add x5, x1, x2 | sub x6, x5, x3 | Not yet |
| add x5, x1, x2 | sub x6, x3, x4 | Not yet |
| sw x2, 0(x1) | lw x7, 0(x1) | Not yet |
| jal x1, +0x20 | the instruction at PC + 4 | Not yet |
| add x0, x1, x2 | sub x6, x0, x3 | Not yet |

## Comparison

Checked against the tested reference models. The answers above are unchanged.

| Question | Correct? | Note |
|---|---|---|
| 1. What one instruction changes | Yes, all 6 rows correct | - |
| 2. When the core stops | Yes, all 4 rows correct | - |
| 3. The five layers | Yes, all 5 correct | - |
| 4. Clock cycles | 2 of 5 instructions correct (add, lw) | sw needs 5: it also visits MEMORY. beq needs 4: FETCH, DECODE, EXECUTE, COMMIT. ecall needs 3: FETCH, DECODE, COMMIT. The program needs 44 cycles, CPI 4.4. The calculation method was right; only the count for sw was too low |
| 5. The five-stage pipeline | Yes, all 5 correct | - |
| 6. Instructions directly after each other | Not answered yet | To be studied |
