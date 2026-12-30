# Chapter 4: Arithmetic Logic Unit: Where Instructions Become Computation (PR-D1.04)

## 4.1 When Bits Must Become a Result

### 4.1.2 Notice and Predict: The Hidden Bit That Changes Everything

**Answer.**

| a | b | Sum | Carry out |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |

The result needs two bits: the sum is a XOR b and the carry is a AND b.

## 4.5 The Controlled ALU Operation Map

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

### 4.5.1 Detailed Architecture of the EduRV-32 ALU

![Logic diagram of the ALU: ADD and SUB share one adder](evidence/CH04/captures/logic_diagram.png)

## 4.6 Compact Hardware Design Specification for the ALU

| Item | Rule |
|---|---|
| Inputs | Two 32-bit operands and a 4-bit operation code |
| Carry | Adder carry out; for SUB, 1 means no borrow; 0 for other operations |
| Overflow | Signed overflow of ADD and SUB; 0 for other operations |
| Zero, negative | Taken from the final result |
| Illegal code | Result, carry and overflow 0; illegal = 1 |
| Timing | Combinational, no state |

Full HDS: requirements/hds/HDS-CH04.md.

### 4.6.2 Verification Plan: From Examples to Evidence

Predicted and committed before the run. 

| Case | Predicted and observed result | Carry | Overflow |
|---|---|---|---|
| FFFFFFFF + 1 | 00000000 | 1 | 0 |
| 7FFFFFFF + 1 | 80000000 | 0 | 1 |
| 80000000 - 1 | 7FFFFFFF | 1 | 1 |
| 0 - 1 | FFFFFFFF | 0 | 0 |

## 4.7 Assertions and Invariants

| Assertion | Rule |
|---|---|
| a_zero | zero = 1 only when the result is 0 |
| a_negative | negative equals result bit 31 |
| a_illegal | illegal = 1 only for codes A to F |
| a_safe | An illegal code gives result, carry and overflow 0 |
| a_nonarith | Carry and overflow are 0 except for ADD and SUB |
| a_compare01 | SLT and SLTU give only 0 or 1 |

### 4.7.1 Defect Injection: Prove the Verification Can Fail

All eight defects required by the book were injected in the complete ALU.

{{csv evidence/CH04/defects.csv|defect,before,with_defect,repaired|exercise=RTL4-005 ALU}}

## 4.8 Notebook Exercise Track

#### NB4-001: Width-Bounded Arithmetic

**Result: PASS.** Every input pair for addition and subtraction, widths 2 to 8.

| Width | Pairs | Carry | Borrow | Overflow, add | Overflow, subtract |
|---|---|---|---|---|---|
| 2 | 16 | 6 | 6 | 4 | 4 |
| 3 | 64 | 28 | 28 | 16 | 16 |
| 4 | 256 | 120 | 120 | 64 | 64 |
| 5 | 1024 | 496 | 496 | 256 | 256 |
| 6 | 4096 | 2016 | 2016 | 1024 | 1024 |
| 7 | 16384 | 8128 | 8128 | 4096 | 4096 |
| 8 | 65536 | 32640 | 32640 | 16384 | 16384 |

| Four bits | Integer result | Stored | Carry | Overflow |
|---|---|---|---|---|
| 15 + 1 | 16 | 0 | 1 | 0 |
| 7 + 1 | 8 | 8 | 0 | 1 |
| 0 - 1 | -1 | 15 | 0 | 0 |
| 8 - 1 | 7 | 7 | 1 | 1 |

#### NB4-002: Independent ALU Model

**Result: PASS.** The model CH04/model/alu_model.py covers ten operations and six illegal codes. All 21 unit tests pass.

#### NB4-003: Exhaustive Small-Width Adder

**Result: PASS.**

| Item | Correct chain | Carry into bit 2 cut |
|---|---|---|
| Mismatches in 256 pairs | 0 | 96 |
| First mismatch | - | a=1, b=3 |
| Error size | - | Always 4 too small |
| Active when | - | The low two bits of a and b add up to 4 or more |

#### NB4-004: Carry vs Overflow Visualization

**Result: PASS.**

| Carry | Overflow | Pairs of 256 | Example |
|---|---|---|---|
| 0 | 0 | 108 | 4 + 2 = 6 |
| 0 | 1 | 28 | 5 + 7 = 12, signed -4 |
| 1 | 0 | 84 | 12 + 6 = 2, signed -4 + 6 = 2 |
| 1 | 1 | 36 | 10 + 11 = 5, signed -6 + -5 = 5 |

Carry says that the unsigned result did not fit. Overflow says that the signed result did not fit. Each can be 1 without the other, so neither can replace the other.

### 4.8.1 RTL Exercise Track

Command: `python3 common/scripts/run.py CH04`. Seed: 20261229.

![Chapter 4 regression](evidence/CH04/captures/regression.png)

#### RTL4-001: One-bit full adder

**Result: PASS.** All 8 inputs checked.

Deliberate defects, then repair:

{{csv evidence/CH04/defects.csv|defect,before,with_defect,repaired|exercise=RTL4-001}}

![Carry ignores the incoming carry](evidence/CH04/waves/RTL4-001_defect1.png)

#### RTL4-002: Parameterized ripple adder

**Result: PASS.** 131,584 checks: every 4-bit and 8-bit pair with carry in 0 and 1.

Deliberate defects, then repair:

{{csv evidence/CH04/defects.csv|defect,before,with_defect,repaired|exercise=RTL4-002}}

