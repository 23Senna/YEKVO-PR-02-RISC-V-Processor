# Chapter 13: Multi-Cycle Processor (PR-D3.13)

## 13.1 Opening Engineering Question: Can Meaning Survive More Than One Clock?

### 13.1.2 BIBC Steps 2-3: Stimulus and Observation - Watch One Load Unfold

One load is followed through time: lw x5, 0(x10), with x10 = 2000 and memory word 2000 = 230.

Predicted and committed before the run. 

| Phase | New value at the end | x5, PC |
|---|---|---|
| F FETCH | instr_q, instr_pc_q | old |
| D DECODE | a_q = 2000, imm_q = 0 | old |
| X EXECUTE | exec_q = 2000 | old |
| M MEMORY | mdr_q = 230 | old |
| C COMMIT | - | x5 = 230, PC + 4 |

## 13.2 BIBC Step 6: Representation - From One Long Path to Micro-Operations

### 13.2.1 BIBC Step 7: Component and Architecture - Name the Responsibilities

| New part | Job |
|---|---|
| Phase controller | Says which phase is active now |
| Temporary registers | Keep the instruction, operands, result and memory word |
| Commit gate | Allows a register write, a store and a PC change only in COMMIT |

### 13.2.3 What Changes and What Does Not

| Same as Chapter 11 | Different |
|---|---|
| Result of every instruction, status rules, memory rules, all blocks of Chapters 4 to 11 | Number of clock cycles, temporary registers |

## 13.3 Instruction-Class Schedules

| Class | Phases | Cycles |
|---|---|---|
| Arithmetic, LUI, AUIPC, branch, JAL, JALR | F D X C | 4 |
| Load, store | F D X M C | 5 |
| Deferred, illegal | F D C | 3 |
| Misaligned load or store | F D X M C, no memory request | 5 |
| Misaligned target | F D X C, no redirect | 4 |

### 13.3.1 Current Chapter 13 Multi-Cycle Architecture

![Logic diagram. Thick boxes are new; the letter is the phase that loads the register.](evidence/CH13/captures/logic_diagram.png)

### 13.3.2 Controller FSM: Time Becomes an Explicit Design Object

![State diagram of the controller. The memory has no wait here, so the loop is tested only in the block test.](evidence/CH13/captures/fsm.png)

## 13.4 Loads and Stores Across Time

### 13.4.2 Deferred, Illegal, and Misaligned Behavior Across Phases

Deferred and illegal instructions go from DECODE directly to COMMIT. A misaligned address or target is known only after EXECUTE. In all four cases COMMIT reports the status, writes nothing and keeps the PC.

### 13.4.3 Reset and Microarchitectural State

Reset was applied in every phase: the core returns to FETCH, PC = 0, and no old instruction commits.

Finding: in book listing 13.3 an invalid state goes to COMMIT with its old data. An unfinished store could then write memory. Here the valid flag is cleared first, so COMMIT reports illegal and writes nothing. The book version was tested as a defect and detected.

| Record | Decision | Status |
|---|---|---|
| ADR-CH13-001 | Five phases; every effect happens in COMMIT | Accepted |
| ADR-CH13-002 | An invalid state is reported as illegal and cannot commit | Accepted |

## 13.5 Hardware Design Specification: Multi-Cycle Core Contract

| Group | Rule | HDS-MC |
|---|---|---|
| Architecture | Same result as the instruction rules; temporary registers are not architectural state | 001 to 010 |
| Phases | Work of each phase and the cycle counts | 011 to 020 |
| Commit | Register, store and PC change only in COMMIT | 021 to 030 |
| Instruction classes and reset | Loads, stores, branches, unhandled status, reset | 031 to 040 |
| Evidence | Two comparisons, invalid state, defects, coverage | 041 to 050 |

All 50 requirements with tests and assertions: requirements/hds/HDS-CH13.md. Finding: some numbers in the book tables are shifted, so they were numbered in the order of the sentences.

## 13.6 Bounded RTL: Temporary-State Bank

### 13.6.3 Verification Architecture: Two Comparisons, Not One

Comparison 1: every commit against the Chapter 11 reference model, which knows no phases. Comparison 2: every clock cycle against the schedule model, which knows no results. The commits were also compared with the saved traces of the single-cycle core.

{{csv evidence/CH13/equivalence.csv}}

Total: 12,916 commits equal to the reference model, 12,876 of them also equal to the single-cycle core. 0 differences.

## 13.7 Boundary Verification: Where Timing and Meaning Meet

### 13.7.2 Assertions: Protect the Temporal Contract

| Assertion | Rule |
|---|---|
| a_commit_only | No register write, store or PC change outside COMMIT |
| a_status | Status is 0 outside COMMIT and exactly one value in COMMIT |
| a_hold_mdr | The memory data register changes only for an accepted load |
| a_next_pc | The new PC is the selected next address |
| a_unhandled | Any other status has no effect |

Complete list: CH13/sva. All assertions PASS.

### 13.7.3 Coverage: Did We Exercise the Temporal Space?

