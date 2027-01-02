# CH15 predictions (written and committed before any CH15 RTL run)

Cycles without empty slots: instructions + 4 + one for each load-use stall. Values are hexadecimal, unless written as decimal.

## Golden trace: x2 = 10, x3 = 7, x4 = 3, old x5 = 100 (decimal)

| Cycle | IF | ID | EX | MEM | WB |
|---|---|---|---|---|---|
| 1 | add | - | - | - | - |
| 2 | sub | add | - | - | - |
| 3 | - | sub | add | - | - |
| 4 | - | - | sub | add | - |
| 5 | - | - | - | sub | add |
| 6 | - | - | - | - | sub |

| Word | Instruction | Source of rs1 | Source of rs2 | Result (decimal) | Commit cycle |
|---|---|---|---|---|---|
| 003102B3 | add x5, x2, x3 | register file | register file | x5 = 17 | 5 |
| 40428333 | sub x6, x5, x4 | EX/MEM | register file | x6 = 14 | 6 |

No stall. With the old x5 the result would be 100 - 3 = 97.

Two writers: addi x5, x0, 1; addi x5, x0, 2; add x6, x5, x0. In cycle 5 both writers are in the pipeline. The third instruction takes 2 from EX/MEM, not 1 from MEM/WB. x6 = 2 in cycle 7.

## ISA15 programs

| Program | Instruction | rs1 from | rs2 from | Result | Commit cycle |
|---|---|---|---|---|---|
| 001 | add x5, x2, x3 | register file | register file | x5 = 11 | 5 |
| 001 | sub x6, x5, x4 | EX/MEM | register file | x6 = E | 6 |
| 001 | xor x7, x6, x5 | EX/MEM | MEM/WB | x7 = 1F | 7 |
| 001 | add x8, x7, x6 | EX/MEM | MEM/WB | x8 = 2D | 8 |
| 002 | addi x5, x0, 1 | x0 | - | x5 = 1 | 5 |
| 002 | addi x5, x5, 2 | EX/MEM | - | x5 = 3 | 6 |
| 002 | add x6, x5, x5 | EX/MEM | EX/MEM | x6 = 6 | 7 |
| 002 | add x7, x5, x6 | MEM/WB | EX/MEM | x7 = 9 | 8 |
| 003 | lw x5, 0(x10) | register file | - | x5 = 80FF7F01 | 5 |
| 003 | addi x6, x5, 1 | MEM/WB, after one stall in cycle 3 | - | x6 = 80FF7F02 | 7 |
| 003 | add x7, x5, x6 | WB to ID | EX/MEM | x7 = 01FEFE03 | 8 |
| 004 | add x5, x2, x3 | register file | register file | x5 = 11 | 5 |
| 004 | sw x5, 0(x10) | register file | EX/MEM | word 80 = 00000011 | 6 |
| 004 | addi x9, x10, 4 | register file | - | x9 = 84 | 7 |
| 004 | sh x5, 0(x9) | EX/MEM | WB to ID | word 84, strobe 0011, data 00000011 | 8 |
| 004 | sb x5, 2(x9) | MEM/WB | register file | word 84, strobe 0100, data 00110000 | 9 |
| 004 | lw x7, 0(x9) | WB to ID | - | x7 = 9A110011 (byte 2 comes from the store in WB) | 10 |
| 004 | lw x6, 0(x10) | register file | - | x6 = 00000011 | 11 |
| 005 | addi x5, x0, 0 | x0 | - | x5 = 0 | 5 |
| 005 | bne x5, x0, +8 | EX/MEM | x0 | not taken (old x5 would take it) | 6 |
| 005 | beq x5, x0, +8 | MEM/WB | x0 | taken, next PC = 10 | 7 |
| 005 | addi x7, x0, 7 | x0 | - | x7 = 7 | 12 |

In program 005 the environment still gives 5 slots after the taken branch. Without them the instruction at C and the next ones would also commit (Chapter 16).

## Cycles compared with Chapter 14

| Programs | Instructions | Chapter 14 with empty slots | Chapter 15 | CPI Chapter 15 |
|---|---|---|---|---|
| ISA15 | 22 | 80 | 47 | 2.14 |
| Producer and reader matrix | 3102 | 5940 | 5269 | 1.70 |
| Dependent random | 11465 | 19069 | 14858 | 1.30 |
| Random of Chapter 11 | 12562 | 25820 | 21039 | 1.67 |

The CPI includes filling and draining of each short program and the 5 slots after PC changes.

## Defects

First difference of each checker: CH15/expected/mutations.csv. Program order: golden, priority, load_use, x0, unused, empty, store, distance_3.

- Defect 7 (an unused field is taken as source) gives no wrong result, only one more cycle. Only the source and schedule checkers see it.
- Defects 9 and 10 are not visible in the source checker, because the selection is right and the value is not used.