![Carry chain cut into bit 2: first failure at a=1, b=3](evidence/CH04/waves/RTL4-002_defect1.png)

#### RTL4-003: Shared add/subtract unit

**Result: PASS.** 1,182 checks of ADD and SUB boundaries, carry, borrow and overflow.

Deliberate defects, then repair:

{{csv evidence/CH04/defects.csv|defect,before,with_defect,repaired|exercise=RTL4-003}}

![Subtract without +1: every difference is one too small](evidence/CH04/waves/RTL4-003_defect1.png)

#### RTL4-004: Shift/compare unit

**Result: PASS.** 1,675 checks of shift fill and signedness boundaries.

Deliberate defects, then repair:

{{csv evidence/CH04/defects.csv|defect,before,with_defect,repaired|exercise=RTL4-004}}

![SRA that fills with zero instead of the sign](evidence/CH04/waves/RTL4-004_defect1.png)

#### RTL4-005: Complete EduRV-32 ALU

**Result: PASS.** 5,360 model vectors: all boundary values, 200 seeded random pairs per operation code, and all illegal codes. Synthesis: 1,319 generic cells, 0 latches. The eight defects are listed in 4.7.1.

![Correct ALU: 1 + 7FFFFFFF gives 80000000 with overflow; er is the expected result](evidence/CH04/waves/RTL4-005 ALU_clean.png)

![ALU with a broken carry at bit 16: 1 + 7FFFFFFF gives 7FFF0000](evidence/CH04/waves/RTL4-005 ALU_defect1.png)

### 4.8.2 ISA Exercise Track: Connecting the ALU to RV32I

#### ISA4-001: Operation Mapping

**Result: PASS.** RV32I has no SUBI; ADDI with a negative immediate does the same work.

| Instruction | ALU | Operand B | Signedness matters | Useful status |
|---|---|---|---|---|
| ADD, ADDI | ADD | Register, immediate | Not for the result bits | Carry, overflow |
| SUB | SUB | Register | Not for the result bits | Zero, carry, overflow |
| AND, ANDI | AND | Register, immediate | No | Zero |
| OR, ORI | OR | Register, immediate | No | Zero |
| XOR, XORI | XOR | Register, immediate | No | Zero |
| SLL, SLLI | SLL | Register, 5-bit immediate | No | Negative |
| SRL, SRLI | SRL | Register, 5-bit immediate | No, zero fill | Negative |
| SRA, SRAI | SRA | Register, 5-bit immediate | Yes, sign fill | Negative |
| SLT, SLTI | SLT | Register, immediate | Yes | Zero |
| SLTU, SLTIU | SLTU | Register, immediate | Unsigned | Zero |

#### ISA4-002: SLT vs SLTU

**Result: PASS.**

| a | b | SLT | SLTU |
|---|---|---|---|
| FFFFFFFF | 00000001 | 1 | 0 |

SLT reads a as -1. SLTU reads a as 4294967295. The bits are the same; only the comparison rule changes.

#### ISA4-003: Shift Amount

**Result: PASS.** b = 12345621 ends in 00001 (bits [4:0]), so the shift amount is 1. The upper 27 bits are ignored.

| a | SLL | SRL | SRA |
|---|---|---|---|
| 80000001 | 00000002 | 40000000 | C0000000 |
| 0000000F | 0000001E | 00000007 | 00000007 |

#### ISA4-004: Short ALU Trace

**Result: PASS.**

| Step | A | B | Result | Zero | Negative | Carry | Overflow |
|---|---|---|---|---|---|---|---|
| ADD | 00000005 | 00000007 | 0000000C | 0 | 0 | 0 | 0 |
| SUB | 0000000C | 00000002 | 0000000A | 0 | 0 | 1 | 0 |
| XOR | 0000000A | FFFFFFFF | FFFFFFF5 | 0 | 1 | 0 | 0 |
| SLTU | FFFFFFF5 | 00000010 | 00000000 | 1 | 0 | 0 | 0 |

## 4.9 Integrated Mini Project: Verified ALU Release Candidate

| Deliverable | Status | Evidence |
|---|---|---|
| HDS | PASS | requirements/hds/HDS-CH04.md |
| Reference model | PASS | CH04/model/alu_model.py |
| RTL | PASS | CH04/rtl/edurv32_alu.sv |
| Directed suite, random suite, illegal suite | PASS | evidence/CH04/results.csv |
| Assertions | PASS | CH04/sva/alu_sva.sv |
| Defect campaign | PASS, 8 of 8 detected | evidence/CH04/defects.csv |
| Synthesis | PASS, no latch | evidence/CH04/results.csv |
| Evidence manifest | PASS | CH04/ip_manifest.md |
| Peer reproduction | PASS from a clean copy; second person OPEN | evidence/DAY1/clean_reproduction.log |

### 4.9.2 Engineering Decisions for the ALU Baseline

ADR-CH04-001: ADD and SUB share one inferred 33-bit adder. The physical adder is chosen by the synthesis tool, so the critical path is not controlled in RTL. Status: proposed.

## 4.10 Misconception Repair

### 4.10.1 EduRV-32 Processor Progress

| Inherited | New | Still missing |
|---|---|---|
| Combinational and sequential design rules | 32-bit ALU with ten operations and status flags | Register file, decode |

### 4.10.2 Engineering Confidence Check

OPEN. Answered by the participant: 4 of 23 Yes, 19 Not yet (CH04/confidence_check.md). 32-bit inputs cannot be tested exhaustively, and no timing, FPGA or ASIC result is claimed.
