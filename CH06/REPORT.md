# Chapter 6: Instruction Encoding and Decode (PR-D1.06)

## 6.1 A 32-Bit Word That Suddenly Means Something

### 6.1.2 Notice and Predict: Stable Register Positions

Predicted and committed before the run. 

| Word or instruction | Prediction | Observed |
|---|---|---|
| 0x00C283B3 | rd 7, rs1 5, rs2 12: add x7, x5, x12 | Same |
| ADD becomes SUB | Only bit 30 changes: 0x40C283B3 | Same |
| addi x5, x0, -2048 | 0x80000293, immediate FFFFF800 | Same |

The positions of rs1 and rs2 stay the same in the R, S and B formats, so the register file can be read before the full decode is finished.

## 6.3 Current Component Architecture

![Logic diagram: instruction fields, decoder, register file and ALU](evidence/CH06/captures/logic_diagram.png)

### 6.3.1 Compact Hardware Design Specification

| Block | Rule |
|---|---|
| Field extractor | Six fixed slices of the word |
| Immediate generator | I, S, B, U and J; the sign comes from bit 31; B and J have bit 0 = 0 |
| Arithmetic decoder | Legal OP and OP-IMM give valid = 1; malformed ones give illegal = 1; other opcodes give 0 and 0 |

All 15 requirements with their tests and assertions: requirements/hds/HDS-CH06.md.

## 6.4 Arithmetic Decode Must Preserve the Frozen ALU Map

### 6.4.1 R-Type OP Decode

Opcode 0110011. Every other funct7 and funct3 pair is illegal.

| funct7 | funct3 | Instruction | ALU code |
|---|---|---|---|
| 0000000 | 000 | ADD | 0 |
| 0100000 | 000 | SUB | 1 |
| 0000000 | 001 | SLL | 5 |
| 0000000 | 010 | SLT | 8 |
| 0000000 | 011 | SLTU | 9 |
| 0000000 | 100 | XOR | 4 |
| 0000000 | 101 | SRL | 6 |
| 0100000 | 101 | SRA | 7 |
| 0000000 | 110 | OR | 3 |
| 0000000 | 111 | AND | 2 |

### 6.4.2 I-Type OP-IMM Decode

Opcode 0010011. Bits [31:25] are checked only for shifts; otherwise they belong to the immediate.

| [31:25] | funct3 | Instruction | ALU code |
|---|---|---|---|
| Any | 000 | ADDI | 0 |
| Any | 010 | SLTI | 8 |
| Any | 011 | SLTIU | 9 |
| Any | 100 | XORI | 4 |
| Any | 110 | ORI | 3 |
| Any | 111 | ANDI | 2 |
| 0000000 | 001 | SLLI | 5 |
| 0000000 | 101 | SRLI | 6 |
| 0100000 | 101 | SRAI | 7 |

## 6.5 Independent Python Instruction Model

### 6.5.1 Reference Experiment: Decode the Anchor Word

| Output for 0x00C283B3 | Value |
|---|---|
| opcode | 0110011 |
| rd, rs1, rs2 | 7, 5, 12 |
| funct3, funct7 | 000, 0000000 |
| valid, illegal | 1, 0 |
| Operand B is immediate | 0 |
| ALU code | 0 (ADD) |

## 6.6 Randomized Round-Trip Thinking

700 seeded random instructions were built from chosen fields, sent through the RTL and compared with those fields. No mismatch. Seed: 20261229.

### 6.6.1 Assertions and Decode Invariants

| Assertion | Rule |
|---|---|
| a_opcode, a_rd, a_funct3, a_rs1, a_rs2, a_funct7 | Each field equals its fixed slice |
| a_sign | I, S, B and J immediates copy the sign from bit 31 |
| a_aligned | B and J immediates end with 0 |
| a_safe | An illegal immediate kind gives 0 |
| a_exclusive | valid and illegal are never both 1 |
| a_other | Other opcodes are neither valid nor illegal |
| a_no_subi | An immediate instruction never gives SUB |
| a_frozen | ALU codes stay within 0 to 9 |

### 6.6.2 Functional Coverage Thinking

{{csv evidence/CH06/decode_coverage.csv}}

### 6.6.3 Defect Injection: Make Decode Lie, Then Catch It

