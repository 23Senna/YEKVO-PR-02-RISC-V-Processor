# Chapter 8: Single-Cycle Datapath (PR-D2.08)

## 8.1 The Components Exist, but the Processor Still Has No Road Network

### 8.1.2 Notice and Predict: One ALU, Several Possible Sources

Predicted and committed before the run. Every row was observed as predicted.

| Instruction | ALU input A | ALU input B | Value for rd | Write rd |
|---|---|---|---|---|
| ADD | rs1 | rs2 | ALU result | Yes |
| ADDI | rs1 | Immediate | ALU result | Yes |
| LUI | Not used | Not used | Immediate | Yes |
| AUIPC | PC | Immediate | ALU result | Yes |
| JAL, JALR | Not used | Not used | PC + 4 | Yes |
| BEQ | Not used | Not used | None | No |

## 8.2 Current Component Architecture

![Datapath diagram: three selectors connect the Chapter 4 to 7 blocks](evidence/CH08/captures/logic_diagram.png)

Signal ownership: each signal has one driver.

| Signal | Driven by | Used by |
|---|---|---|
| rs1, rs2, rd | Field extractor (Chapter 6) | Register file |
| Immediate | Immediate generator (Chapter 6) | ALU-B selector, write-back selector, control flow |
| rs1 and rs2 data | Register file (Chapter 5) | ALU selectors, branch comparator |
| PC, next PC | Control flow (Chapter 7) | ALU-A selector, link |
| ALU result | ALU (Chapter 4) | Write-back selector |
| Value for rd | Write-back selector (Chapter 8) | Register file |
| Selector codes, ALU code, write enable | Testbench now, control unit in Chapter 9 | Selectors, ALU, register file |

### 8.2.2 The Datapath Route Table Comes Before the Control Unit

| Selector | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| ALU-A (2 bits) | rs1 | PC | Illegal | Illegal |
| ALU-B (1 bit) | rs2 | Immediate | - | - |
| Write-back (2 bits) | ALU result | PC + 4 | Immediate | Illegal |

## 8.3 The Same-Cycle rd=rs1 Case Reveals Why Chapter 5 Was Specified Carefully

### 8.3.1 A Compact Hardware Design Specification for the Datapath

| Rule | Meaning |
|---|---|
| Routes | Each selector code connects exactly one source |
| Illegal code | The output is 0, illegal = 1, and nothing is written |
| Timing | Sources are read before the clock edge, rd changes after it |
| x0 | Always 0 |

All requirements with their tests and assertions: requirements/hds/HDS-CH08.md.

### 8.3.3 Independent Executable Datapath Oracle

CH08/model/datapath_oracle.py looks up each route in a table. Its 11 unit tests pass. A random program of 1,645 instructions gives the same registers and addresses as Spike.

## 8.4 Datapath Selector RTL

### 8.4.2 Engineering Decision: Should Illegal Datapath Control Be Allowed to Write?

No. A wrong selector code must not change a register. The value 0 stays visible for debugging (ADR-CH08-001).

### 8.4.3 Directed Route Experiments

{{csv evidence/CH08/route_trace.csv|route,alu_a,alu_b,alu_result,write_back,illegal,rd,rd_after_edge}}

## 8.5 Alias Experiments: rd Equals a Source

add x5, x5, x6 with 7 and 3 reads the old 7 and writes 10 after the edge. The result is the same when rd = rs2. For rd = x0 the ALU gives a result, but x0 stays 0.

### 8.5.2 Assertions: Make the Routes Executable

| Rule checked in every run | File |
|---|---|
| Each selector gives its selected source, and 0 for an illegal code | CH08/sva/select_sva.sv |
| Illegal control never commits a register write | CH08/sva/datapath_sva.sv |
| An instruction that is not accepted keeps the PC and the registers | CH08/sva/slice_sva.sv |

### 8.5.3 Functional Coverage: Did We Visit the Routes?

{{csv evidence/CH08/route_coverage.csv}}

## 8.6 Mandatory Defect Injection: Prove the Datapath Can Fail

All ten defects required by the book were injected and detected.

