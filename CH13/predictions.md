# CH13 predictions (written and committed before any CH13 RTL run)

## Phases and cycles

F = FETCH, D = DECODE, X = EXECUTE, M = MEMORY, C = COMMIT.

| Class | Phases | Cycles |
|---|---|---|
| OP, OP-IMM, LUI, AUIPC, JAL, JALR, branch | F D X C | 4 |
| Load, store | F D X M C | 5 |
| Deferred, illegal | F D C | 3 |
| Misaligned load or store (known after X) | F D X M C, no request | 5 |
| Misaligned target (known after X) | F D X C, no redirect | 4 |

## Programs of Chapter 11

| Program | Instructions | Cycles | CPI |
|---|---|---|---|
| A | 5 | 5 x 4 = 20 | 4.00 |
| B | 9 | 3 x 4 + 6 x 5 = 42 | 4.67 |
| C | 9 | 9 x 4 = 36 | 4.00 |

Commit values, next PC and memory: the same as in CH11/predictions.md.

## Book load, lw x5, 0(x10), x10 = 2000, word 2000 = 230

| Phase | New value at the end of the phase | x5, PC |
|---|---|---|
| F | instr_q, instr_pc_q | old |
| D | a_q = 2000, imm_q = 0 | old |
| X | exec_q = 2000 | old |
| M | mdr_q = 230 | old |
| C | none | x5 = 230, PC + 4 |

## ISA13 programs

| Exercise | Word | Instruction | Result |
|---|---|---|---|
| 001 | 002081B3 | add x3, x1, x2 (15, 27) | x3 = 3C; single-cycle: cycle 1, multi-cycle: cycle 4 |
| 002 | 00350083 | lb x1, 3(x10) | FFFFFF80 |
| 002 | 00354103 | lbu x2, 3(x10) | 00000080 |
| 002 | 00251183 | lh x3, 2(x10) | FFFF80FF |
| 002 | 00255203 | lhu x4, 2(x10) | 000080FF |
| 002 | 00052283 | lw x5, 0(x10) | 80FF7F01 |
| 002 | 00150303 | lb x6, 1(x10) | 0000007F |
| 002 | 00452003 | lw x0, 4(x10) | read in M, no register write |
| 003 | 00B500A3 | sb x11, 1(x10) | strobe 0010, data 0000D400 |
| 003 | 00B501A3 | sb x11, 3(x10) | strobe 1000, data D4000000 |
| 003 | 00B51123 | sh x11, 2(x10) | strobe 1100, data C3D40000 |
| 003 | 00B52223 | sw x11, 4(x10) | strobe 1111, data A1B2C3D4 |
| 003 | 00B52123 | sw x11, 2(x10) | access_misaligned, no write |
| 004 | 00208463 | beq x1, x2, +8 | taken: exec_q = 8 after X, PC = 8 after C |
| 004 | 00209463 | bne x1, x2, +8 | not taken: PC = 0C after C |
| 004 | 00208363 | beq x1, x2, +6 | exec_q = 12, target_misaligned, PC stays 0C |
| 005 | 00000073 | ecall | deferred, 3 cycles, PC stays 0 |
| 005 | 022081B3 | mul x3, x1, x2 | illegal, 3 cycles, PC stays 0 |

Memory: x10 = 40, word 40 = 80FF7F01, word 44 = 0000C0DE for the loads. x11 = A1B2C3D4 and empty memory for the stores; final words: 40 = C3D4D400, 44 = A1B2C3D4.

Cycles: loads 7 x 5 = 35, stores 5 x 5 = 25, branches 3 x 4 = 12, each stop 3 per pass.

## Values that must be kept

| Instruction | Needed after their phase |
|---|---|
| add | instr, instr_pc, a, b, exec, cond |
| lw | instr, instr_pc, a, imm, exec, cond, mdr |
| sw | instr, instr_pc, a, b, imm, exec, cond |
| beq, taken | instr, instr_pc, a, b, imm, exec, cond |
| jal | instr, instr_pc, imm, exec, cond |

cond is needed by every instruction, because it selects the next PC in COMMIT.

## First divergence of each defect

CH13/expected/mutations.csv. Program order: A, B, C, ecall, illegal_funct7, illegal_opcode, misaligned_load, misaligned_store, misaligned_jal, reset.

## Defects that the commit comparison cannot see

- Memory data register captures every cycle: the value is still correct in COMMIT. Only the phase checks see it.
- Instruction register always enabled: with a steady instruction memory the PC does not move before COMMIT, so the same word is captured again. It is visible only if the instruction input changes after FETCH. The testbench therefore gives a wrong word outside FETCH.
- Operand B not captured is visible in commits.

## Invalid state with the book listing

The store of the test program is fetched, then the state is set to 5 in DECODE. The book listing goes to COMMIT. Address register exec_q still holds 40 from the instruction before, so the store is accepted with old data: status supported instead of illegal, and word 40 is written by mistake.
