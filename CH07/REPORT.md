# Chapter 7: Program Counter and Control Flow (PR-D2.07)

## 7.1 A Decoder That Still Cannot Run a Program

### 7.1.2 Notice and Predict: The PC Is State, Not a Label

Predicted and committed before the run. 

| Case | Prediction | Observed |
|---|---|---|
| PC 0x100, no redirect | 0x104 | Same |
| PC 0xFFFFFFFC, no redirect | 0x00000000 | Same |
| BEQ, PC 0x100, 7 and 7, offset -8 | Taken, 0xF8 | Same |
| BEQ, PC 0x100, 7 and 8, offset -8 | Not taken, 0x104 | Same |
| BLT and BLTU with FFFFFFFF and 1 | BLT taken, BLTU not taken | Same |
| JAL, PC 0x200, offset 0x20 | Target 0x220, link 0x204 | Same |
| JALR, PC 0x300, rs1 0x1001, offset 4 | Target 0x1004, link 0x304 | Same |

The processor must remember one thing to fetch the next instruction: the current address. That is why the PC is a register.

## 7.3 JALR: The Target Comes from a Register

### 7.3.3 Current Component Architecture

![Logic diagram: PC, comparator, target adder and next-PC selection](evidence/CH07/captures/logic_diagram.png)

## 7.4 Controlled Chapter 7 Interfaces

### 7.4.1 Compact Hardware Design Specification

| Block | Rule |
|---|---|
| PC | 32 bits, asynchronous active-low reset to 0, updated at the rising clock edge |
| Branch comparator | Six relations; BLT and BGE signed, BLTU and BGEU unsigned; funct3 010 and 011 illegal |
| Next address | PC + 4 unless one legal request redirects. Branch and JAL: PC + immediate. JALR: rs1 + immediate with bit 0 cleared |
| Link | Always PC + 4 |
| Safety | Two classes at once are illegal. A target that is not a multiple of 4 is reported. |

All requirements with their tests and assertions: requirements/hds/HDS-CH07.md.

### 7.4.2 Independent Python Control-Flow Model

The target oracle (CH07/model/control_flow_model.py) works with whole numbers and does not share code with the RTL. Its 16 unit tests pass. It was also compared with Spike, a RISC-V simulator: 2,931 instructions with 816 jumps and branches, 0 differences.

## 7.6 Verification Plan: Prove the Transition, Not Just the Arithmetic

### 7.6.3 Assertions and Invariants

| Rule checked in every run | File |
|---|---|
| The PC is 0 during reset and takes the next address at the clock edge | CH07/sva/pc_sva.sv |
| Link equals PC + 4; a JALR target has bit 0 = 0; overlapping classes are illegal; an illegal request never redirects | CH07/sva/control_flow_sva.sv |
| An illegal or misaligned transition keeps the PC | CH07/sva/slice_sva.sv |

One assertion first gave a false alarm: a short reset between two clock edges was not visible to it. The assertion now follows the asynchronous reset. The RTL was correct and did not change.

## 7.7 Functional Coverage Thinking

{{csv evidence/CH07/control_flow_coverage.csv}}

### 7.7.1 Defect Injection: Make the Processor Go to the Wrong Place

All nine defects required by the book were injected and detected.

| Required defect | Detected in |
|---|---|
| PC + 8; branch base PC + 4; B immediate shifted again; branch decision inverted | RTL7-005 |
| BLT as unsigned | RTL7-002, RTL7-005 |
| JALR bit 0 kept; link equals target; misalignment not reported | RTL7-003, RTL7-005 |
| More than one class accepted | RTL7-003 |

### 7.7.2 A Representative Root-Cause Record

| Field | Branch goes to the wrong address |
|---|---|
| Observed | beq at 0x0C goes to 0x18 |
| Expected | 0x14 |
| Trigger | Any taken branch with an offset |
| Root cause | The target used PC + 4 as its base |
| Repair | Use the current PC |
| Regression | PASS |

## 7.8 Walk a Small Program-Order Trace

Every address below was predicted before the run, and every one matched. Registers: x5 = 3, x6 = 3, x7 = 4, x10 = FFFFFFFF, x11 = 1, x12 = 0x44.

