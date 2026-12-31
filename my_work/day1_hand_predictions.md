# Day 1 - My own predictions by hand

Work these out on paper before looking at the report, the answers or the predictions files. Then compare and write what was different.

Date: 31 December 2026

## 1. Voltage to bit (Section 1.1.1), VIL = 0.8 V, VIH = 2.0 V

| Input voltage | My answer (0, 1 or not guaranteed) | Reason |
|---|---|---|
| 0.1 V | 0 | Vin ≤ Vil (LOW) |
| 0.7 V | 0 | Vin ≤ Vil (LOW) |
| 1.4 V | not guaranteed | Vin value is in between the Vil and Vih value, so not guaranteed |
| 2.0 V | 1 | Vin ≥ Vih (HIGH) |
| 3.2 V | 1 | Vin ≥ Vih (HIGH) |

## 2. Number representation (Chapter 1)

| Case | My answer |
|---|---|
| -13 in 8-bit two's complement | 11110011 |
| 15 + 1 in 4 bits | 0000 |
| 7 + 1 in 4 bits, read as unsigned and as signed | 1000, 8 (unsigned), -8 (signed two's complement) |

## 3. Register with enable (Chapter 3), q starts at 0

| Cycle | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| d | 5 | 6 | 7 | 8 | 9 |
| enable | 1 | 0 | 0 | 1 | 0 |
| My q after the edge | 5 | 5 | 5 | 8 | 8 |

## 4. ALU results (Chapter 4), 32 bits

| Operation | Result | Carry | Overflow | Zero | Negative |
|---|---|---|---|---|---|
| 0x7FFFFFFF + 1 | 0x80000000 | 0 | 1 | 0 | 1 |
| 0xFFFFFFFF + 1 | 0x00000000 | 1 | 0 | 1 | 0 |
| 0 - 1 | 0xFFFFFFFF | 0 | 0 | 0 | 1 |

| Operation | Result |
|---|---|
| SLT 0xFFFFFFFF, 1 | Not yet |
| SLTU 0xFFFFFFFF, 1 | Not yet |
| SRA 0x80000000 by 4 | Not yet |

## 5. Register file (Chapter 5): x5 holds 7, then 20 is written to x5 while x5 is read

| Moment | My read value |
|---|---|
| Before the clock edge | 7 |
| After the clock edge | 20 |

## 6. Decode 0x00C283B3 (Chapter 6), with x5 = 7 and x12 = 11

| Field | My answer |
|---|---|
| opcode | Not yet |
| rd | Not yet |
| funct3 | Not yet |
| rs1 | Not yet |
| rs2 | Not yet |
| funct7 | Not yet |
| Instruction | Not yet |
| Result | Not yet |

## Comparison

Filled in by the AI tool from the answers above. The answers themselves are unchanged.

| Question | Different from the report? | Note |
|---|---|---|
| 1. Voltage to bit | No, all 5 correct | - |
| 2. Number representation | No, all 3 correct | - |
| 3. Register with enable | No, all 5 cycles correct | - |
| 4. ALU results, first table | No, all 3 rows correct | - |
| 4. SLT, SLTU, SRA | Not answered yet | To be studied |
| 5. Register file | No, both correct | - |
| 6. Decode 0x00C283B3 | Not answered yet | To be studied |

## Tests I ran myself

| Date | Command | Output | Exit code |
|---|---|---|---|
| 31 December 2026 | iverilog -g2012 -o simv and_gate.sv and_gate_tb.sv, then vvp simv (Chapter 0 AND gate) | PASS, then and_gate_tb.sv:27: $finish called at 4 (1s) | 0 |
