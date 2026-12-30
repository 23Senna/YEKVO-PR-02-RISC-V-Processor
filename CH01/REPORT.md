# Chapter 1: Bits Become Hardware (PR-D1.01)

## 1.1 A Processor Does Not Begin with an Instruction

### 1.1.1 Notice and Predict: When Is a Voltage a Bit?

Predicted and committed before the run. VIL = 0.8 V, VIH = 2.0 V.

| Input voltage | 0.1 V | 0.7 V | 1.4 V | 2.0 V | 3.2 V |
|---|---|---|---|---|---|
| Prediction | 0 | 0 | Not guaranteed | 1 | 1 |
| Reason | Below VIL | Below VIL | Between the limits | At VIH | Above VIH |

## 1.4 Propagation Delay: Correct Logic Can Still Arrive Late

**Delay reasoning.** Each logic-unit output is about one gate delay. In the mask unit the slowest path is one gate plus the operation selector. All 32 bits work in parallel, so width adds no logic depth. No timing tool was run.

## 1.5 Verification: Evidence Before Confidence

### 1.5.1 Notebook Exercise Track

#### NB01-001: Number Representation Explorer

**Result: PASS.** All predictions matched.

| Case | Predicted and observed |
|---|---|
| -13 in 8 bits | 11110011 |
| 15 + 1 in 4 bits | 0000, wraps to 0 |
| 7 + 1 in 4 bits | 1000: unsigned 8, signed -8 |
| Wrong sign threshold | Fails only for 1000 (gives 8, correct is -8) |

| Pattern | Unsigned | Signed | Pattern | Unsigned | Signed |
|---|---|---|---|---|---|
| 0000 | 0 | 0 | 1000 | 8 | -8 |
| 0001 | 1 | 1 | 1001 | 9 | -7 |
| 0010 | 2 | 2 | 1010 | 10 | -6 |
| 0011 | 3 | 3 | 1011 | 11 | -5 |
| 0100 | 4 | 4 | 1100 | 12 | -4 |
| 0101 | 5 | 5 | 1101 | 13 | -3 |
| 0110 | 6 | 6 | 1110 | 14 | -2 |
| 0111 | 7 | 7 | 1111 | 15 | -1 |

The stored bits are the same in both readings. Only the chosen rule gives the top bit weight +8 or -8, so bits alone do not carry a sign.

#### NB01-002: Truth-Table Generator

**Result: PASS.** AND, OR, XOR and execute_allowed were generated. A wrong input count (3 declared, 2 used) is rejected.

| enable | reset | illegal | execute_allowed |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 0 |
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 0 | 1 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 0 |
| 1 | 1 | 1 | 0 |

## 1.6 RTL Exercise Track

Command: `python3 common/scripts/run.py CH01`. Seed: 20261229.

![Chapter 1 regression](evidence/CH01/captures/regression.png)

#### RTL01-001: Complete the Logic Unit

**Result: PASS.** All 4 input pairs checked. Ports are listed in requirements/interfaces/CH01_interfaces.md.

![Logic diagram of the logic unit](evidence/CH01/captures/logic_diagram.png)

| a | b | AND | OR | XOR | NOT a | NAND | NOR | XNOR |
|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 |
| 0 | 1 | 0 | 1 | 1 | 1 | 1 | 0 | 0 |
| 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 |
| 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 |

![Correct logic unit: all four input pairs match the truth table](evidence/CH01/waves/RTL01-001_clean.png)

Deliberate defects, then repair:

{{csv evidence/CH01/defects.csv|defect,before,with_defect,repaired|exercise=RTL01-001}}

![XOR replaced by OR: first difference at a=1, b=1, as predicted](evidence/CH01/waves/RTL01-001_defect1.png)

#### RTL01-002: Build a 32-bit Mask Unit

**Result: PASS.** 1,120 checks: all-zero, all-one, alternating, one-hot and seeded random operands for all four operations.

| op_i | result_o |
|---|---|
| 00 | a AND b |
| 01 | a OR b |
| 10 | a XOR b |
| 11 | NOT a |

Deliberate defects, then repair:

{{csv evidence/CH01/defects.csv|defect,before,with_defect,repaired|exercise=RTL01-002}}

![Wrong operation selected: code 10 gives OR](evidence/CH01/waves/RTL01-002_defect1.png)

#### RTL01-003: Width and Signedness Review

**Result: PASS.** All 65,536 pairs of 8-bit inputs checked for the five corrected cases.