| PC | Instruction | Next PC | Reason |
|---|---|---|---|
| 0x00, 0x04, 0x08 | addi, addi, add | 0x04, 0x08, 0x0C | PC + 4 |
| 0x0C | beq x5, x6, +8 | 0x14 | Taken forward |
| 0x14 | beq x5, x7, +8 | 0x18 | Not taken |
| 0x18 | jal x1, +24 | 0x30 | Jump, link 0x1C |
| 0x30 | blt x10, x11, +8 | 0x38 | Taken, -1 is less than 1 |
| 0x38 | bne x5, x7, -28 | 0x1C | Taken backward |
| 0x1C | bltu x10, x11, +8 | 0x20 | Not taken, unsigned |
| 0x20 | bge x11, x10, +8 | 0x28 | Taken |
| 0x28 | jalr x0, 1(x12) | 0x44 | 0x45 with bit 0 cleared |
| 0x44 | bgeu x10, x11, +8 | 0x4C | Taken |
| 0x4C | jal x0, +6 | 0x4C | Candidate 0x52 is misaligned, so the PC stays |

![GTKWave: PC trace with taken branches, jumps and the misaligned target](evidence/CH07/captures/gtkwave_pc_trace.png)

## 7.9 Exercise Execution Standard: From PC Meaning to Evidence

### 7.9.2 Notebook Exercise Track

#### NB7-001: PC Transition Explorer

**Result: PASS.** Nine transitions (evidence/CH07/nb7_001_transitions.csv).

{{csv evidence/CH07/nb7_001_transitions.csv}}

#### NB7-002: Branch Signedness Matrix

**Result: PASS.** 25 operand pairs, six relations. In 12 pairs the signed and unsigned answers differ. Examples:

| rs1 | rs2 | BLT | BLTU | BGE | BGEU |
|---|---|---|---|---|---|
| FFFFFFFF | 00000001 | 1 | 0 | 0 | 1 |
| 00000001 | FFFFFFFF | 0 | 1 | 1 | 0 |
| 80000000 | 7FFFFFFF | 1 | 0 | 0 | 1 |
| 00000001 | 00000001 | 0 | 0 | 1 | 1 |

#### NB7-003: Control-Flow Oracle

**Result: PASS.** Nine directed cases, including three illegal ones that continue at PC + 4 without a redirect. 16 unit tests pass.

#### NB7-004: Mutation Signature Search

**Result: PASS.** The smallest input that shows each defect:

| Defect | Input | Correct | Broken | Repaired |
|---|---|---|---|---|
| BLT as unsigned | blt, FFFFFFFF, 00000000, +8 | 00000008 | 00000004 | PASS |
| Base PC + 4 | beq, 00000000, 00000000, +8 | 00000008 | 0000000C | PASS |
| Link equals target | beq, 00000000, 00000000, +8 | 00000004 | 00000008 | PASS |
| JALR bit 0 kept | jalr, 00000000, +1 | 00000000 | 00000001 | PASS |

### 7.9.3 RTL Exercise Track

Command: `python3 common/scripts/run.py CH07`. Seed: 20261231.

![Chapter 7 regression](evidence/CH07/captures/regression.png)

#### RTL7-001: Program Counter State

**Result: PASS.** 604 checks over 300 cycles, including reset between clock edges.

Deliberate defects, then repair:

{{csv evidence/CH07/defects.csv|defect,before,with_defect,repaired|exercise=RTL7-001}}

![Reset made synchronous: the PC is unknown before the first clock edge](evidence/CH07/waves/RTL7-001_defect1.png)

#### RTL7-002: Branch Comparator

**Result: PASS.** 2,512 comparisons: a full table of boundary values for all eight funct3 codes (evidence/CH07/branch_table.csv) and seeded random values.

Deliberate defects, then repair:

{{csv evidence/CH07/defects.csv|defect,before,with_defect,repaired|exercise=RTL7-002}}

![BLT compared as unsigned](evidence/CH07/waves/RTL7-002_defect1.png)

#### RTL7-003: Target and Next-PC Control

**Result: PASS.** 4,178 decisions compared with the oracle, 12,534 checks.

Deliberate defects, then repair:

{{csv evidence/CH07/defects.csv|defect,before,with_defect,repaired|exercise=RTL7-003}}

