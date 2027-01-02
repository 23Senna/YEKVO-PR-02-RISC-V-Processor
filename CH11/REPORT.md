# Chapter 11: Complete Single-Cycle EduRV-32 (PR-D3.11)

## 11.1 Opening Engineering Question: What Must a Utility Processor Actually Do?

### 11.1.2 BIBC Steps 2-3: Stimulus and Observation

Task: read a sample, add 1, store the result. Start: PC = 1000, x10 = 2000, x11 = 2004, memory word 2000 = 230. All three rows were predicted and observed in the core.

| PC | Instruction | Change |
|---|---|---|
| 1000 | lw x5, 0(x10) | x5 = 230 |
| 1004 | addi x5, x5, 1 | x5 = 231 |
| 1008 | sw x5, 0(x11) | word 2004 = 231, PC = 100C |

## 11.2 Big-Picture UtilitySoC View: Where Chapter 11 Sits

### 11.2.1 What "Complete" Means in Chapter 11

| Complete | Not included |
|---|---|
| All 37 instructions of the profile, one per clock cycle, fetched by the PC of the core itself | FENCE, ECALL, EBREAK, traps, CSR, cache, bus wait states, timing closure, ASIC |

## 11.3 Instruction-Fetch Contract

### 11.3.1 The Commit Boundary: What May Change at the Edge?

An accepted instruction may change the PC, one register and one memory word. Any other status keeps the PC, writes nothing and is reported. This is the policy of this project, not a trap.

### 11.3.2 Whole-Core Status Composition

| Final status | When | Commit |
|---|---|---|
| supported | Legal and aligned | PC and the allowed register or memory write |
| deferred | FENCE, ECALL, EBREAK, CSR | None |
| illegal | Unknown or malformed encoding, or an internal fault | None |
| access_misaligned | Legal load or store at a bad address | None |
| target_misaligned | Legal branch or jump to a bad address | None |

### 11.3.3 Current Chapter 11 Integration Architecture

![Logic diagram: the blocks of Chapters 4 to 10 and the two new composers](evidence/CH11/captures/logic_diagram.png)

## 11.4 Compact Hardware Design Specification

| Group | Rule | HDS-CORE |
|---|---|---|
| Fetch and decode | Address = PC; Chapters 6, 9 and 10 decode without changes | 001 to 009 |
| Memory and control flow | Address = rs1 + immediate; a load to x0 still reads; a store never writes rd | 010 to 016 |
| Status | Five values that exclude each other | 017 to 027 |
| Commit | One accept signal for PC, register and memory | 019 to 030 |
| Trace and checks | One row per instruction; compare the first difference | 031 to 040 |

All 40 requirements with their tests and assertions: requirements/hds/HDS-CH11.md.

### 11.4.3 The Independent Whole-Core Reference Model

CH11/model/step_model.py executes one instruction at a time from the ISA rules. It knows no module or selector. It agrees with the older Chapter 10 oracle, and with Spike for 60 random programs (5,395 instructions, 0 differences).

## 11.6 Verification Plan: Programs, Not Just Instructions

### 11.6.1 Directed Program A: Arithmetic State Propagation

Predicted and committed before the run. 

| PC | Instruction | Commit | Next PC |
|---|---|---|---|
| 00 | addi x1, x0, 5 | x1 = 5 | 04 |
| 04 | addi x2, x0, 7 | x2 = 7 | 08 |
| 08 | add x3, x1, x2 | x3 = C | 0C |
| 0C | sub x4, x3, x1 | x4 = 7 | 10 |
| 10 | xor x5, x4, x2 | x5 = 0 | 14 |

### 11.6.2 Directed Program B: Memory Round Trip

| PC | Instruction | Result |
|---|---|---|
| 0C | sw x2, 0(x1) | Bytes 40 to 43 = 44, 33, 22, 11 |
| 10 | lb x3, 0(x1) | x3 = 00000044 |
| 14 | lbu x4, 3(x1) | x4 = 00000011 |
| 18 | lh x5, 2(x1) | x5 = 00001122 |
| 1C | lw x6, 0(x1) | x6 = 11223344 |
| 20 | lw x0, 0(x1) | Memory is read, no register commit |