| Case | Intention | Actual contract | Risk | Correction | Boundary test |
|---|---|---|---|---|---|
| 1 Implicit truncation | 9-bit sum | Sum is made in 8 bits | 255 + 1 gives 0 | Extend both operands first | 1 + 255 = 256 |
| 2 Unintended extension | Signed byte to 32 bits | Upper bits become 0 | -128 becomes 128 | Copy the sign bit | 0x80 gives 0xFFFFFF80 |
| 3 Mixed signedness | Signed compare | One unsigned operand makes it unsigned | 0 < -128 becomes true | Make both signed | 0 against -128 |
| 4 Unsized constant | Detect wrap to 0 | 1 is 32 bits, so 255 + 1 = 256 | Wrap never seen | Use 8-bit constants | a = 255 |
| 5 Narrow destination | Average | Sum is limited to 8 bits first | (1 + 255) / 2 gives 0 | Use a 9-bit intermediate | 1 and 255 |

Deliberate defects, then repair:

{{csv evidence/CH01/defects.csv|defect,before,with_defect,repaired|exercise=RTL01-003}}

![Case 1: the carry is lost at 1 + 255](evidence/CH01/waves/RTL01-003_defect1.png)

### 1.6.1 ISA Exercise Track: Preparing to Read RISC-V

#### ISA01-001: Read a 32-bit Machine Word

**Result: PASS.** Every bit with its position label is in evidence/CH01/isa01_001_bits.csv.

| Word | [31:24] | [23:16] | [15:8] | [7:0] |
|---|---|---|---|---|
| 0x003100B3 | 00000000 | 00110001 | 00000000 | 10110011 |
| 0xFFF28293 | 11111111 | 11110010 | 10000010 | 10010011 |
| 0x00000013 | 00000000 | 00000000 | 00000000 | 00010011 |

#### ISA01-002: Masks and Fields

**Result: PASS.** The five fields leave out bits [14:12], so the word is rebuilt exactly only when [14:12] is added.

| Word | [6:0] | [11:7] | [19:15] | [24:20] | [31:25] |
|---|---|---|---|---|---|
| 0x003100B3 | 0110011 | 00001 | 00010 | 00011 | 0000000 |
| 0xFFF28293 | 0010011 | 00101 | 00101 | 11111 | 1111111 |
| 0x00000013 | 0010011 | 00000 | 00000 | 00000 | 0000000 |

#### ISA01-003: Sign Extension Preview

**Result: PASS.**

| Reading of 1111 1111 1101 | Value |
|---|---|
| Unsigned, 12 bits | 4093 |
| Signed, 12 bits | -3 |
| Sign-extended to 32 bits | 0xFFFFFFFD, -3 |

The value stays the same because the copied sign bits add up to the weight the old sign bit had: for 12 bits, -2048 = -4096 + 2048, and so on for each new bit.

## 1.7 Integrated Mini Project: Bitfield Inspector

**Result: PASS.**

| Component | Result |
|---|---|
| Notebook | Hex, binary, unsigned, signed, fields and rebuilt word for three words |
| RTL | masked = word AND mask; nonzero = OR of all masked bits |
| ISA | Low seven bits isolated with mask 0000007F: 33, 13, 13 (hexadecimal) |
| Verification | 208 notebook and RTL pairs, 0 mismatches, seed 20261229 (evidence/CH01/bitfield_crosscheck.csv) |

![Logic diagram of the Bitfield Inspector](evidence/CH01/captures/bitfield_diagram.png)

Deliberate defects, then repair:

{{csv evidence/CH01/defects.csv|defect,before,with_defect,repaired|exercise=Bitfield Inspector}}

![Mask-width defect: first failure with word and mask FFFFFFFF](evidence/CH01/waves/Bitfield Inspector_defect1.png)

**Engineering decision ADR-CH01-001:** words are stored as unsigned 32-bit patterns, and signed reading is applied only where needed. Status: proposed.

## 1.8 Common Misconceptions and Repairs

### 1.8.1 EduRV-32 Processor Progress

| Inherited | New | Still missing |
|---|---|---|
| Tools and PASS-FAIL-PASS method | Logic unit, mask unit, bit mask | Selection, decode, storage |

## 1.9 Engineering Confidence Check

OPEN. Answered by the participant: 4 of 17 Yes, 13 Not yet (CH01/confidence_check.md). Chapter 1 proves the listed functions in simulation, not timing or instruction execution.