Counted from the traces of the RTL. No hole.

{{csv evidence/CH13/core_coverage.csv}}

### 13.7.4 Intentional Defect Campaign

The twelve defects of the book, plus the book listing for an invalid state (number 13). The first difference of each was predicted before the run. All 13 predictions were correct.

| No | Defect | First difference: expected, observed |
|---|---|---|
| 1 | PC changes in FETCH | Program A, D, PC: 0, 4 |
| 2 | Register write in EXECUTE | Program A, X, write: 0, 1 |
| 3 | Store writes in MEMORY | Program B, M, store: 0, 1 |
| 4 | Instruction register always enabled | Program A, X, instr_q: 500093, FFAFFF6C |
| 5 | Operand B not captured | Program A, X, b_q: 7, 0 |
| 6 | EXECUTE result not captured | Program A, C, exec_q: 5, 0 |
| 7 | Load is not a memory class | Program B, load, phase: 3, 4 |
| 8 | Memory register captures every cycle | Program A, D, mdr_q: 0, BAD0BAD0 |
| 9 | Branch redirects in EXECUTE | Program C, C, PC: 8, 4 |
| 10 | Deferred instruction advances the PC | ecall, C, next PC: 4, 8 |
| 11 | Memory class goes to COMMIT | Program B, store, phase: 3, 4 |
| 12 | Invalid state goes to FETCH without report | Phase: 4, 0 |
| 13 | Invalid state may commit (book listing) | Status: illegal, supported |

Defects 4 and 8 can give correct commits. The commit comparison alone does not see them; the cycle comparison does.

## 13.8 First-Divergence Debugging in a Multi-Cycle Core

### 13.8.1 Root Cause, Repair, and Regression

| Field | Defect 9: branch redirects in EXECUTE |
|---|---|
| First different cycle | Program C, first bne, COMMIT |
| First different field | PC: expected 8, observed 4 |
| Root cause | The PC input used the branch result one phase too early |
| Repair and regression | Only the commit gate changes the PC. PASS |

### 13.8.2 Cycle Count, CPI, and What We May Conclude

{{csv evidence/CH13/cycle_counts.csv}}

CPI is the average number of cycles for one instruction. These numbers say nothing about speed: no clock period was measured.

## 13.9 Integration Delta from Chapter 11

### 13.9.2 Tool and Reproducibility Record

Commands: `run.py CH13`, then `nb.py CH13` (common/scripts). Seed: 20270101.

![Chapter 13 regression](evidence/CH13/captures/regression.png)

### 13.9.3 Exercise Tracks

#### NB13-001: Temporal State Explorer

**Result: PASS.** Each temporary register was damaged in the model after its own phase. If the final result changes, the value is needed.

{{csv evidence/CH13/nb13_001_lifetimes.csv|class,instruction,needed,not_needed}}

![Time in which each register of a load is needed](evidence/CH13/captures/nb13_001_lifetimes.png)

#### NB13-002: Architectural Equivalence Oracle

**Result: PASS.** Model with phases against model without phases: 3,195 instructions and 13,255 cycles, all commits equal. A wrong memory word gives 231 instead of 230 and is found; after repair the results are equal again.

#### NB13-003: Cycle Count and CPI Explorer

**Result: PASS.** "equal_at" is the clock period, compared with single-cycle, at which both cores need the same time. The three ratio columns are assumptions, not measurements.

{{csv evidence/CH13/nb13_003_cpi.csv|mix,source,memory_percent,cpi,equal_at}}

![Time ratio for three instruction mixes. Below 1.0 multi-cycle needs less time.](evidence/CH13/captures/nb13_003_tradeoff.png)

#### NB13-004: Mutation Signature Search

**Result: PASS.** 13 of 13 first differences equal the prediction (table in 13.7.4).

![Defect 1: the PC is already 4 in DECODE](evidence/CH13/waves/NB13-004_defect1.png)

#### RTL13-001: Phase Controller FSM

**Result: PASS.** All 8 state codes with all 8 input combinations, and a random run of 3,000 cycles with memory waits.

Deliberate defects, then repair:

{{csv evidence/CH13/defects.csv|exercise,defect,before,with_defect,repaired|exercise=RTL13-001*}}

![A store skips MEMORY](evidence/CH13/waves/RTL13-001_defect1.png)

#### RTL13-002: Instruction and Operand Holding Registers

**Result: PASS.** Instruction, PC, operands and immediate change only with their own enable. 1,200 random cycles.

Deliberate defects, then repair:

{{csv evidence/CH13/defects.csv|defect,before,with_defect,repaired|exercise=RTL13-002}}

![The instruction register loads without its enable](evidence/CH13/waves/RTL13-002_defect1.png)

#### RTL13-003: Execute and Memory Temporary Registers

**Result: PASS.** The result, the redirect flag and the memory word keep their value until COMMIT.

Deliberate defects, then repair:

{{csv evidence/CH13/defects.csv|defect,before,with_defect,repaired|exercise=RTL13-003}}

