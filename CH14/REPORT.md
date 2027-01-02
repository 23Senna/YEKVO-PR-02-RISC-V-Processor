# Chapter 14: Five-Stage Pipeline (PR-D3.14)

## 14.1 Opening Engineering Question: Can Instructions Overlap Without Changing Meaning?

### 14.1.3 BIBC Step 4: Signature - Occupancy Overlap with Ordered Commit

Predicted and committed before the run.  Three instructions that do not depend on each other.

| Cycle | IF | ID | EX | MEM | WB |
|---|---|---|---|---|---|
| 1 | I0 | - | - | - | - |
| 2 | I1 | I0 | - | - | - |
| 3 | I2 | I1 | I0 | - | - |
| 4 | - | I2 | I1 | I0 | - |
| 5 | - | - | I2 | I1 | I0 |
| 6 | - | - | - | I2 | I1 |
| 7 | - | - | - | - | I2 |

The work overlaps, but the commits stay in order: cycles 5, 6 and 7.

## 14.2 BIBC Step 6: Representation - From Sequential Phases to a Space-Time Diagram

### 14.2.1 BIBC Step 7: Name the Five Responsibilities

| Stage | Work |
|---|---|
| IF | Read the instruction at the PC |
| ID | Decode, make the immediate, read registers |
| EX | Calculate the result, address and next PC |
| MEM | Read memory for a load, prepare a store, make the final status |
| WB | Commit: write the register or memory |

### 14.2.3 What Changes and What Does Not

| Same as Chapters 11 and 13 | Different |
|---|---|
| Result of every instruction, status rules, memory rules, blocks of Chapters 4 to 11 | Up to five instructions at the same time, four pipeline registers, a separate read and write port of the data memory |

### 14.2.4 The Chapter 14 Hazard-Free Acceptance Profile

This pipeline cannot yet handle dependencies. The test environment keeps these distances by giving empty slots.

| Case | Smallest distance in fetch slots | Solved in |
|---|---|---|
| Register written, then read | 4 | Chapter 15 |
| Store, then load of the same word | 2 | Chapter 15 |
| After a taken branch, a jump or an unhandled instruction | 5 | Chapter 16 |

## 14.3 Pipeline Registers as Controlled Interfaces

### 14.3.1 Current Chapter 14 Five-Stage Architecture

![Stage diagram. Thick boxes are new.](evidence/CH14/captures/logic_diagram.png)

| Boundary | Content | Bit |
|---|---|---|
| IF/ID | valid, PC, instruction | 65 |
| ID/EX | operands, immediate, rd, control, status | 193 |
| EX/MEM | result, store data, next PC, rd, control, status | 179 |
| MEM/WB | final value, rd, prepared store, next PC, final status | 209 |
| Total | | 646 |

This is the first estimate of the added state. PC and instruction are in every boundary. All fields and their users: requirements/interfaces/CH14_interfaces.md.

| Record | Decision | Status |
|---|---|---|
| ADR-CH14-001 | Hazard-free profile with empty slots from outside; another next PC is written at commit | Accepted |
| ADR-CH14-002 | Load in MEM, store in WB, data memory with a read port and a write port | Accepted |

## 14.4 The MEM Stage: Memory Behavior with Token Ownership

A load reads in MEM. A store is only prepared in MEM and is written in WB. Both can happen in the same cycle, so one memory port is not enough.

### 14.4.3 Latency, Initiation Interval, Throughput, and CPI

{{csv evidence/CH14/nb14_001_cycles.csv}}

Each instruction still needs 5 cycles (latency). In the steady state one instruction commits per cycle (throughput).

### 14.4.4 Reset and Pipeline Validity

**Result: PASS.** Reset was given in the middle of a cycle with 0 to 4 instructions after IF. All stages became empty, nothing old committed, and the first new commit came in cycle 5.

## 14.5 Illegal, Deferred, and Misaligned Tokens in a Pipeline