| Required defect | Detected in |
|---|---|
| rs1 and PC swapped | RTL8-001, RTL8-005 |
| ALU-B always rs2; ALU-B always immediate | RTL8-002, RTL8-005 |
| Write-back always ALU; link is PC; immediate write-back uses rs2 | RTL8-005 |
| Write-back code 3 accepted | RTL8-003, RTL8-005 |
| Illegal control writes rd; new value reaches rs1 too early; x0 result bypassed | RTL8-004, RTL8-005 |

In the first run, the illegal-write defect was not visible in RTL8-005, because the slice blocks the write a second time. The defect is now placed in the guard of the slice, and it is detected.

### 8.6.1 Root Cause Should Name the Broken Route

| Field | Wrong value from LUI |
|---|---|
| Observed | x10 gets rs2 data |
| Expected | 0x12345000 |
| Trigger | lui x10, 0x12345 |
| Root cause | Write-back code 2 was connected to rs2 data |
| Repair | Connect code 2 to the immediate |
| Regression | PASS |

### 8.6.2 Integrated Mini Project: Controlled One-Cycle Execution Slice

**Result: PASS.** Cycle trace: evidence/CH08/controlled_slice_trace.csv. One row is one clock cycle.

| Step | PC | ALU inputs | Value for rd | After the edge |
|---|---|---|---|---|
| 1. add x7, x5, x12 | 0C | 7, B | 12 | x7 = 12, PC = 10 |
| 2. addi x8, x7, 4 | 10 | 12, 4 | 16 | x8 = 16, PC = 14 |
| 3. auipc x9, 0x12 | 14 | 14, 12000 | 12014 | x9 = 12014, PC = 18 |
| 4. lui x10, 0x12345 | 18 | - | 12345000 | x10 = 12345000, PC = 1C |
| 5. jal x1, +8 | 1C | - | 20 | x1 = 20, PC = 24 |
| 6. add x5, x5, x6 | 24 | 7, 3 | A | x5 = A, PC = 28 |
| 7. add x0, x5, x6 | 28 | A, 3 | D | x0 = 0, PC = 2C |
| 8. write-back code 3 | 2C | A, 3 | 0 | x7 = 12 and PC = 2C, nothing changes |

Values are hexadecimal.

![GTKWave: steps 1 to 8 of the controlled slice](evidence/CH08/captures/gtkwave_slice.png)

## 8.8 Tools and Learning Links

### 8.8.1 Notebook Exercise Track

#### NB8-001: Route Table Explorer

**Result: PASS.** 32 selector combinations, 12 legal and 20 illegal (evidence/CH08/nb8_001_route_table.csv). ALU-B has only one selector bit, so it has no illegal code.

#### NB8-002: Independent Datapath Oracle

**Result: PASS.** 10,000 random transactions, 0 mismatches. A wrong expectation (link = PC) gives FAIL, and the repaired one (PC + 4) gives PASS.

#### NB8-003: Alias-State Experiment

**Result: PASS.**

{{csv evidence/CH08/nb8_003_alias.csv}}

#### NB8-004: Single-Cycle Delay Budget

**Result: PASS.** All delays are hypothetical teaching numbers in ns, not measured timing.

| Route | Delay | Total |
|---|---|---|
| OP, OP-IMM | RF 0.8 + MUX 0.2 + ALU 1.5 + WB 0.2 + setup 0.3 | 3.0 |
| AUIPC | MUX 0.2 + ALU 1.5 + WB 0.2 + setup 0.3 | 2.2 |
| Link | PC + 4 0.5 + WB 0.2 + setup 0.3 | 1.0 |
| LUI | WB 0.2 + setup 0.3 | 0.5 |

The slowest route sets the clock period: 3.0. Changing each part by 25 percent:

{{csv evidence/CH08/nb8_004_delay_budget.csv}}

The ALU changes the period most. PC + 4 does not change it, because it is not on the slowest route.

### 8.8.2 RTL Exercise Track

Command: `python3 common/scripts/run.py CH08`. Seed: 20261231.

![Chapter 8 regression](evidence/CH08/captures/regression.png)

#### RTL8-001: ALU-A Selector

**Result: PASS.** 1,204 selections, all four codes.

Deliberate defects, then repair:

{{csv evidence/CH08/defects.csv|defect,before,with_defect,repaired|exercise=RTL8-001}}

![rs1 and PC swapped](evidence/CH08/waves/RTL8-001_defect1.png)

#### RTL8-002: ALU-B Selector

**Result: PASS.** 2,002 selections.

Deliberate defects, then repair:

{{csv evidence/CH08/defects.csv|defect,before,with_defect,repaired|exercise=RTL8-002}}

![ALU-B always uses rs2](evidence/CH08/waves/RTL8-002_defect1.png)

#### RTL8-003: Writeback Selector

**Result: PASS.** 1,204 selections, all four codes.

Deliberate defects, then repair:

{{csv evidence/CH08/defects.csv|defect,before,with_defect,repaired|exercise=RTL8-003}}

![The link route returns the ALU result](evidence/CH08/waves/RTL8-003_defect1.png)

#### RTL8-004: RF/ALU Datapath Integration

**Result: PASS.** 10,055 transactions, 10,000 of them random, 90,527 checks.

Deliberate defects, then repair:

{{csv evidence/CH08/defects.csv|defect,before,with_defect,repaired|exercise=RTL8-004}}

![ALU-B gets rs2 while the immediate is selected](evidence/CH08/waves/RTL8-004_defect1.png)

#### RTL8-005: Controlled One-Cycle Slice

**Result: PASS.** 4,076 instructions, 4,000 of them random, 56,843 checks.

Deliberate defects, then repair:

{{csv evidence/CH08/defects.csv|defect,before,with_defect,repaired|exercise=RTL8-005}}

![rs1 and PC swapped in the slice](evidence/CH08/waves/RTL8-005_defect1.png)

### 8.8.3 ISA Exercise Track: Translate Meaning into Routes

![Assembler and Spike cross-check](evidence/CH08/captures/assembler_spike.png)

#### ISA8-001: ADD vs ADDI

**Result: PASS.** x5 = 7, x12 = 11. Only the ALU-B source is different.

| Instruction | Word | ALU input B | x7 |
|---|---|---|---|
| add x7, x5, x12 | 00C283B3 | rs2 data, 11 | 18 |
| addi x7, x5, 12 | 00C28393 | Immediate, 12 | 19 |

#### ISA8-002: LUI vs AUIPC

**Result: PASS.** PC = 0x100. Both use the U immediate 0x12345000.

| Instruction | Word | Route | x10 |
|---|---|---|---|
| lui x10, 0x12345 | 12345537 | Immediate straight to rd | 12345000 |
| auipc x10, 0x12345 | 12345517 | PC + immediate through the ALU | 12345100 |

#### ISA8-003: JAL Link vs Target

**Result: PASS.** jal x1, +32 at PC 0x200: x1 = 0x204 and next PC = 0x220. Two different values in one cycle, so they need two paths.

#### ISA8-004: Branch Has No rd Writeback

**Result: PASS.** beq x5, x12, +16, word 00C28863. Bits [11:7] hold 16, but they belong to the immediate. No register changes, taken or not.

#### ISA8-005: Load/Store Boundary

**Result: PASS.** lw x10, 12(x5) and sw x12, 16(x5) need the address x5 + immediate, which this ALU can calculate. Chapter 8 cannot finish them. Missing: memory request, access size, byte enables, extension, alignment rule and a write-back source for memory data.

## 8.9 AI Companion: Ask for Routes, Not a Surprise Processor

### 8.9.1 Engineering Decisions for the Chapter 8 Baseline

| Record | Decision | Status |
|---|---|---|
| ADR-CH08-001 | Illegal control never writes a register | Accepted |
| ADR-CH08-002 | One instruction changes the PC and rd together, or changes nothing | Accepted |

## 8.10 Functional Evidence Package

### 8.10.1 EduRV-32 Processor Progress

| Inherited | New | Still missing |
|---|---|---|
| ALU, register file, decoder and PC, unchanged | Three selectors and a complete one-cycle route | Control unit, memory |

### 8.10.2 Engineering Confidence Check

OPEN. Answered by the participant: 9 of 22 Yes, 13 Not yet (CH08/confidence_check.md).