![GTKWave, Program B: the last load has mr = 1 and we = 0](evidence/CH11/captures/gtkwave_program_b.png)

### 11.6.3 Directed Program C: Branch and Jump History

PC history: 00, 04, 08, 04, 08, 04, 08, 0C, 14. The branch is taken twice and not taken once. x5 = 10. Address 10 is never executed, so x6 is not written. x7 = 7.

![GTKWave, Program C: ia follows the predicted PC history](evidence/CH11/captures/gtkwave_program_c.png)

## 11.7 Assertions: Whole-Core Safety Becomes Executable

| Assertion | Rule |
|---|---|
| a_status_onehot | Exactly one final status |
| a_supported_commits | Supported and accepted are the same |
| a_no_bad_rf_commit, a_no_bad_memory | Any other status writes nothing and makes no request |
| a_hold_pc, a_next_pc | The PC stays, or moves to the selected next PC |
| a_store_no_rf_commit, a_load_x0, a_load_reads | Store and load side effects |
| a_address, a_code3, a_fetch | Address sum, reserved code 3, fetch address = PC |
| a_reset | PC = 0 and no commit during reset |

### 11.7.1 Functional Coverage: Did the Whole Core Exercise Its Contracts?

Counted from the traces of the RTL. No hole.

{{csv evidence/CH11/core_coverage.csv}}

### 11.7.2 Mandatory Whole-Core Defect Injection

All twelve defects of the book were tested, plus one for reset. Program, PC and field of each first difference were predicted before the run, and all 13 were correct.

| Defect | First difference | HDS-CORE |
|---|---|---|
| Next PC is always PC + 4 | Program C, PC 08, next PC | 012, 020 |
| Register write without the accept gate | Misaligned load writes x3 | 022 |
| Store write without any gate | Misaligned store writes memory | 023 |
| Load uses write-back code 3 | Program B, PC 10, illegal | 009, 016 |
| Operand B not changed for a load or store | Program B, PC 0C, address 11223384 | 010 |
| Load to x0 cancels the read | Program B, PC 20, no read | 014 |
| Store writes a register | sw x3, 4(x1) writes x4 | 015, 030 |
| Misaligned target ignored | JAL to 0A is accepted | 025 |
| Misaligned store is accepted | Status supported | 023, 024 |
| Deferred instruction advances the PC | ECALL, next PC 08 | 017, 021 |
| Unknown opcode executes as ADD | Status supported | 018 |
| Trace reports the PC after the update | Program A, first row | 031 |
| Commit while reset is active | First value D instead of B | 003 |

Two single changes cannot be seen from outside, because a misaligned store is blocked by two guards: the alignment check and the accept gate. Removing one guard changed nothing in the test programs. Removing both was detected.

### 11.7.3 Root Cause: Find the First Broken Responsibility

| Field | Store writes a register |
|---|---|
| First different row | Misaligned-store program, PC 04, sw x3, 4(x1) |
| First different field | rd_we: expected 0, observed 1 |
| Root cause | Write enable was also set for stores. Immediate bits [4:0] = 4 were then used as rd. |
| Why Program B did not show it | Its store has offset 0, so the false rd is x0 |
| Repair and regression | Write enable only for loads and Chapter 9 writes. PASS |

### 11.7.4 The Single-Cycle Critical Path Is Now Visible

The longest path is a load: PC, instruction memory, decode, register file, ALU, data memory, load unit, write-back. No timing was measured.

## 11.8 Exercise Execution Standard

Command: `python3 common/scripts/run.py CH11`. Seed: 20270101.

![Chapter 11 regression](evidence/CH11/captures/regression.png)

### 11.8.2 Notebook Exercise Track

#### NB11-001: Architectural State-Step Table

