# CH17 predictions (written and committed before any CH17 RTL run)

Cycles: instructions + 4 + stalls + 2 for each redirect. The last instruction is the reported stop.

## Golden program from reset

Registers and data memory start with 0. Encoding by hand: 00A00113, 00700193, 003102B3, 40328333, 00230663, 06300393, 05800413, 00C00393, 00702023.

| Cycle | IF | ID | EX | MEM | WB | Event |
|---|---|---|---|---|---|---|
| 1 | addi x2 | - | - | - | - | first fetch, PC 0 |
| 2 | addi x3 | addi x2 | - | - | - | |
| 3 | add x5 | addi x3 | addi x2 | - | - | |
| 4 | sub x6 | add x5 | addi x3 | addi x2 | - | |
| 5 | beq | sub x6 | add x5 | addi x3 | addi x2 | A from MEM/WB (x2), B from EX/MEM (x3); first commit x2 = 10 |
| 6 | addi x7,99 | beq | sub x6 | add x5 | addi x3 | A from EX/MEM (x5), B from MEM/WB (x3); x3 = 7 |
| 7 | addi x8,88 | addi x7,99 | beq | sub x6 | add x5 | A from EX/MEM (x6); redirect to 1C, two instructions removed; x5 = 17 |
| 8 | addi x7,12 | - | - | beq | sub x6 | x6 = 10 |
| 9 | sw | addi x7,12 | - | - | beq | beq commits |
| 10 | word 0 | sw | addi x7,12 | - | - | |
| 11 | word 0 | word 0 | sw | addi x7,12 | - | B from EX/MEM (x7) |
| 12 | word 0 | word 0 | word 0 | sw | addi x7,12 | memory port: write 12 to address 0, byte enable 1111; x7 = 12 |
| 13 | word 0 | word 0 | word 0 | word 0 | sw | the word 0 stops the program |
| 14 | word 0 | - | - | - | word 0 | stop reported: illegal |

End: x2 = 10, x3 = 7, x5 = 17, x6 = 10, x7 = 12, x8 = 0, memory[0] = 12. 7 commits and one stop.

## RTL17-003 dependent store: addi x5,x0,0xAB; addi x9,x10,2; sb x5,1(x9); sw x5,2(x9); lbu x6,1(x9) with x10 = 80

| Field | sb | sw |
|---|---|---|
| x9 from | EX/MEM | MEM/WB |
| x5 from | MEM/WB | register file, through ID |
| Address | 83 | 84 |
| Port address | 80 | 84 |
| Data on the port | AB000000 | 000000AB |
| Byte enable | 1000 | 1111 |

## RTL17-002 simultaneous cases

| Case | PC | ID | EX |
|---|---|---|---|
| Stop and stall | PC of the stopped instruction | empty | empty |
| Redirect and stall | impossible: EX holds a branch or a load | | |
| Redirect one cycle after the stall ended | target | empty | empty |

With the defect "stall first" the waiting instruction stays valid in ID (program stop_wait, cycle 6).

## Defects

First difference of each checker: CH17/expected/mutations.csv. Program order: golden, store_chain, commit_mix, wrong_store, stop_wait, load_use. Every defect changes only edurv32_core.sv.
