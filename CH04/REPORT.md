# Chapter 4 - Arithmetic Logic Unit (PR-D1.04)

**Goal.** Build the 32-bit ALU of EduRV-32 and show that its tests can reject realistic arithmetic mistakes.

## 4.1 Work completed

| Exercise | Work | Result |
|---|---|---|
| NB4-001 | Add and subtract, every pair for widths 2 to 8 | PASS |
| NB4-002 | Independent ALU model, 21 unit tests | PASS |
| NB4-003 | Correct and broken 4-bit carry chain | PASS |
| NB4-004 | Carry and overflow classes | PASS |
| RTL4-001 | Full adder, all 8 inputs | PASS |
| RTL4-002 | Ripple adder, all 4-bit and 8-bit pairs | PASS |
| RTL4-003 | Shared add/subtract unit | PASS |
| RTL4-004 | Shift and compare unit | PASS |
| RTL4-005 | Complete ALU, 5,360 model vectors | PASS |
| ISA4-001 to 004 | Mapping, SLT/SLTU, shift amount, trace | PASS |
| Mini-project | Verified ALU release candidate | PASS |

## 4.2 ALU specification and logic diagram

| Code | Operation | Result |
|---|---|---|
| 0 | ADD | a + b |
| 1 | SUB | a - b |
| 2 | AND | a AND b |
| 3 | OR | a OR b |
| 4 | XOR | a XOR b |
| 5 | SLL | Shift left by b[4:0] |
| 6 | SRL | Shift right, zero fill |
| 7 | SRA | Shift right, sign fill |
| 8 | SLT | 1 if a < b, signed |
| 9 | SLTU | 1 if a < b, unsigned |
| A to F | Illegal | Result 0, illegal = 1 |

Carry is the adder carry out; for SUB, 1 means no borrow. Carry and overflow are 0 for all other operations.

![Logic diagram of the ALU: ADD and SUB share one adder](evidence/CH04/captures/logic_diagram.png)

## 4.3 Predictions and observations

| Case | Predicted and observed result | Carry | Overflow |
|---|---|---|---|
| FFFFFFFF + 1 | 00000000 | 1 | 0 |
| 7FFFFFFF + 1 | 80000000 | 0 | 1 |
| 80000000 - 1 | 7FFFFFFF | 1 | 1 |
| 0 - 1 | FFFFFFFF | 0 | 0 |

Other predictions also matched: SLT and SLTU of FFFFFFFF and 1 give 1 and 0, and the cut carry chain fails for 96 of 256 pairs, first at a=1, b=3, always 4 too small.

## 4.4 Carry against overflow (4-bit addition)

| Carry | Overflow | Pairs of 256 | Example |
|---|---|---|---|
| 0 | 0 | 108 | 4 + 2 = 6 |
| 0 | 1 | 28 | 5 + 7 = 12, signed -4 |
| 1 | 0 | 84 | 12 + 6 = 2, signed -4 + 6 = 2 |
| 1 | 1 | 36 | 10 + 11 = 5, signed -6 + -5 = 5 |

Each flag can be 1 without the other, so neither can replace the other.

## 4.5 ALU trace (ISA4-004)

| Step | A | B | Result |
|---|---|---|---|
| ADD | 00000005 | 00000007 | 0000000C |
| SUB | 0000000C | 00000002 | 0000000A |
| XOR | 0000000A | FFFFFFFF | FFFFFFF5 |
| SLTU | FFFFFFF5 | 00000010 | 00000000 |

## 4.6 Regression

Command: `python3 common/scripts/run.py CH04`. Seed: 20261229, 200 random pairs per operation code plus all boundary values.

![Chapter 4 regression](evidence/CH04/captures/regression.png)

Synthesis with Yosys: 1,319 generic cells for the ALU, 0 latches.

## 4.7 PASS-FAIL-PASS

{{csv evidence/CH04/defects.csv|exercise,defect,before,with_defect,repaired}}

All eight defects required by the book are in the RTL4-005 rows.

![ALU with a broken carry at bit 16: 1 + 7FFFFFFF gives 7FFF0000](evidence/CH04/waves/RTL4-005 ALU_defect1.png)

![SRA that fills with zero instead of the sign](evidence/CH04/waves/RTL4-004_defect1.png)

## 4.8 Release candidate

| Item | Status |
|---|---|
| Specification, model, RTL, tests, assertions, defects, synthesis | Complete, listed in CH04/ip_manifest.md |
| Decision record | ADR-CH04-001: inferred adder |
| Clean-checkout reproduction | See the Day 1 closing section |
| Review by a second person | OPEN |

**Limits.** 32-bit inputs cannot be tested exhaustively. No timing, FPGA or ASIC result is claimed.