![The result register never loads](evidence/CH13/waves/RTL13-003_defect1.png)

#### RTL13-004: Commit Gate and Side-Effect Control

**Result: PASS.** All 16 input combinations. An effect needs COMMIT and an accepted instruction.

Deliberate defects, then repair:

{{csv evidence/CH13/defects.csv|defect,before,with_defect,repaired|exercise=RTL13-004}}

![Register write without COMMIT](evidence/CH13/waves/RTL13-004_defect1.png)

#### RTL13-005: Integrated Multi-Cycle EduRV-32 Slice

**Result: PASS.** No lint warning, no latch, 7,961 cells. The instruction input is correct only in FETCH and the memory data only during a read, so an old or early value would be seen.

Deliberate defects, then repair:

{{csv evidence/CH13/defects.csv|exercise,defect,before,with_defect,repaired|exercise=RTL13-005*}}

![Program B: the load uses the memory input instead of its register](evidence/CH13/captures/load_defect.png)

#### ISA13-001: Same ADD, Different Timing

**Result: PASS.** add x3, x1, x2 = 002081B3, with 15 + 27 = 3C. Single-cycle writes x3 in cycle 1, multi-cycle in cycle 4. Value and next PC are the same.

![Both cores in one run: sc is single-cycle, mc is multi-cycle](evidence/CH13/captures/gtkwave_two_cores.png)

#### ISA13-002: Load Temporal Trace

**Result: PASS.** x10 = 40, memory word 40 = 80FF7F01, word 44 = 0000C0DE.

| Word | Instruction | exec_q | mdr_q | Register |
|---|---|---|---|---|
| 00350083 | lb x1, 3(x10) | 43 | 80FF7F01 | FFFFFF80 |
| 00354103 | lbu x2, 3(x10) | 43 | 80FF7F01 | 00000080 |
| 00251183 | lh x3, 2(x10) | 42 | 80FF7F01 | FFFF80FF |
| 00255203 | lhu x4, 2(x10) | 42 | 80FF7F01 | 000080FF |
| 00052283 | lw x5, 0(x10) | 40 | 80FF7F01 | 80FF7F01 |
| 00150303 | lb x6, 1(x10) | 41 | 80FF7F01 | 0000007F |
| 00452003 | lw x0, 4(x10) | 44 | 0000C0DE | no write |

![GTKWave: the read is in phase 3, the register write in phase 4](evidence/CH13/captures/gtkwave_load.png)

#### ISA13-003: Store Commit Boundary

**Result: PASS.** x10 = 40, x11 = A1B2C3D4. The write signal is active only in COMMIT.

| Word | Instruction | Strobe | Write data |
|---|---|---|---|
| 00B500A3 | sb x11, 1(x10) | 0010 | 0000D400 |
| 00B501A3 | sb x11, 3(x10) | 1000 | D4000000 |
| 00B51123 | sh x11, 2(x10) | 1100 | C3D40000 |
| 00B52223 | sw x11, 4(x10) | 1111 | A1B2C3D4 |
| 00B52123 | sw x11, 2(x10) | 0000 | access_misaligned, no write |

![GTKWave: sw at 44 writes in phase 4; the misaligned sw at 42 does not write](evidence/CH13/captures/gtkwave_store.png)

#### ISA13-004: Branch Redirect at Commit

**Result: PASS.** The target is ready after EXECUTE, but the PC changes only after COMMIT.

| PC | Word | Instruction | exec_q | PC after COMMIT |
|---|---|---|---|---|
| 00 | 00208463 | beq x1, x2, +8 | 08 | 08 |
| 08 | 00209463 | bne x1, x2, +8 | 0C | 0C |
| 0C | 00208363 | beq x1, x2, +6 | 12 | 0C, target_misaligned |

![GTKWave: exec_q = 8 in phase 4, and ia = 8 one cycle later](evidence/CH13/captures/gtkwave_branch.png)

#### ISA13-005: Deferred and Illegal Hold Behavior

**Result: PASS.** Phases F D C. Registers and memory stay the same, and the PC stays 0 when the instruction runs a second time.

| Word | Instruction | Status |
|---|---|---|
| 00000073 | ecall | deferred |
| 022081B3 | mul x3, x1, x2, not in RV32I | illegal |

## 13.10 Misconception Repair

### 13.10.1 Functional Evidence Package

| Required | Location |
|---|---|
| Architecture, HDS, interfaces | requirements/hds/HDS-CH13.md, requirements/interfaces/CH13_interfaces.md |
| Two models | CH13/model |
| RTL and testbench | CH13/rtl, CH13/tb |
| State and commit traces | evidence/CH13, files path_* and trace_* |
| Assertions, coverage, defects | 13.7.2, 13.7.3, 13.7.4 |
| Scope | Not done: wait states in the core, traps, timing, area and power |

### 13.10.4 Engineering Confidence Check

OPEN. Answered by the participant: 6 of 14 Yes, 8 Not yet (CH13/confidence_check.md).