![JALR bit 0 not cleared: 0x1005 instead of 0x1004](evidence/CH07/waves/RTL7-003_defect1.png)

#### RTL7-004: Chapter 6 + Register File + Control-Flow Integration

**Result: PASS.** 2,217 cycles, including 1,500 random instructions. The Chapter 5 and 6 files are unchanged.

Deliberate defects, then repair:

{{csv evidence/CH07/defects.csv|defect,before,with_defect,repaired|exercise=RTL7-004}}

![Branch uses the I immediate](evidence/CH07/waves/RTL7-004_defect1.png)

#### RTL7-005: PC Trace Regression and Mutations

**Result: PASS.** The program of 7.8 runs on the RTL. Each defect appears first at the address that was predicted.

Deliberate defects, then repair:

{{csv evidence/CH07/defects.csv|defect,before,with_defect,repaired|exercise=RTL7-005}}

![Branch base is PC + 4: 0x18 instead of 0x14](evidence/CH07/waves/RTL7-005_defect1.png)

## 7.10 ISA Exercise Track: Follow the Address

The six machine words were predicted before the assembler was used, and the assembler gives the same words.

![Assembler and Spike cross-check](evidence/CH07/captures/assembler_spike.png)

#### ISA7-001: Backward Loop Branch

**Result: PASS.** bne x5, x6, -8 at PC 0x108, word FE629CE3.

| Condition | Next PC |
|---|---|
| x5 = 1, x6 = 0 | 0x100, the loop repeats |
| x5 = x6 | 0x10C, the loop ends |

#### ISA7-002: BLT versus BLTU

**Result: PASS.** x10 = FFFFFFFF, x11 = 1, offset +16, PC 0x100.

| Instruction | Word | x10 is read as | Next PC |
|---|---|---|---|
| blt x10, x11, +16 | 00B54863 | -1 | 0x110, taken |
| bltu x10, x11, +16 | 00B56863 | 4,294,967,295 | 0x104, not taken |

#### ISA7-003: JAL Link

**Result: PASS.** jal x1, +32 at PC 0x200, word 020000EF: target 0x220, link 0x204. The link is the address after the jump, not the target.

#### ISA7-004: JALR Return-Like Case

**Result: PASS.** jalr x0, 4(x1) with x1 = 0x1001, word 00408067: sum 0x1005, target 0x1004. rd = x0, so no link is kept.

#### ISA7-005: Misaligned Redirect Evidence Is Not Trap Commit

**Result: PASS.** jal x0, +6 at PC 0x4C, word 0060006F: candidate 0x52 is not a multiple of 4. The slice only reports it and keeps the PC. No trap register exists yet. Spike, which has traps, raises an address-misaligned exception for the same case.

### 7.10.1 Integrated Mini Project: Verified Control-Flow Explorer

**Result: PASS.** Trace: evidence/CH07/program_order_trace.csv, shown in 7.8.

| Required scenario | Address | Status |
|---|---|---|
| Three ordinary instructions | 0x00, 0x04, 0x08 | PASS |
| BEQ taken, and BEQ not taken with the same offset | 0x0C, 0x14 | PASS |
| Backward BNE | 0x38 | PASS |
| BLT and BLTU give different answers | 0x30, 0x1C | PASS |
| JAL target and link | 0x18 | PASS |
| JALR clears bit 0 | 0x28 | PASS |
| Misaligned target reported, no trap claimed | 0x4C | PASS |
| At least three defects fail and recover | Eight in RTL7-005 | PASS |

### 7.10.3 Engineering Decisions for the Control-Flow Baseline

| Record | Decision | Status |
|---|---|---|
| ADR-CH07-001 | An illegal or misaligned transition keeps the PC | Accepted |
| ADR-CH07-002 | One target adder for branch, JAL and JALR | Accepted |

## 7.11 Misconception Repair

### 7.11.2 EduRV-32 Processor Progress

| Inherited | New | Still missing |
|---|---|---|
| ALU, register file and decoder, unchanged | PC, branch comparator, next-address selection | Operand selection, write-back, control unit, memory |

### 7.11.3 Engineering Confidence Check

OPEN. Answered by the participant: 7 of 20 Yes, 13 Not yet (CH07/confidence_check.md).
