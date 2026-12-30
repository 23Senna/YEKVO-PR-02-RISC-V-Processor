# Chapter 5: Register File: Giving the Processor Named Places to Remember (PR-D1.05)

## 5.1 When Computation Needs Architectural State

### 5.1.2 Notice and Predict: Two Operands Need Two Read Paths

**Answer.**

| Observation | Needed |
|---|---|
| One ALU operation has two source operands | 2 read ports |
| One instruction gives at most one result | 1 write port |
| There are 32 registers | 5 address bits |
| x0 is always zero | Reads give 0 and writes are ignored |

## 5.2 The RV32I Architectural Register Contract

### 5.2.1 Detailed Architecture of the EduRV-32 Register File

![Logic diagram: register file connected to the ALU](evidence/CH05/captures/logic_diagram.png)

## 5.4 Same-Address Read/Write Behavior Must Be Explicit

### 5.4.1 Compact Hardware Design Specification for the Register File

| Rule | Value |
|---|---|
| Registers | 32 registers of 32 bits, two read ports, one write port |
| x0 | Always reads 0; writes are ignored |
| Write | Rising edge, only when we = 1 |
| Read | Combinational |
| Same address read and write | Old value before the edge, new value after |
| Reset | None; x1 to x31 are unknown until written |

All 12 requirements with their tests and assertions: requirements/hds/HDS-CH05.md.

## 5.6 A Self-Checking Register-File Testbench

### 5.6.1 Assertions and Invariants

| Assertion | Rule |
|---|---|
| a_x0_port1, a_x0_port2 | x0 reads 0 on both ports |
| a_same | Equal addresses give equal data |
| a_write | A written value is visible after the edge |
| a_hold | No write, no change |
| a_known | Controls and addresses are known values |

### 5.6.2 Functional Coverage Describes Verification-Space Visitation

{{csv evidence/CH05/regfile_coverage.csv}}

## 5.7 Defect Injection: Prove the Verification Can Fail

All six defects required by the book were injected in the complete register file.

{{csv evidence/CH05/defects.csv|defect,before,with_defect,repaired|exercise=RTL5-004}}

| Root-cause record | x0 as ordinary storage |
|---|---|
| Observed | x0 returned DEADBEEF |
| Expected | x0 returns 0 |
| Trigger | Write to address 0 |
| Violated requirements | HDS-RF-003, HDS-RF-004 |
| Repair | Suppress writes to address 0 and force zero on reads |
| Regression | Directed, random, assertion, defect and ALU runs: PASS |

### 5.7.1 The Register File as an Evidence-Backed IP Release Object

CH05/ip_manifest.md lists requirements, HDS, decisions, RTL, tests, assertions, model, hashes, defects, synthesis status and limits.

### 5.7.2 Integration with the Frozen Chapter 4 ALU

With x5 = 7 and x12 = 11, ADD gives rs1 = 7, rs2 = 11 and result 18. The ALU file CH04/rtl/edurv32_alu.sv was not changed.

## 5.8 A New Combinational Path Appears

Read address, register selection and ALU now form one combinational path, so their delays add. No timing tool was run.

### 5.8.1 Notebook Exercise Track

#### NB5-001: Architectural Register-State Model

**Result: PASS.** All 32 indices checked and 35 unit tests pass. x0 always reads 0 and is never stored. Reading x5 on both ports gives the same value.

#### NB5-002: Collision Timeline

**Result: PASS.**

| Cycle | Address | we | Old | Write data | Read before edge | Read after edge |
|---|---|---|---|---|---|---|
| 0 | x5 | 1 | 7 | 9 | 7 | 9 |
| 1 | x5 | 0 | 9 | 33 | 9 | 9 |
| 2 | x5 | 1 | 9 | 12 | 9 | 12 |

#### NB5-003: Random State Scoreboard

**Result: PASS.** Seed 20261229.

| Design | Result |
|---|---|
| Correct | No mismatch in 1,000 cycles |
| Write enable ignored | First mismatch at cycle 9, addresses x9 and x24: expected CCA39C3D, actual FAB9EE13 |

#### NB5-004: Mutation Explorer

**Result: PASS.**

| Defect | Smallest sequence | Expected | Broken |
|---|---|---|---|
| Writable x0 | Write 1 to x0, read x0 and x0 | 0, 0 | 1, 1 |
| Port 2 uses the port 1 address | Write 1 to x1, read x0 and x1 | 0, 1 | 0, 0 |

### 5.8.2 RTL Exercise Track

Command: `python3 common/scripts/run.py CH05`. Seed: 20261229.

![Chapter 5 regression](evidence/CH05/captures/regression.png)

#### RTL5-001: One-write, one-read state bank

**Result: PASS.** 128 checks of the write edge and write enable.

Deliberate defects, then repair:

{{csv evidence/CH05/defects.csv|defect,before,with_defect,repaired|exercise=RTL5-001}}

![Write enable ignored: a disabled write changes the register](evidence/CH05/waves/RTL5-001_defect1.png)

#### RTL5-002: Two-read-port register file

**Result: PASS.** All 1,024 address pairs, including equal addresses.

Deliberate defects, then repair:

{{csv evidence/CH05/defects.csv|defect,before,with_defect,repaired|exercise=RTL5-002}}

![Port 2 uses the port 1 address](evidence/CH05/waves/RTL5-002_defect1.png)