All nine defects required by the book were injected and detected. The PASS-FAIL-PASS result of each one is listed under its RTL exercise in 6.8.3.

| Required defect | Detected in |
|---|---|
| rs1 from [24:20]; rd from the wrong slice | RTL6-001 |
| B immediate drops bit 7; low zero lost; sign extension missing | RTL6-002 |
| SUB as ADD; SRA as SRL; LOAD marked illegal | RTL6-003 |
| Malformed SLLI accepted | RTL6-004 |

## 6.7 A Representative Root-Cause Record

| Field | SUB decoded as ADD |
|---|---|
| Observed | rd, rs1 and rs2 correct, ALU code ADD |
| Expected | ALU code SUB |
| Trigger | 0x40C283B3 |
| Root cause | funct7 ignored when funct3 = 000 |
| Violated requirement | HDS-DEC-011 |
| Repair | Decode each legal funct7 and funct3 pair |
| Regression | PASS |

### 6.7.1 Integrating One Decoded Instruction with Chapters 5 and 4

With x5 = 7 and x12 = 11, the word 0x00C283B3 reads 7 and 11 and the ALU gives 18. rd = 7 is only information: nothing is written back yet. The Chapter 4 and 5 files were not changed.

## 6.8 Exercise Execution Standard: From Instruction Bits to Evidence

### 6.8.2 Notebook Exercise Track

#### NB6-001: Field Explorer

**Result: PASS.** 12 words were split into fields. Changing one field changes only that field (evidence/CH06/nb6_001_fields.csv).

| Word | Format | opcode | rd | funct3 | rs1 | rs2 | funct7 |
|---|---|---|---|---|---|---|---|
| 0x00C283B3 | R (add) | 51 | 7 | 0 | 5 | 12 | 0 |
| 0x40C283B3 | R (sub) | 51 | 7 | 0 | 5 | 12 | 32 |
| 0xFFF30293 | I (addi) | 19 | 5 | 0 | 6 | 31 | 127 |
| 0x00C2A423 | S (sw) | 35 | 8 | 2 | 5 | 12 | 0 |
| 0x00C28863 | B (beq) | 99 | 16 | 0 | 5 | 12 | 0 |
| 0x123453B7 | U (lui) | 55 | 7 | 5 | 8 | 3 | 9 |
| 0x001000EF | J (jal) | 111 | 1 | 0 | 0 | 1 | 0 |

For formats without a field, the number is only part of the immediate and has no register meaning.

#### NB6-002: Immediate Reconstruction

**Result: PASS.** 25 boundary cases, five for each format. Lowest and highest:

| Format | Lowest | Highest |
|---|---|---|
| I | -2048 = FFFFF800 | 2047 = 000007FF |
| S | -2048 = FFFFF800 | 2047 = 000007FF |
| B | -4096 = FFFFF000 | 4094 = 00000FFE |
| U | 00000000 | FFFFF000 |
| J | -1048576 = FFF00000 | 1048574 = 000FFFFE |

#### NB6-003: Arithmetic Oracle

**Result: PASS.** The oracle writes one row for each of the 1,024 funct7 and funct3 pairs of OP and OP-IMM.

| Family | Legal | Illegal |
|---|---|---|
| OP | 10 | 1014 |
| OP-IMM | 771 | 253 |
| Nine other families | 0 | 0 |

#### NB6-004: Mutation Signatures

**Result: PASS.** The smallest word that shows each defect:

| Defect | Word | Correct | Broken | Repaired |
|---|---|---|---|---|
| rs1 from [24:20] | 00008033 | 00000001 | 00000000 | PASS |
| B immediate bits swapped | 000000E3 | 00000800 | 00000400 | PASS |
| SUB decoded as ADD | 40000033 | 00000001 | 00000000 | PASS |
| I sign extension missing | 80000013 | FFFFF800 | 00000800 | PASS |

### 6.8.3 RTL Exercise Track

Command: `python3 common/scripts/run.py CH06`. Seed: 20261229.

![Chapter 6 regression](evidence/CH06/captures/regression.png)

#### RTL6-001: Field Extractor

**Result: PASS.** 4,032 checks on 672 words.

Deliberate defects, then repair:

{{csv evidence/CH06/defects.csv|defect,before,with_defect,repaired|exercise=RTL6-001}}