The status moves with its instruction and is used in WB. There the instruction gives its status, writes nothing, and the PC goes back to its own address.

### 14.5.3 Four HDS-to-IP Mapping Patterns

| Pattern | Example in this project |
|---|---|
| One HDS, one block | HDS-PL-016: pipeline register |
| One HDS, several blocks | HDS-PL-026: decoder, pipeline registers, ALU, load unit, commit gate, register file |
| Several HDS, one block | HDS-PL-005, 006, 008 and 025: commit gate |
| HDS for the whole core | HDS-PL-031: reset |

## 14.6 Hardware Design Specification: HDS-PL-001-050

| Group | Rule | HDS-PL |
|---|---|---|
| Architecture and order | Same results, commits in order | 001 to 010 |
| Stage boundaries | All fields of one instruction move together; an empty slot has valid = 0 | 011 to 020 |
| Stages and commit | Only WB changes registers and memory | 021 to 030 |
| Reset, status, limits | Reset empties the pipeline; hazards belong to Chapters 15 and 16 | 031 to 040 |
| Evidence | Two models, boundary and random tests, defects | 041 to 050 |

All 50 requirements with tests and assertions: requirements/hds/HDS-CH14.md. Finding: some numbers in the book tables are shifted, so they were numbered in the order of the sentences.

### 14.6.1 Selected HDS Architecture Realization View - HDS-PL-026

HDS-PL-026: the register number and the data of a write belong to the same committed instruction.

| Owner | Part |
|---|---|
| Identity | Decoder, rd in ID/EX, EX/MEM and MEM/WB |
| Value | ALU, load unit, value in EX/MEM and MEM/WB |
| Authority | valid, status, commit gate |
| State | Register file |

### 14.6.3 Independent Architectural Model: Keep ISA Meaning Sequential

The architectural model is the step model of Chapter 11. It runs one instruction at a time and knows no cycles.

### 14.6.4 Independent Cycle-Schedule Model: Predict Occupancy Separately

The schedule model moves only instruction numbers from stage to stage. It knows no values.

## 14.7 Bounded RTL: A Generic Pipeline Register

### 14.7.4 From Meaning to Evidence - One Complete Trace: ADDI x5,x2,7

addi x5, x2, 7 at PC 1000, with x2 = 10.

| Cycle | Stage | Values |
|---|---|---|
| 1 | IF | PC = 1000, word = 00710293 |
| 2 | ID | rd = 5, x2 = 10, immediate = 7 |
| 3 | EX | 10 + 7 = 17, rd = 5 |
| 4 | MEM | data = 17, rd = 5, status supported |
| 5 | WB | valid = 1, x5 = 17 (hexadecimal 11) |

![GTKWave: x5, x9 and x12 are written in three cycles in a row](evidence/CH14/captures/gtkwave_golden.png)

## 14.8 Verification Architecture: Architectural Oracle + Schedule Oracle + DUT

Four separate checks run in every program test.

| Check | Question |
|---|---|
| Schedule | Is the right stage full or empty in this cycle? |
| Bundle | Do all fields of a stage belong to the expected instruction? |
| Invariant | Does an empty slot stay without effect? |
| Architecture | Are the commits, registers and memory equal to the step model? |

### 14.8.2 Boundary Verification: Fill, Drain, Bubble, Reset, and Status

{{csv evidence/CH14/results.csv|exercise,check,result|exercise=RTL14-005*}}

The testbench puts a legal instruction on the memory input of every empty slot, so a missing valid check would be seen.

### 14.8.3 Random and Model-Based Hazard-Free Program Comparison

**Result: PASS.** 200 random programs without empty slots (6,034 instructions), 100 with random empty slots (2,843) and the 400 programs of Chapter 11 (12,562). With all other programs: 21,905 commits equal to the step model and 41,568 cycles equal to the schedule model, 0 differences.

### 14.8.4 Assertions: Protect the Pipeline Contract Every Cycle

