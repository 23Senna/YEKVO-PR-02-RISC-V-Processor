# Chapter 15: Data Hazards, Stalls, and Forwarding (PR-D4.15)

## 15.1 Opening Engineering Question: Which Value Does the Consumer Actually Own?

### 15.1.2 BIBC Steps 2-3: Stimulus and Observation - A RAW Producer/Consumer Pair

Predicted and committed before the run. Two instructions: the second one needs the result of the first one. Start values (decimal): x2 = 10, x3 = 7, x4 = 3, old x5 = 100.

| Instruction | Needs | Correct result | With the old x5 |
|---|---|---|---|
| add x5, x2, x3 | x2, x3 | 17 | 17 |
| sub x6, x5, x4 | new x5, x4 | 14 | 97 |

### 15.1.3 BIBC Step 4: Signature - Newest Correct Value or an Explicit Wait

The reader gets the newest correct value, or it waits. It never uses an old value.

## 15.2 BIBC Step 5: Functional Hypothesis - Dependency, Availability, and Priority

### 15.2.1 BIBC Step 6: Representation - Dependency and Availability Graph

When is a result ready, and where does the reader get it? Distance 1 means: the next instruction.

{{csv evidence/CH15/nb15_002_availability.csv}}

### 15.2.2 BIBC Step 7: Name the New Responsibilities

![Chapter 15 core. Thick boxes are new.](evidence/CH15/captures/logic_diagram.png)

### 15.2.3 Inherited Chapter 14 Contracts and the Deferred Responsibility Now Closed

HDS-PL-037 of Chapter 14 is now solved. A register may be read directly after its writer, and a load may follow directly after a store to the same word. Only the 5 slots after a change of the PC remain until Chapter 16.

| Record | Decision | Status |
|---|---|---|
| ADR-CH15-001 | Forwarding into EX, WB to ID, one stall for load-use | Accepted |
| ADR-CH15-002 | Store bytes are given to the next load | Accepted |

## 15.3 From Technical Specification to the Chapter 15 HDS-DH Family

### 15.3.3 Hardware Design Specification: HDS-DH-001-050

| Group | Rule | HDS-DH |
|---|---|---|
| Dependency | Only really read registers count; x0 and empty slots are no producers; the youngest older writer counts | 001 to 010 |
| Availability | A calculated result is ready after EX, a loaded value after MEM | 011 to 020 |
| Selection and stall | EX/MEM before MEM/WB; wait when the value is not ready | 021 to 030 |
| Special cases | x0, several writers, chains, store address and store data, reset | 031 to 040 |
| Evidence | Two models, boundary and random tests, defects | 041 to 050 |

All 50 requirements with tests and assertions: requirements/hds/HDS-CH15.md. Finding: the numbers in the book tables are shifted, as in Chapter 14, so the order of the sentences is used.

## 15.4 Selected HDS Architecture Realization View - HDS-DH-026

### 15.4.1 Forwarding Architecture for EX Operands

| Select | Source of the operand |
|---|---|
| 10 | EX/MEM: result of the instruction directly before |
| 01 | MEM/WB: result of the instruction before that one, or a loaded value |
| 00 | ID/EX: value that was read in ID |

### 15.4.2 Load-Use Hazard: When Forwarding Is Too Early

lw x5, 0(x10), then addi x6, x5, 1, then add x7, x5, x6.

{{csv evidence/CH15/nb15_004_stall.csv}}

In cycle 3 the value of lw does not exist yet. addi waits one cycle in ID and EX gets an empty slot.

![GTKWave: stall = 1 for one cycle, then the loaded value comes from MEM/WB](evidence/CH15/captures/gtkwave_load_use.png)

### 15.4.3 Store Address and Store Data Are Separate Dependency Problems

A store has two sources: rs1 makes the address and rs2 is the data. Each one is forwarded separately.

## 15.5 x0, Unused Source Fields, and False Hazards

x0 always stays 0, so an instruction that writes x0 is no producer. addi x6, x2, 4 contains the number 4 where rs2 would be, but it does not read x4. Both cases need no stall and no forwarding.

### 15.5.1 Youngest-Producer Priority: Why "Nearest Mux" Is Not the Rule

Two instructions write x5, the third one reads it: addi x5, x0, 1; addi x5, x0, 2; add x6, x5, x0. Both values are in the pipeline in cycle 5. The younger value 2 in EX/MEM is correct.

### 15.5.3 Independent Availability and Schedule Model

The results come from the step model of Chapter 11, which knows no forwarding. A second model knows only instruction numbers, classes and registers. It predicts stages, stalls and sources.

## 15.7 From Meaning to Evidence - One Complete Trace: RAW Forwarding