#### RTL5-003: Architectural x0 protection

**Result: PASS.** 82 checks.

| Test | Predicted | Observed |
|---|---|---|
| Write DEADBEEF to x0, read both ports | 0 and 0 | 0 and 0 |

Deliberate defects, then repair:

{{csv evidence/CH05/defects.csv|defect,before,with_defect,repaired|exercise=RTL5-003}}

![Writable x0: x0 is not zero](evidence/CH05/waves/RTL5-003_defect1.png)

#### RTL5-004: Complete Chapter 5 register file

**Result: PASS.** 43 directed and 1,000 random cycles against the model. The six defects are listed in 5.7. The first 60 cycles are in evidence/CH05/regfile_trace.csv.

| Test | Predicted | Observed |
|---|---|---|
| x5 = 7, write 9 while reading x5 | 7 before, 9 after | Same |
| Write disabled | Value kept | Same |
| Unknown read address | Unknown data, not zero | Same (Icarus only, four-state) |

![GTKWave capture, read and write trace: write, disabled write, write to x0 and same-address collision](evidence/CH05/captures/gtkwave_regfile.png)

![Wrong collision behaviour: the new value appears before the edge](evidence/CH05/waves/RTL5-004_defect1.png)

#### RTL5-005: Register-file/ALU integration slice

**Result: PASS.** 661 cycles with ADD, SUB, logic, shifts, comparisons, x0 and illegal codes.

Deliberate defects, then repair:

{{csv evidence/CH05/defects.csv|defect,before,with_defect,repaired|exercise=RTL5-005 Slice}}

![Port 2 uses the port 1 address in the slice](evidence/CH05/waves/RTL5-005 Slice_defect1.png)

## 5.9 ISA Exercise Track: From Register Names to Instruction Fields

#### ISA5-001: Source-Register Selection

**Result: PASS.**

| rs1 | rs2 | rs1 code | rs2 code |
|---|---|---|---|
| x1 | x2 | 00001 | 00010 |
| x5 | x12 | 00101 | 01100 |
| x0 | x31 | 00000 | 11111 |
| x10 | x10 | 01010 | 01010 |

#### ISA5-002: x0 as Source and Destination

**Result: PASS.** As a source, the register file already returns 0, so the ALU gets an ordinary operand and needs no special case. As a destination, x0 is defined as always zero: the register file ignores the write, so a later write-back to rd = x0 changes nothing visible.

#### ISA5-003: Manual Pre-Decode Trace

**Result: PASS.**

| Operation | rs1 | rs2 | rd | ALU code | Result |
|---|---|---|---|---|---|
| ADD | x5 (7) | x12 (11) | x7 | 0 | 18 |
| SUB | x7 (18) | x5 (7) | x8 | 1 | 11 |
| XOR | x8 (11) | x8 (11) | x9 | 4 | 0 |
| ADD | x5 (7) | x12 (11) | x0 | 0 | 18, x0 stays 0 |
| ADD | x0 (0) | x7 (18) | x6 | 0 | 18 |

#### ISA5-004: Bridge Observation

**Result: PASS.**

| Needed from the instruction word | Used for |
|---|---|
| rs1, 5 bits | Read address 1 |
| rs2, 5 bits | Read address 2 |
| rd, 5 bits | Future write address |
| Operation intent | 4-bit ALU code |

### 5.9.1 Integrated Mini Project: Verified Register-ALU Slice

**Result: PASS.** Initial values: x1 = 5, x2 = 3, x3 = FFFFFFFF, x4 = 80000000, x10 = 20 (hexadecimal), x11 = 4. The full trace is in evidence/CH05/slice_trace.csv.

| Operation | rs1 | rs2 | Result |
|---|---|---|---|
| ADD x5, x12 | 7 | 11 | 00000012 (18) |
| SUB x1, x2 | 5 | 3 | 00000002 |
| SUB x2, x1 | 3 | 5 | FFFFFFFE |
| AND, OR, XOR x1, x2 | 5 | 3 | 1, 7, 6 |
| SLL x1, x11 | 5 | 4 | 00000050 |
| SRL x4, x11 | 80000000 | 4 | 08000000 |
| SRA x4, x11 | 80000000 | 4 | F8000000 |
| SLT x3, x1 | FFFFFFFF | 5 | 1 |
| SLTU x3, x1 | FFFFFFFF | 5 | 0 |
| ADD x0, x1 | 0 | 5 | 5 |
| Illegal code A | 5 | 3 | 0, illegal = 1 |

Shifting by x10 (32) gives a shift of 0, because only five bits are used. Register-file defects also fail in the slice, and a clean copy reproduces the final PASS.

## 5.10 Engineering Decisions for the Register-File Baseline

- ADR-CH05-001: no reset for x1 to x31. Status: accepted.
- ADR-CH05-002: no bypass inside the register file; a later pipeline must handle this case. Status: accepted.

### 5.10.2 EduRV-32 Processor Progress

| Inherited | New | Still missing |
|---|---|---|
| ALU, unchanged | 32 registers with two read ports, connected to the ALU | Instruction decode, write-back |

## 5.11 Engineering Confidence Check

OPEN. Answered by the participant: 4 of 22 Yes, 18 Not yet (CH05/confidence_check.md). No timing, FPGA or memory-macro result is claimed.