**Result: PASS.** Assertions were active in all Verilator runs of CH14. Three of them describe the distance limits of 14.2.4. They are switched off only for the programs of ISA14-004 and ISA14-005.

After the first run one of them was corrected: it counted an illegal instruction as a reader, although such an instruction reads nothing.

## 14.9 Coverage: Did We Exercise the Pipeline Space?

{{csv evidence/CH14/core_coverage.csv}}

### 14.9.1 Intentional Defect Campaign

{{csv evidence/CH14/defects.csv|exercise,defect,with_defect,repaired,verdict}}

### 14.9.4 What Chapter 14 May and May Not Claim About Performance

The same programs on three cores, in clock cycles. All commits are equal.

{{csv evidence/CH14/three_cores.csv}}

The pipeline needs fewer cycles than the multi-cycle core when the instructions are independent. Program C has many jumps and needs the most empty slots. Cycles alone say nothing about speed, because no clock period was measured.

## 14.10 Production Relevance - UtilityCore-RV32 / UtilitySoC-RV32

### 14.10.2 Integration Delta from Chapter 13

Synthesis: no latches, 6,885 cells before technology mapping. This number is not an area.

## 14.11 Exercise Tracks

#### NB14-001: Pipeline Space-Time Explorer

**Result: PASS.** Cycles = instructions + 4, when there are no empty slots. The table is in 14.4.3.

![Screenshot: NB14-001](evidence/CH14/captures/nb14_001.png)

Empty slots change the distance between commits, not the order and not the meaning.

#### NB14-002: Architectural Trace versus Cycle Trace

**Result: PASS.** Ten instructions: 10 architectural steps, 14 clock cycles.

{{csv evidence/CH14/nb14_002_traces.csv}}

In cycle 7 five instructions are in the pipeline, but only the first three have reached WB.

#### NB14-003: Hazard-Free Program Generator

**Result: PASS.** 1,000 generated programs have no violation. Five programs with a violation were rejected.

{{csv evidence/CH14/profile_rejections.csv}}

![Screenshot: NB14-003](evidence/CH14/captures/nb14_003.png)

#### NB14-004: Pipeline Mutation Signature Search

**Result: PASS.** The first difference of all ten defects was predicted before the first run. The first checker, program, cycle and field were correct for all ten.

{{csv evidence/CH14/checker_matrix.csv|no,defect,first_difference,prediction}}

Two predictions were incomplete. Defect 5: the commit records stay correct, but the register comparison sees that an empty slot changed x31. Defect 8: the wrong target also makes the next fetch address wrong.

The commit check sees all ten defects, but the other checks see defects 2, 4, 5 and 11 earlier and show the stage where the error starts.

#### HDS14-001: Reconstruct HDS-PL-026 from Meaning to Evidence

![Architecture view of HDS-PL-026 for addi x5, x2, 7](evidence/CH14/captures/hds_pl_026.png)

{{csv evidence/CH14/hds_pl_026.csv}}

Finding: for this defect the book gives x12 in Chapter 14 and x9 in Appendix D. It depends on the source of the wrong number: the ID/EX register holds 9 and the decoder holds 12. Both were tested. The value 17 stays correct in both. All steps: CH14/selected_hds/HDS-PL-026.md.

![Screenshot: HDS14-001](evidence/CH14/captures/hds14_001.png)

#### RTL14-001: Valid-Payload Pipeline Register

**Result: PASS.** 3,000 random cycles against the reference.

Deliberate defects: 14.9.1. Root cause of the first one: valid loads without checking enable, so valid and payload separate. Repair: one enable for both.

![valid (vo) changes while en = 0; the payload (po) does not](evidence/CH14/waves/RTL14-001_defect1.png)

![GTKWave: en = 0 keeps valid and payload together](evidence/CH14/captures/gtkwave_register.png)

#### RTL14-002: IF/ID and ID/EX Bundle Boundaries

**Result: PASS.** 2,000 cycles in which neighboring instructions always have different fields.

