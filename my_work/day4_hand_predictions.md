# Day 4 - My own predictions by hand

Work these out on paper, without AI and without looking at the report. The numbers here are new, so they are not in the report. Write "Not yet" if you cannot answer one.

Date:

## 1. Where does the value come from? (Chapter 15)

```
A: addi x1, x0, 9
B: add  x2, x1, x1
C: add  x3, x1, x2
D: add  x4, x0, x3
```

Write register file, EX/MEM or MEM/WB.

| Operand | Source |
|---|---|
| B, first operand x1 | EX/MEM |
| C, first operand x1 | MEM/WB |
| C, second operand x2 | EX/MEM |
| D, second operand x3 | EX/MEM |

## 2. Does it wait? (Chapter 15)

Write the number of stall cycles.

| Two instructions, one directly after the other | Stall cycles |
|---|---|
| lw x5, 0(x1) then add x6, x5, x2 | 1 |
| lw x5, 0(x1) then add x6, x3, x2 | 0 |
| add x5, x1, x2 then add x6, x5, x2 | 0 |
| lw x0, 0(x1) then add x6, x0, x2 | 0 |

## 3. A taken branch (Chapter 16)

The branch decides in EX. The program is at these addresses, and the branch is taken:

```
20: beq x1, x1, +16
24: addi x5, x0, 1
28: sw   x5, 0(x0)
2C: addi x6, x0, 2
30: addi x7, x0, 3
```

| Question | My answer |
|---|---|
| Address of the next instruction that commits after the branch | Not yet |
| Addresses of the instructions that are removed | Not yet |
| Is memory word 0 changed? (Yes or No) | Not yet |
| Empty cycles because of the branch | Not yet |

## 4. Clock cycles of the whole core (Chapter 17)

From the first fetch to the last commit. The pipeline has five stages.

| Program | Clock cycles |
|---|---|
| 12 instructions, no stall, no taken branch | 16 |
| 12 instructions, 1 load-use stall, no taken branch | 17 |
| 12 executed instructions, 1 load-use stall, 2 taken branches | 21 |

## 5. Who owns the address? (Chapter 18)

Boot ROM 00000000 to 000003FF, RAM 10000000 to 100003FF, UART 20000000 to 2000000F. Write RAM, UART or none for a data request.

| Address | Owner |
|---|---|
| 10000200 | RAM |
| 10000404 | none |
| 20000004 | UART |
| 30000000 | none |

## 6. One store in the RAM (Chapter 18)

The word at 10000010 is AABBCCDD before each row. x5 = 00000077.

| Store | Word after the store |
|---|---|
| sb x5 at address 10000010 | Not yet |
| sb x5 at address 10000012 | Not yet |
| sw x5 at address 10000010 | Not yet |

## 7. What does it prove? (Chapter 18)

Write Yes or No.

| Question | Yes or No |
|---|---|
| The simulation passes. Does this prove that the design runs on a real board? | No |
| The timing report says 25 MHz is reached. Does this prove that the text appears on a terminal? | No |
| There is no board. May P1 be PASS? | No |

## Comparison

Checked against the tested reference models. The answers above are unchanged.

| Question | Correct? | Note |
|---|---|---|
| 1. Where does the value come from? | Yes, all 4 correct | - |
| 2. Does it wait? | Yes, all 4 correct | - |
| 3. A taken branch | Not answered yet | To be studied |
| 4. Clock cycles of the whole core | Yes, all 3 correct | - |
| 5. Who owns the address? | Yes, all 4 correct | - |
| 6. One store in the RAM | Not answered yet | To be studied |
| 7. What does it prove? | Yes, all 3 correct | - |