| Cycle | add x5, x2, x3 | sub x6, x5, x4 | Values |
|---|---|---|---|
| 1 | IF | - | |
| 2 | ID | IF | x2 = 10, x3 = 7 |
| 3 | EX | ID | 10 + 7 = 17; sub still reads the old x5 = 100 |
| 4 | MEM | EX | select = 10: 17 comes from EX/MEM, 17 - 3 = 14 |
| 5 | WB | MEM | x5 = 17 is written |
| 6 | - | WB | x6 = 14 is written |

![GTKWave: fa = 2 in the cycle in which sub is in EX](evidence/CH15/captures/gtkwave_golden.png)

### 15.7.1 Verification Architecture: Meaning, Availability, and DUT

| Check | Question |
|---|---|
| Schedule | Is the right instruction in each stage? |
| Source | Are stall and selected source correct? |
| Bundle | Do operands and fields belong to this instruction? |
| Invariant | Does an empty slot stay without effect? |
| Architecture | Are commits, registers and memory correct? |

### 15.7.2 Directed Verification Matrix

{{csv evidence/CH15/results.csv|exercise,check,result|exercise=RTL15-005*}}

**Result: PASS.** 484 programs combine 11 producers, 11 readers and 4 distances. 550 random programs use only a few registers, so most instructions depend on each other. All old programs of Chapters 11 and 14 run again without empty slots for data.

### 15.7.3 Assertions for Data-Hazard Invariants

Assertions were active in all Verilator runs: legal source, youngest producer, hold, one empty slot, one stall cycle, no lost or doubled instruction.

## 15.8 Coverage: Exercise Dependency Distance, Source, and Stall Cause

{{csv evidence/CH15/hazard_coverage.csv}}

### 15.8.1 Intentional Defect Campaign

{{csv evidence/CH15/defects.csv|exercise,defect,with_defect,repaired,verdict}}

### 15.8.2 First-Divergence Debugging for Dependency Failures

The first difference of all eleven defects was predicted before the first run. All eleven were correct in all checkers. Finding: the 484 programs of the matrix do not show defect 2, because they never have two writers of one register. Other programs were needed for it.

{{csv evidence/CH15/checker_matrix.csv|no,defect,first_difference,prediction}}

Defect 7 gives correct results but one useless stall. Only the source and schedule checks see it.

## 15.9 Performance Meaning: Stalls Are Correctness Mechanisms with a Cost

Clock cycles of the same programs. Chapter 14 needs empty slots for every dependency.

{{csv evidence/CH15/performance.csv}}

How often was each source used?

{{csv evidence/CH15/dependencies.csv}}

Cycles alone say nothing about speed, because no clock period was measured.

### 15.9.2 Integration Delta from Chapter 14

Synthesis: no latches, 9,120 cells before technology mapping (Chapter 14: 6,885). This number is not an area.

## 15.10 Tool and Reproducibility Record

Revision, commands, seed 20270101 and tool versions: evidence/CH15/regression.log. Programs: evidence/CH15/programs.

### 15.10.1 Exercise Tracks

#### NB15-001: Producer/Consumer Dependency Explorer

{{csv evidence/CH15/nb15_001_dependencies.csv}}

The load of x4 followed by addi x6, x2, 4 is not in the table: the number 4 is an immediate, not a register.

#### NB15-002: Availability and Forwarding Schedule Model

**Result: PASS.** The table is in 15.2.1. The source is the same for all 11 readers. Only the class of the producer and the distance matter.

#### NB15-003: Youngest-Producer Priority Search

![Screenshot: NB15-003](evidence/CH15/captures/nb15_003.png)

At least three instructions are needed to see a wrong priority: two writers and one reader.

#### NB15-004: Stall/Bubble Token Accounting

![Screenshot: NB15-004](evidence/CH15/captures/nb15_004.png)

One stall gives one empty slot and one more cycle. No instruction is lost or doubled.

#### HDS15-001: Reconstruct HDS-DH-026 from Meaning to Evidence

HDS-DH-026: the youngest legal older instruction with a ready value supplies the operand. If it is not ready, the reader waits.

![Architecture view of HDS-DH-026 for add x5 and sub x6](evidence/CH15/captures/hds_dh_026.png)

{{csv evidence/CH15/hds_dh_026.csv}}

![Screenshot: HDS15-001](evidence/CH15/captures/hds15_001.png)

The ALU is correct in both cases. The first error is the choice of the operand. All steps: CH15/selected_hds/HDS-DH-026.md.

#### RTL15-001: Source-Use-Aware Comparator

**Result: PASS.** All 16,384 combinations of the comparator and all 128 opcodes.

Deliberate defects: 15.8.1. Root cause of the first one: the check rd is not 0 is missing. Repair: x0 is never a producer.

