# CH11 written answers

## 11.7.3 Root Cause: Find the First Broken Responsibility

| Field | Store writes a register |
|---|---|
| First different row | Misaligned-store program, PC 04, sw x3, 4(x1) |
| First different field | rd_we: expected 0, observed 1 |
| Root cause | Write enable was also set for stores. Immediate bits [4:0] = 4 were then used as rd. |
| Why Program B did not show it | Its store has offset 0, so the false rd is x0 |
| Repair and regression | Write enable only for loads and Chapter 9 writes. PASS |

## ISA11-001: Assemble and Trace an Arithmetic Dependency Chain

**Result: PASS.** All five predicted words equal the assembler output. Manual decode:

| Word | funct7 / immediate | rs2 | rs1 | funct3 | rd | Opcode | Meaning |
|---|---|---|---|---|---|---|---|
| 002081B3 | 0000000 | 2 | 1 | 000 | 3 | 33 | add x3, x1, x2 |
| 00500093 | 5 | - | 0 | 000 | 1 | 13 | addi x1, x0, 5 |

## ISA11-002: Store-Then-Load Round Trip

**Result: PASS.** Values: see 11.6.2. Memory bytes 40 to 43 before: 00, 00, 00, 00. After: 44, 33, 22, 11, because the lowest byte is stored first. lw x0 still reads memory and writes no register.

## ISA11-003: Branch Loop and JAL Link

**Result: PASS.** Offset of bne = -4, offset of jal = +8. Link x5 = 0C + 4 = 10. PC history: see 11.6.3.

## ISA11-004: Deferred and Illegal Stop Signatures

**Result: PASS.** The test instruction is at PC 04. x3 = 55 and memory word 40 = CAFEF00D stay unchanged, and the PC stays 04 for two more cycles.

| Word | Instruction | Status |
|---|---|---|
| 00000073 | ecall | deferred |
| 00100073 | ebreak | deferred |
| 0FF0000F | fence | deferred |
| 022081B3 | mul x3, x1, x2, not in RV32I | illegal |
| 002081FF | Unknown opcode 7F | illegal |
| 0030B023 | Store with funct3 3 | illegal |

This is not a trap: no cause is saved and no handler runs.

## ISA11-005: Misalignment as Runtime Evidence, Not Encoding Illegality

**Result: PASS.** The words are legal instructions. Only the run-time address is wrong, so the status is not illegal. No register, memory or PC change.

| Instruction | Address or target | Status |
|---|---|---|
| lw x3, 0(x1) | 42 | access_misaligned |
| sw x3, 1(x1) | 41 | access_misaligned |
| sh x3, 0(x1) | 41 | access_misaligned |
| jal x3, +6 | 0A | target_misaligned |
| jalr x3, 2(x1) | 42 | target_misaligned |
| beq x0, x0, +6 | 0A | target_misaligned |