Deliberate defects: 14.9.1. Root cause of the first one: the PC of ID/EX comes from the input of IF/ID, not from its output. Repair: every field comes from IF/ID. Use of every field and review notes: requirements/interfaces/CH14_interfaces.md.

![ID/EX holds instruction 1 with the PC of instruction 4](evidence/CH14/waves/RTL14-002_defect1.png)

#### RTL14-003: EX/MEM and MEM/WB Boundaries

**Result: PASS.** The same 2,000 cycles for EX/MEM and MEM/WB.

Deliberate defects: 14.9.1. Root cause of the first one: rd of MEM/WB comes from the instruction behind it. The data is still correct, but it goes to the wrong register. Repair: rd comes from EX/MEM.

![MEM/WB holds instruction 1 with the rd of instruction 4](evidence/CH14/waves/RTL14-003_defect1.png)

#### RTL14-004: Controlled WB/COMMIT Gate

**Result: PASS.** All 4,096 combinations. Only a valid instruction without an error status may write.

Deliberate defects: 14.9.1. Root cause of the first one: the register write does not check valid. Repair: valid is part of every write enable.

![An empty slot writes: output (o) is 2, expected (e) is 0](evidence/CH14/waves/RTL14-004_defect1.png)

#### RTL14-005: Integrated Hazard-Free Five-Stage Slice

**Result: PASS.** Single instructions, short streams, all programs of Chapter 11, and random programs up to 49 instructions. Results: 14.8.2, 14.8.3 and 14.9. Not included: forwarding, stall, flush, memory with wait states.

Deliberate defects: 14.9.1. Root cause of the first one: the store data of EX/MEM comes from the instruction behind it. Repair: it comes from ID/EX.

![Cycle 4, MEM: store data is 5, expected 7](evidence/CH14/waves/RTL14-005_defect1.png)

#### ISA14-001: Independent Arithmetic Stream

**Result: PASS.** x20 = 64, x21 = 7, x22 = 80000000, x23 = 12345678, x24 = 0F0F00FF. Disassembly of all ISA14 programs: evidence/CH14/isa14_disassembly.txt.

| Word | Instruction | Result | Commit cycle |
|---|---|---|---|
| 00B00093 | addi x1, x0, 11 | 0000000B | 5 |
| 015A0133 | add x2, x20, x21 | 0000006B | 6 |
| 417B01B3 | sub x3, x22, x23 | 6DCBA988 | 7 |
| FFFC4213 | xori x4, x24, -1 | F0F0FF00 | 8 |
| 004A1293 | slli x5, x20, 4 | 00000640 | 9 |
| 016AB333 | sltu x6, x21, x22 | 00000001 | 10 |
| 123453B7 | lui x7, 0x12345 | 12345000 | 11 |
| 018BF433 | and x8, x23, x24 | 02040078 | 12 |
| 018A64B3 | or x9, x20, x24 | 0F0F00FF | 13 |
| 00001517 | auipc x10, 0x1 | 00001024 | 14 |

![GTKWave: one commit per cycle after the pipeline is full](evidence/CH14/captures/gtkwave_arithmetic.png)

#### ISA14-002: Independent Load and ALU Stream

**Result: PASS.** x10 = 80, memory word 80 = 80FF7F01, word 84 = 9ABC80DE.

| Word | Instruction | Address | Result | Commit cycle |
|---|---|---|---|---|
| 00052083 | lw x1, 0(x10) | 80 | 80FF7F01 | 5 |
| 001A0113 | addi x2, x20, 1 | - | 00000065 | 6 |
| 00550183 | lb x3, 5(x10) | 85 | FFFFFF80 | 7 |
| 015A4233 | xor x4, x20, x21 | - | 00000063 | 8 |
| 00655283 | lhu x5, 6(x10) | 86 | 00009ABC | 9 |
| 01408333 | add x6, x1, x20 | - | 80FF7F65 | 10 |
| 415183B3 | sub x7, x3, x21 | - | FFFFFF79 | 11 |
| 00052003 | lw x0, 0(x10) | 80 | no write | 12 |
| 01428433 | add x8, x5, x20 | - | 00009B20 | 13 |