![rs1 taken from [24:20]: 12 instead of 5](evidence/CH06/waves/RTL6-001_defect1.png)

#### RTL6-002: Immediate Generator

**Result: PASS.** 767 immediates of all five formats, compared with the notebook oracle (evidence/CH06/imm_crosscheck.csv).

Deliberate defects, then repair:

{{csv evidence/CH06/defects.csv|defect,before,with_defect,repaired|exercise=RTL6-002}}

![B immediate without instruction bit 7](evidence/CH06/waves/RTL6-002_defect1.png)

#### RTL6-003: OP Arithmetic Decoder

**Result: PASS.** 5,056 checks: all 1,024 OP combinations and all 126 other opcodes.

Deliberate defects, then repair:

{{csv evidence/CH06/defects.csv|defect,before,with_defect,repaired|exercise=RTL6-003}}

![SUB decoded as ADD](evidence/CH06/waves/RTL6-003_defect1.png)

#### RTL6-004: OP-IMM Arithmetic Decoder

**Result: PASS.** All 1,024 OP-IMM combinations.

Deliberate defects, then repair:

{{csv evidence/CH06/defects.csv|defect,before,with_defect,repaired|exercise=RTL6-004}}

![Malformed SLLI accepted](evidence/CH06/waves/RTL6-004_defect1.png)

#### RTL6-005: Decode + Register File + ALU Slice

**Result: PASS.** 753 cycles, including 700 random instructions.

Deliberate defects, then repair:

{{csv evidence/CH06/defects.csv|defect,before,with_defect,repaired|exercise=RTL6-005 Slice}}

![SUB decoded as ADD in the slice](evidence/CH06/waves/RTL6-005 Slice_defect1.png)

## 6.9 ISA Exercise Track: Read the Bits, Not the Mnemonic

#### ISA6-001: Decode 0x00C283B3

**Result: PASS.**

| Field | Bits | Binary | Value |
|---|---|---|---|
| funct7 | [31:25] | 0000000 | 0 |
| rs2 | [24:20] | 01100 | x12 |
| rs1 | [19:15] | 00101 | x5 |
| funct3 | [14:12] | 000 | 0 |
| rd | [11:7] | 00111 | x7 |
| opcode | [6:0] | 0110011 | OP |

Meaning: add x7, x5, x12.

#### ISA6-002: Make ADD Become SUB

**Result: PASS.** Only bit 30 changes. rd, rs1 and rs2 stay the same.

| Word | funct7 | Meaning |
|---|---|---|
| 0x00C283B3 | 0000000 | add x7, x5, x12 |
| 0x40C283B3 | 0100000 | sub x7, x5, x12 |

#### ISA6-003: Immediate Sign Boundary

**Result: PASS.**

| Instruction | Word | Bit 31 | Immediate |
|---|---|---|---|
| addi x5, x0, 2047 | 7FF00293 | 0 | 000007FF |
| addi x5, x0, 2046 | 7FE00293 | 0 | 000007FE |
| addi x5, x0, -2047 | 80100293 | 1 | FFFFF801 |
| addi x5, x0, -2048 | 80000293 | 1 | FFFFF800 |

#### ISA6-004: R, I, S, B, U, J Field Sketch

**Result: PASS.**

| Format | Example | Word | Fields from bit 31 to bit 0 |
|---|---|---|---|
| R | add x7, x5, x12 | 00C283B3 | funct7 0000000, rs2 01100, rs1 00101, funct3 000, rd 00111, opcode 0110011 |
| I | addi x5, x6, -1 | FFF30293 | imm[11:0] 111111111111, rs1 00110, funct3 000, rd 00101, opcode 0010011 |
| S | sw x12, 8(x5) | 00C2A423 | imm[11:5] 0000000, rs2 01100, rs1 00101, funct3 010, imm[4:0] 01000, opcode 0100011 |
| B | beq x5, x12, +16 | 00C28863 | imm[12] 0, imm[10:5] 000000, rs2 01100, rs1 00101, funct3 000, imm[4:1] 1000, imm[11] 0, opcode 1100011 |
| U | lui x7, 0x12345 | 123453B7 | imm[31:12] 00010010001101000101, rd 00111, opcode 0110111 |
| J | jal x1, +2048 | 001000EF | imm[20] 0, imm[10:1] 0000000000, imm[11] 1, imm[19:12] 00000000, rd 00001, opcode 1101111 |

