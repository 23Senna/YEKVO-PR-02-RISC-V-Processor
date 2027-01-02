# CH16 predictions (written and committed before any CH16 RTL run)

Cycles without empty slots at the input: instructions + 4 + stalls + 2 for each redirect + 3 for each stop. A branch decides in EX, so two younger instructions are already in the pipeline.

## Golden trace: beq x0, x0, +12 with two wrong-path writes

Start values: x6 = 666, x8 = 888 (hexadecimal).

| Cycle | IF | ID | EX | MEM | WB | Event |
|---|---|---|---|---|---|---|
| 1 | beq | - | - | - | - | |
| 2 | addi x6 (wrong path) | beq | - | - | - | |
| 3 | addi x8 (wrong path) | addi x6 (wrong path) | beq | - | - | redirect, owner PC 0, target C, removal of ID and IF |
| 4 | addi x7 | - | - | beq | - | |
| 5 | - | addi x7 | - | - | beq | beq commits, next PC = C |
| 6 | - | - | addi x7 | - | - | |
| 7 | - | - | - | addi x7 | - | |
| 8 | - | - | - | - | addi x7 | x7 = 7 |

x6 and x8 keep their values. Two commits.

## ISA16 programs

| Program | Cycles | Stalls | Redirects | Removed | Result |
|---|---|---|---|---|---|
| 001 | 8 | 0 | 1 | 2 | x6 = 666, x8 = 888, x7 = 7 |
| 002 | 8 | 0 | 0 | 0 | x6 = 63, x8 = 58, x7 = 7 |
| 003 | 8 | 0 | 1 | 2 | word 80 stays 80FF7F01, word 84 stays 9ABC80DE, x6 = 80FF7F01 |
| 004 | 8 | 0 | 1 | 2 | x1 = 4 (link of the jump itself), x6 and x8 unchanged, x7 = 7 |
| 005a | 9 | 0 | 1 | 2 | beq gets x5 = 0 from EX/MEM, x7 = 7 |
| 005b | 10 | 1 | 1 | 2 | one stall in cycle 3, no redirect before cycle 5; beq gets x5 = 0 from MEM/WB, x7 = 7 |

## Redirect and stall

A redirect from EX and a load-use stall can never happen in the same cycle, because EX holds either a branch or a load. A stop from MEM and a stall can happen together: ecall; lw x5; add x6, x5, x5. Then the stop must win, otherwise the waiting add stays in ID.

## Cycles compared with Chapter 15

| Programs | Instructions | Chapter 15 with 5 slots after a PC change | Chapter 16 | CPI Chapter 16 |
|---|---|---|---|---|
| ISA16 | 16 | 61 | 51 | 3.19 |
| Random branch programs | 13591 | 24897 | 20293 | 1.49 |
| Random programs of Chapter 11 | 12562 | 21039 | 18257 | 1.45 |
| Dependent random programs of Chapter 15 | 11465 | 14858 | 15570 | 1.36 |

The last line gets slower. These programs contain many jumps to the next instruction (jal +4). In Chapter 15 they needed no empty slot. Here every jump removes two instructions, also when the target is the next one.

## Defects

First difference of each checker: CH16/expected/mutations.csv. Program order: golden, not_taken, store, jal, distance_4, branch_wait, wrong_branch, stop_wait, stop_jump, stop_rf.

- Defect 3 (PC does not take the target) is not visible in the golden program. Its target is 3 instructions away and the PC has already reached that address. Program distance_4 shows it.
- Defect 8 gives no wrong result, because the PC priority protects the program a second time. Only the control checker sees it.
- Defects 10 and 11 are first seen by the invariant checker at the write itself.
