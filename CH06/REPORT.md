# Chapter 6 - Instruction Encoding and Decode (PR-D1.06)

**Goal.** Turn a 32-bit machine word into register addresses, an immediate and the correct ALU operation.

## 6.1 Work completed

| Exercise | Work | Result |
|---|---|---|
| NB6-001 | Field explorer, 12 words | PASS |
| NB6-002 | Immediate reconstruction, 25 boundary cases | PASS |
| NB6-003 | Arithmetic oracle, 2,048 combinations | PASS |
| NB6-004 | Four mutation signatures | PASS |
| RTL6-001 | Field extractor, 672 words | PASS |
| RTL6-002 | Immediate generator, 767 cases | PASS |
| RTL6-003 | OP decoder, all 1,024 combinations and 126 other opcodes | PASS |
| RTL6-004 | OP-IMM decoder, all 1,024 combinations | PASS |
| RTL6-005 | Decode, register file and ALU, 700 random round trips | PASS |
| ISA6-001 to 005 | Hand decode, ADD to SUB, sign boundary, six formats, assembler check | PASS |
| Mini-project | Machine Word to ALU Evidence | PASS |

## 6.2 Hand decode of 0x00C283B3

| Field | Bits | Binary | Value |
|---|---|---|---|
| funct7 | [31:25] | 0000000 | 0 |
| rs2 | [24:20] | 01100 | x12 |
| rs1 | [19:15] | 00101 | x5 |
| funct3 | [14:12] | 000 | 0 |
| rd | [11:7] | 00111 | x7 |
| opcode | [6:0] | 0110011 | OP |

Meaning: add x7, x5, x12. Changing only bit 30 gives 0x40C283B3, sub x7, x5, x12.

## 6.3 Decode table and logic diagram

| funct3 | funct7 | OP (0110011) | OP-IMM (0010011) | ALU code |
|---|---|---|---|---|
| 000 | 0000000 | ADD | ADDI (any funct7) | 0 |
| 000 | 0100000 | SUB | No SUBI exists | 1 |
| 111 | 0000000 | AND | ANDI (any funct7) | 2 |
| 110 | 0000000 | OR | ORI (any funct7) | 3 |
| 100 | 0000000 | XOR | XORI (any funct7) | 4 |
| 001 | 0000000 | SLL | SLLI | 5 |
| 101 | 0000000 | SRL | SRLI | 6 |
| 101 | 0100000 | SRA | SRAI | 7 |
| 010 | 0000000 | SLT | SLTI (any funct7) | 8 |
| 011 | 0000000 | SLTU | SLTIU (any funct7) | 9 |

Every other function of these two opcodes is illegal. Any other opcode is neither valid nor illegal here.

![Logic diagram: machine word to register file, decoder and ALU](evidence/CH06/captures/logic_diagram.png)

## 6.4 One word per format

| Format | Example | Word | Immediate |
|---|---|---|---|
| R | add x7, x5, x12 | 00C283B3 | None |
| I | addi x5, x6, -1 | FFF30293 | FFFFFFFF |
| S | sw x12, 8(x5) | 00C2A423 | 00000008 |
| B | beq x5, x12, +16 | 00C28863 | 00000010 |
| U | lui x7, 0x12345 | 123453B7 | 12345000 |
| J | jal x1, +2048 | 001000EF | 00000800 |

The bit fields of each word are marked in CH06/answers.md.

## 6.5 Assembler cross-check

The words were predicted and committed first, then assembled with `-march=rv32i`. The GNU assembler agreed with all 10 predictions and with 600 random instructions. It shares no code with this project, so it is the strongest independent check of Day 1.

![Predicted words against the GNU assembler](evidence/CH06/captures/assembler.png)

## 6.6 Machine word to ALU trace

| Word | Instruction | rs1 data | rs2 data | ALU code | Result |
|---|---|---|---|---|---|
| 00C283B3 | add x7, x5, x12 | 7 | 11 | 0 | 00000012 (18) |
| 40C283B3 | sub x7, x5, x12 | 7 | 11 | 1 | FFFFFFFC |
| 00C2F3B3 | and x7, x5, x12 | 7 | 11 | 2 | 00000003 |
| 00C2E3B3 | or x7, x5, x12 | 7 | 11 | 3 | 0000000F |
| 00C2C3B3 | xor x7, x5, x12 | 7 | 11 | 4 | 0000000C |
| 00C293B3 | sll x7, x5, x12 | 7 | 11 | 5 | 00003800 |
| 00C2A3B3 | slt x7, x5, x12 | 7 | 11 | 8 | 00000001 |
| 00B253B3 | srl x7, x4, x11 | 80000000 | 4 | 6 | 08000000 |
| 40B253B3 | sra x7, x4, x11 | 80000000 | 4 | 7 | F8000000 |

![GTKWave capture: machine words select the ALU operation](evidence/CH06/captures/gtkwave_word_to_alu.png)

rd is information only. Nothing is written back in this chapter.

## 6.7 Coverage

{{csv evidence/CH06/decode_coverage.csv}}

## 6.8 Regression

Command: `python3 common/scripts/run.py CH06`. Seed: 20261229.

![Chapter 6 regression](evidence/CH06/captures/regression.png)

## 6.9 PASS-FAIL-PASS

{{csv evidence/CH06/defects.csv|exercise,defect,before,with_defect,repaired}}

![SUB decoded as ADD: word 40C283B3 gives code 0](evidence/CH06/waves/RTL6-005 Slice_defect1.png)

![B immediate without instruction bit 7](evidence/CH06/waves/RTL6-002_defect1.png)

## 6.10 Decision, finding and limits

- ADR-CH06-001: valid and illegal describe only OP and OP-IMM instructions.
- The first lint run warned that the immediate generator does not use bits [6:0]. This is intended, because the opcode never carries immediate bits. It is now documented in the RTL.
- Loads, stores, branches, jumps, write-back and the program counter are not implemented yet.
