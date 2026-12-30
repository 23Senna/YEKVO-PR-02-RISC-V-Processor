# Chapter 1 - Bits Become Hardware (PR-D1.01)

**Goal.** Turn a voltage into a bit, a bit into a number, and a truth table into tested hardware.

## 1.1 Work completed

| Exercise | Work | Result |
|---|---|---|
| NB01-001 | Number representation explorer | PASS |
| NB01-002 | Truth-table generator | PASS |
| RTL01-001 | Logic unit, all input pairs | PASS |
| RTL01-002 | 32-bit mask unit | PASS |
| RTL01-003 | Five width and sign cases, all 65,536 input pairs | PASS |
| ISA01-001 to 003 | Word expansion, fields, sign extension | PASS |
| Mini-project | Bitfield Inspector, 208 notebook/RTL pairs | PASS |

## 1.2 Predictions and observations

| Prediction | Observed |
|---|---|
| 1.4 V is not guaranteed; 0.1 and 0.7 V are 0; 2.0 and 3.2 V are 1 | Agrees with the VIL and VIH limits |
| -13 in 8 bits is 11110011 | Same |
| 15 + 1 gives 0; 7 + 1 gives -8 (four bits) | Same |
| Wrong sign threshold fails only for 1000 | Same |
| XOR replaced by OR fails only at a=1, b=1 | Same |
| Mask defect fails only when upper bits are selected | First failure was word and mask FFFFFFFF |

## 1.3 Truth table and logic diagram

| a | b | AND | OR | XOR | NOT a | NAND | NOR | XNOR |
|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 |
| 0 | 1 | 0 | 1 | 1 | 1 | 1 | 0 | 0 |
| 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 |
| 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 |

`execute_allowed` is 1 only when enable = 1, reset = 0 and illegal = 0.

![Logic diagram: Bitfield Inspector (top) and logic unit (bottom)](evidence/CH01/captures/logic_diagram.png)

**Delay reasoning.** Each logic-unit output is about one gate delay. The mask unit is one gate plus the operation selector. All 32 bits work in parallel, so width adds no logic depth. No timing tool was run.

## 1.4 Instruction words

| Word | [6:0] | [11:7] | [19:15] | [24:20] | [31:25] |
|---|---|---|---|---|---|
| 0x003100B3 | 0110011 | 00001 | 00010 | 00011 | 0000000 |
| 0xFFF28293 | 0010011 | 00101 | 00101 | 11111 | 1111111 |
| 0x00000013 | 0010011 | 00000 | 00000 | 00000 | 0000000 |

The 12-bit value 1111 1111 1101 is 4093 unsigned, -3 signed, and 0xFFFFFFFD after sign extension.

## 1.5 Regression

Command: `python3 common/scripts/run.py CH01`. Seed: 20261229.

![Chapter 1 regression](evidence/CH01/captures/regression.png)

## 1.6 PASS-FAIL-PASS

{{csv evidence/CH01/defects.csv|exercise,defect,before,with_defect,repaired}}

![XOR replaced by OR in the logic unit](evidence/CH01/waves/RTL01-001_defect1.png)

![Mask-width defect in the Bitfield Inspector](evidence/CH01/waves/Bitfield Inspector_defect1.png)

## 1.7 Decision and limits

ADR-CH01-001: words are stored as unsigned 32-bit patterns, and signed reading is applied only where needed.

During review, `execute_allowed` was found to use the wrong input names compared with the book. It was corrected and the notebook was run again.

These tests prove the listed functions in simulation. They do not prove timing or any instruction execution.