#### ISA6-005: The Assembler Is a Cross-Check, Not the Oracle

**Result: PASS.** srai x10, x11, 4 was predicted by hand as 0x4045D513, and the assembler gives the same word. 610 of 610 assembled instructions also match the notebook oracle.

![Assembler cross-check](evidence/CH06/captures/assembler.png)

### 6.9.1 Integrated Mini Project: Machine Word to ALU Evidence

**Result: PASS.** Machine-word-to-ALU trace:

| Word | rs1, rs2 | rs1 data | rs2 data | ALU operation | Result | valid, illegal |
|---|---|---|---|---|---|---|
| 00C283B3 | x5, x12 | 00000007 | 0000000B | 0 (ADD) | 00000012 | 1, 0 |
| 40C283B3 | x5, x12 | 00000007 | 0000000B | 1 (SUB) | FFFFFFFC | 1, 0 |
| 00C2F3B3 | x5, x12 | 00000007 | 0000000B | 2 (AND) | 00000003 | 1, 0 |
| 00C2E3B3 | x5, x12 | 00000007 | 0000000B | 3 (OR) | 0000000F | 1, 0 |
| 00C2C3B3 | x5, x12 | 00000007 | 0000000B | 4 (XOR) | 0000000C | 1, 0 |
| 00C293B3 | x5, x12 | 00000007 | 0000000B | 5 (SLL) | 00003800 | 1, 0 |
| 00C2D3B3 | x5, x12 | 00000007 | 0000000B | 6 (SRL) | 00000000 | 1, 0 |
| 40C2D3B3 | x5, x12 | 00000007 | 0000000B | 7 (SRA) | 00000000 | 1, 0 |
| 00C2A3B3 | x5, x12 | 00000007 | 0000000B | 8 (SLT) | 00000001 | 1, 0 |
| 00C2B3B3 | x5, x12 | 00000007 | 0000000B | 9 (SLTU) | 00000001 | 1, 0 |
| 00B253B3 | x4, x11 | 80000000 | 00000004 | 6 (SRL) | 08000000 | 1, 0 |
| 40B253B3 | x4, x11 | 80000000 | 00000004 | 7 (SRA) | F8000000 | 1, 0 |
| 02C283B3 | x5, x12 | 00000007 | 0000000B | 0 | 00000012 | 0, 1 |

All 40 rows: evidence/CH06/word_to_alu_trace.csv. The result is used only when valid = 1.

![GTKWave: a machine word selects the ALU operation](evidence/CH06/captures/gtkwave_word_to_alu.png)

| Deliverable | Status | Evidence |
|---|---|---|
| Instruction oracle | PASS | CH06/model |
| Field extractor RTL | PASS | CH06/rtl/edurv32_instruction_fields.sv |
| Immediate generator RTL | PASS | CH06/rtl/edurv32_imm_gen.sv |
| Arithmetic decoder RTL | PASS | CH06/rtl/edurv32_alu_decode.sv |
| Register-file setup | PASS, written before use, no reset assumed | CH06/tb |
| R-type integration | PASS | CH06/rtl/edurv32_decode_slice.sv |
| Directed suite | PASS | evidence/CH06/word_to_alu_trace.csv |
| Mutation campaign | PASS, 13 of 13 detected | evidence/CH06/defects.csv |
| Evidence manifest | PASS | CH06/ip_manifest.md |
| Peer reproduction | PASS from a clean copy; second person OPEN | evidence/DAY1/clean_reproduction.log |

### 6.9.3 Engineering Decisions for the Decode Baseline

ADR-CH06-001: valid means a legal OP or OP-IMM instruction, and illegal means a malformed one. Any other opcode gives 0 and 0, because it may be legal for another unit. Status: accepted.

## 6.10 Misconception Repair

### 6.10.2 EduRV-32 Processor Progress

| Inherited | New | Still missing |
|---|---|---|
| Register file and ALU, unchanged | Field extractor, immediate generator, arithmetic decoder | Program counter, operand B selector, write-back, memory, control unit |

### 6.10.3 Engineering Confidence Check

OPEN. Answered by the participant: 4 of 22 Yes, 18 Not yet (CH06/confidence_check.md). Immediate instructions are decoded, but they do not reach the ALU yet.