**Result: PASS.** PC starts at 100, x1 = 40, x2 = 7, x4 = FFFFFFFF, memory word 40 = 80FF7F01. The expected values were written by hand.

{{csv evidence/CH11/nb11_001_state_steps.csv}}

#### NB11-002: First-Divergence Trace Comparator

**Result: PASS.** Equal traces give PASS. With defects in rows 4 and 7, only row 4 is reported. After repairing row 4, row 7 is reported. After both repairs: PASS. A trace that ends early is also reported.

#### NB11-003: Program-Level Reference Runner

**Result: PASS.** Programs A to C and the data task of 11.1.2 run in the reference model. Every intermediate value matches the predictions. Table: evidence/CH11/nb11_003_programs.csv.

#### NB11-004: Random Short-Program Generator

**Result: PASS.** 405 programs of 10 to 50 instructions. Every program ends at its last instruction; no unexpected stop. The five recorded seeds:

{{csv evidence/CH11/seed_manifest.csv}}

### 11.8.3 RTL Exercise Track

#### RTL11-001: Whole-Core Status Composer

**Result: PASS.** All 24 meaningful input combinations.

Deliberate defects, then repair:

{{csv evidence/CH11/defects.csv|defect,before,with_defect,repaired|exercise=RTL11-001}}

![A load stays deferred](evidence/CH11/waves/RTL11-001_defect1.png)

#### RTL11-002: Final Commit Composer

**Result: PASS.** All 128 control combinations with 1,024 data sets.

| Accepted | Load | rf_we from Chapter 9 | Register write | Value |
|---|---|---|---|---|
| 0 | any | any | 0 | - |
| 1 | 0 | 0 | 0 | - |
| 1 | 0 | 1 | 1 | Chapter 8 value |
| 1 | 1 | any | 1 | Load value |

Deliberate defects, then repair:

{{csv evidence/CH11/defects.csv|defect,before,with_defect,repaired|exercise=RTL11-002}}

![Register write without acceptance](evidence/CH11/waves/RTL11-002_defect1.png)

#### RTL11-003: Complete Core Structural Integration

**Result: PASS.** No lint warning, no latch, 6,284 cells. All RTL files of Chapters 4 to 10 have the same hash as in the Day 2 release (evidence/CH11/frozen_sources.csv). Smoke test: Program A and the data task at address 1000.

Deliberate defects, then repair:

{{csv evidence/CH11/defects.csv|defect,before,with_defect,repaired|exercise=RTL11-003}}

![The core fetches from address 0 instead of 1000](evidence/CH11/waves/RTL11-003_defect1.png)

#### RTL11-004: Program-Level Self-Checking Testbench

**Result: PASS.** The testbench drives only clock, reset and memories. Every trace row, all registers after every instruction and the final memory are compared.

| Programs | Trace rows | Result |
|---|---|---|
| A, B and C | 23 | PASS |
| Boundary values, backward jump, reset | 36 | PASS |
| Twelve stop cases | 49 | PASS |
| Five recorded seeds | 147 | PASS |
| 400 more random programs | 12,562 | PASS |

Deliberate defects, then repair:

{{csv evidence/CH11/defects.csv|exercise,defect,before,with_defect,repaired|exercise=RTL11-004*}}

![Program C: the branch does not redirect the PC](evidence/CH11/waves/RTL11-004_defect1.png)

#### RTL11-005: Integration Mutation Campaign

**Result: PASS.** Each defect is injected alone, then repaired. First differences: see 11.7.2.

{{csv evidence/CH11/defects.csv|defect,before,with_defect,repaired|exercise=RTL11-005}}

### 11.8.4 ISA Exercise Track

![Assembler and Spike cross-check of Programs A to C. Spike starts at 80000000 and its data is at 80010000.](evidence/CH11/captures/assembler_spike.png)

#### ISA11-001: Assemble and Trace an Arithmetic Dependency Chain

**Result: PASS.** All five predicted words equal the assembler output. Manual decode:

| Word | funct7 / immediate | rs2 | rs1 | funct3 | rd | Opcode | Meaning |
|---|---|---|---|---|---|---|---|
| 002081B3 | 0000000 | 2 | 1 | 000 | 3 | 33 | add x3, x1, x2 |
| 00500093 | 5 | - | 0 | 000 | 1 | 13 | addi x1, x0, 5 |

#### ISA11-002: Store-Then-Load Round Trip

**Result: PASS.** Values: see 11.6.2. Memory bytes 40 to 43 before: 00, 00, 00, 00. After: 44, 33, 22, 11, because the lowest byte is stored first. lw x0 still reads memory and writes no register.

#### ISA11-003: Branch Loop and JAL Link

**Result: PASS.** Offset of bne = -4, offset of jal = +8. Link x5 = 0C + 4 = 10. PC history: see 11.6.3.

#### ISA11-004: Deferred and Illegal Stop Signatures

**Result: PASS.** The test instruction is at PC 04. x3 = 55 and memory word 40 = CAFEF00D stay unchanged, and the PC stays 04 for two more cycles.

| Word | Instruction | Status |
|---|---|---|
| 00000073 | ecall | deferred |
| 00100073 | ebreak | deferred |
| 0FF0000F | fence | deferred |
| 022081B3 | mul x3, x1, x2, not in RV32I | illegal |
| 002081FF | Unknown opcode 7F | illegal |
| 0030B023 | Store with funct3 3 | illegal |

This is not a trap: no cause is saved and no handler runs.

#### ISA11-005: Misalignment as Runtime Evidence, Not Encoding Illegality

**Result: PASS.** The words are legal instructions. Only the run-time address is wrong, so the status is not illegal. No register, memory or PC change.

| Instruction | Address or target | Status |
|---|---|---|
| lw x3, 0(x1) | 42 | access_misaligned |
| sw x3, 1(x1) | 41 | access_misaligned |
| sh x3, 0(x1) | 41 | access_misaligned |
| jal x3, +6 | 0A | target_misaligned |
| jalr x3, 2(x1) | 42 | target_misaligned |
| beq x0, x0, +6 | 0A | target_misaligned |

## 11.9 Integrated Mini Project: Release the First Whole-Core Evidence Package

**Result: PASS.**

| Required | Location |
|---|---|
| Frozen sources | evidence/CH11/frozen_sources.csv |
| Architecture and HDS | 11.3.3 and requirements/hds/HDS-CH11.md |
| Reference model | CH11/model |
| Core and memory models | CH11/rtl, CH11/tb |
| Programs and machine words | evidence/CH11/programs |
| Reference and RTL traces | evidence/CH11, files trace_* |
| Assertions and coverage | 11.7, 11.7.1 |
| Defect detections, 13 in the campaign | 11.7.2 |
| Log and source hashes | evidence/CH11/regression.log, evidence/CH11/source_hashes.txt |
| Scope | Not done: FENCE, ECALL, EBREAK, traps, CSR, bus timing, ASIC closure |

### 11.9.2 Engineering Decisions for the Chapter 11 Baseline

| Record | Decision | Status |
|---|---|---|
| ADR-CH11-001 | The core stops at an unhandled status; memories answer in the same cycle | Accepted |
| ADR-CH11-002 | Nothing commits while reset is active. The book listing does not block this. | Accepted |
| ADR-CH11-003 | The Chapter 10 wrapper is not changed; its blocks are connected again in the new core | Accepted |

## 11.10 EduRV-32 Processor Progress

| Inherited | New | Still missing |
|---|---|---|
| All blocks of Chapters 4 to 10, unchanged | A complete core that fetches and runs its own program, with a trace | Multi-cycle (Chapter 13), pipeline (Chapter 14), traps |

### 11.10.2 Engineering Confidence Check

OPEN. Answered by the participant: 8 of 14 Yes, 6 Not yet (CH11/confidence_check.md).