The loaded registers are read 5, 4 and 4 instructions later, so the distance of 4 is kept.

#### ISA14-003: Independent Store Stream

**Result: PASS.** x10 = 80, x11 = A1B2C3D4, x12 = 11223344, x13 = 55667788, x14 = 99AABBCC.

| Word | Instruction | Word address | Strobe | Write data | Commit cycle |
|---|---|---|---|---|---|
| 00B50023 | sb x11, 0(x10) | 80 | 0001 | 000000D4 | 5 |
| 00C500A3 | sb x12, 1(x10) | 80 | 0010 | 00004400 | 6 |
| 00D50323 | sb x13, 6(x10) | 84 | 0100 | 00880000 | 7 |
| 00E51423 | sh x14, 8(x10) | 88 | 0011 | 0000BBCC | 8 |
| 00B51723 | sh x11, 14(x10) | 8C | 1100 | C3D40000 | 9 |
| 00C52823 | sw x12, 16(x10) | 90 | 1111 | 11223344 | 10 |
| FED52E23 | sw x13, -4(x10) | 7C | 1111 | 55667788 | 11 |

Deliberate defects: 14.9.1.

#### ISA14-004: Profile Violation - Deliberate RAW Dependency

**Result: PASS.** The check rejects the program before the simulation. The simulation is diagnostic only.

{{csv evidence/CH14/outside_profile.csv}}

add x4, x3, x3 reads x3 in ID while add x3, x1, x2 is still in EX, so it gets the old value. This is a known limit, not a defect. Chapter 15 solves it.

![GTKWave: x3 = F in cycle 5, but x4 = 66 in cycle 6](evidence/CH14/captures/gtkwave_raw.png)

#### ISA14-005: Profile Violation - Taken Branch with Younger Tokens

**Result: PASS.** beq x2, x2, +24 at address 0 is taken. Its target is 18.

| Cycle | IF | ID | EX | MEM | WB |
|---|---|---|---|---|---|
| 5 | 10 | 0C | 08 | 04 | 00 (branch) |
| 6 | 18 (target) | 10 | 0C | 08 | 04 |

The instructions 04, 08, 0C and 10 are on the wrong path and still commit. Chapter 16 must remove them.

### 14.11.3 Functional Evidence Package

| Required | Location |
|---|---|
| Architecture, HDS, interfaces | requirements/hds/HDS-CH14.md, requirements/interfaces/CH14_interfaces.md |
| Selected HDS and golden trace | CH14/selected_hds/HDS-PL-026.md |
| Two models | CH11/model/step_model.py, CH14/model/pipe_schedule.py |
| RTL, testbench, assertions | CH14/rtl, CH14/tb, CH14/sva |
| Programs | CH14/model/programs14.py, evidence/CH14/programs |
| Stage and commit traces | evidence/CH14, files stages_* and trace_* |
| Coverage, defects | 14.9, 14.9.1 |

## 14.12 Capability Delta

### 14.12.1 Engineering Confidence Check

OPEN. Answered by the participant: 7 of 17 Yes, 10 Not yet (CH14/confidence_check.md).

### 14.12.2 Chapter 14 Readiness Gate

| Requirement | Status |
|---|---|
| HDS-PL-001 to 050 linked to tests | PASS |
| HDS-PL-026 from meaning to evidence | PASS |
| Commits equal to the architectural model | PASS |
| Stages equal to the schedule model | PASS |
| Reset, fill, drain, status, assertions, coverage, defects | PASS |
| Limits of Chapters 15 and 16 written down | PASS |
| Explanation by the participant, review by a second person | OPEN |

This pipeline is not hazard-complete, is not chosen as the product core, and has no timing result.
