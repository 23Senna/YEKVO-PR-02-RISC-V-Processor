# CH06 written answers

## ISA6-001 hand decode of 0x00C283B3

| Field | Bits | Binary | Value |
|---|---|---|---|
| funct7 | [31:25] | 0000000 | 0 |
| rs2 | [24:20] | 01100 | x12 |
| rs1 | [19:15] | 00101 | x5 |
| funct3 | [14:12] | 000 | 0 |
| rd | [11:7] | 00111 | x7 |
| opcode | [6:0] | 0110011 | OP |

Meaning: add x7, x5, x12. The disassembler gives the same (t2, t0, a2 are x7, x5, x12).

## ISA6-002 ADD becomes SUB

| Word | funct7 | Meaning |
|---|---|---|
| 0x00C283B3 | 0000000 | add x7, x5, x12 |
| 0x40C283B3 | 0100000 | sub x7, x5, x12 |

Only bit 30 changes. rd, rs1 and rs2 stay the same.

## ISA6-003 immediate sign boundary

| Instruction | Word | Bit 31 | Immediate |
|---|---|---|---|
| addi x5, x0, 2047 | 7FF00293 | 0 | 000007FF |
| addi x5, x0, 2046 | 7FE00293 | 0 | 000007FE |
| addi x5, x0, -2047 | 80100293 | 1 | FFFFF801 |
| addi x5, x0, -2048 | 80000293 | 1 | FFFFF800 |

## ISA6-004 one annotated word per format

| Format | Example | Word | Fields from bit 31 to bit 0 |
|---|---|---|---|
| R | add x7, x5, x12 | 00C283B3 | funct7 0000000, rs2 01100, rs1 00101, funct3 000, rd 00111, opcode 0110011 |
| I | addi x5, x6, -1 | FFF30293 | imm[11:0] 111111111111, rs1 00110, funct3 000, rd 00101, opcode 0010011 |
| S | sw x12, 8(x5) | 00C2A423 | imm[11:5] 0000000, rs2 01100, rs1 00101, funct3 010, imm[4:0] 01000, opcode 0100011 |
| B | beq x5, x12, +16 | 00C28863 | imm[12] 0, imm[10:5] 000000, rs2 01100, rs1 00101, funct3 000, imm[4:1] 1000, imm[11] 0, opcode 1100011 |
| U | lui x7, 0x12345 | 123453B7 | imm[31:12] 00010010001101000101, rd 00111, opcode 0110111 |
| J | jal x1, +2048 | 001000EF | imm[20] 0, imm[10:1] 0000000000, imm[11] 1, imm[19:12] 00000000, rd 00001, opcode 1101111 |

Assembler commands: `as -march=rv32i -mabi=ilp32`, `ld -m elf32lriscv --no-relax -Ttext=0`, `objdump -d -M no-aliases`.

## ISA6-005 assembler as a cross-check

Prediction for srai x10, x11, 4: funct7 0100000, shift amount 00100, rs1 01011, funct3 101, rd 01010, opcode 0010011, so 0x4045D513. The assembler gives the same word. No mismatch needed an explanation. The prediction was committed before the assembler was used.

## Root-cause record: SUB decoded as ADD

| Field | Content |
|---|---|
| Observed | rd, rs1 and rs2 correct, ALU code ADD |
| Expected | ALU code SUB |
| Trigger | 0x40C283B3: opcode OP, funct3 000, funct7 0100000 |
| Root cause | funct7 ignored when funct3 = 000 |
| Violated requirement | HDS-DEC-011 |
| Repair | Decode each legal funct7 and funct3 pair explicitly |
| Regression | All OP, all OP-IMM, 700 random round trips and the slice, all PASS |