![rs = rd = 0: match (m) is 1, expected (em) is 0](evidence/CH15/waves/RTL15-001_defect1.png)

#### RTL15-002: Dual-Stage Forwarding Priority Unit

**Result: PASS.** 10,240 cases: all combinations of valid, permitted, write and ready of both older instructions.

Deliberate defects: 15.8.1. Root cause of the first one: MEM/WB is checked before EX/MEM. Repair: the younger producer is checked first.

![Both producers match: select (sb) is 1, expected (eb) is 2](evidence/CH15/waves/RTL15-002_defect1.png)

#### RTL15-003: Load-Use Stall and Bubble Controller

**Result: PASS.** 4,000 cases with all flags.

Deliberate defects: 15.8.1. Root cause of the first one: the stall request is always 0. Repair: compare the load in EX with the sources in ID.

![A load is read by the next instruction: output (o) is 7, expected (e) is 8](evidence/CH15/waves/RTL15-003_defect1.png)

#### RTL15-004: Store Address and Store-Data Forwarding

**Result: PASS.** 4,000 cases for the bytes, then 185 programs with all store sizes, load sizes and byte positions.

Deliberate defects: 15.8.1. Root cause of the first one: the load takes the word from memory while the store is still being written. Repair: take the written bytes from the store.

![Load directly after a store: the word (q) is different from the expected word (e)](evidence/CH15/waves/RTL15-004_defect1.png)

#### RTL15-005: Integrated Hazard-Capable Five-Stage Core

**Result: PASS.** 38,537 commits, 63,580 cycles and 656 stalls are equal to the models. No difference.

Deliberate defects: 15.8.1. Root cause of the first one: the branch unit gets the value from ID/EX, not from the mux. Repair: all users in EX take the value after the mux.

![The branch uses the old x5 and takes the wrong next PC](evidence/CH15/waves/RTL15-005_defect1.png)

#### ISA15-001: Back-to-Back ALU Dependency

The table shows all five programs: where each operand came from, the result and the commit cycle. All values were written by hand before the run. "-" means register file or not read. Disassembly: evidence/CH15/isa15_disassembly.txt.

{{csv evidence/CH15/isa15_sources.csv}}

ISA15-001: three dependencies in a row need no stall.

#### ISA15-002: Two Producers, One Destination

Two instructions write x5. The reader gets 3 from the younger one, not 1.

#### ISA15-003: Load-Use Dependency

One stall. The loaded value then comes from MEM/WB. Schedule: 15.4.2.

#### ISA15-004: Dependent Store

Columns of a store: word address, strobe, write data. lw x7 reads word 84 while sb is still being written, so byte 2 comes from the store.

#### ISA15-005: Data-Correct Branch Operand, Control Hazard Deferred

Both branches get the new x5 = 0. With the old value 100 both decisions would be wrong. The instructions after a taken branch are still a problem of Chapter 16:

{{csv evidence/CH15/outside_profile.csv}}

## 15.11 Functional Evidence Package

| Required | Location |
|---|---|
| HDS, interfaces | requirements/hds/HDS-CH15.md, requirements/interfaces/CH15_interfaces.md |
| Selected HDS and golden trace | CH15/selected_hds/HDS-DH-026.md |
| Two models | CH11/model/step_model.py, CH15/model/availability.py |
| RTL, testbench, assertions | CH15/rtl, CH15/tb, CH15/sva |
| Programs | CH15/model/programs15.py, evidence/CH15/programs |
| Traces, coverage, defects | evidence/CH15, 15.8, 15.8.1 |

### 15.11.2 Capability Delta

| Before | After |
|---|---|
| Dependent instructions need up to 3 empty slots | No empty slot; only one stall when a load is read directly |

### 15.11.3 Engineering Confidence Check

OPEN. Answered by the participant: 4 of 13 Yes, 9 Not yet (CH15/confidence_check.md).

## 15.12 Chapter 15 Readiness Gate

| Requirement | Status |
|---|---|
| HDS-DH-001 to 050 linked to tests, HDS-PL-037 solved | PASS |
| HDS-DH-026 and the golden trace | PASS |
| Source use, x0, youngest producer, EX/MEM, MEM/WB | PASS |
| Load-use stall, hold, empty slot, store address and data | PASS |
| Both models, assertions, coverage, defects, regression of Chapter 14 | PASS |
| Limit of Chapter 16 written down | PASS |
| Explanation by the participant, review by a second person | OPEN |

### 15.12.1 Bridge to Chapter 16: Correct Data Can Still Belong to the Wrong Path

The value of an instruction can be correct although the instruction should not run at all. Chapter 16 removes such instructions.
