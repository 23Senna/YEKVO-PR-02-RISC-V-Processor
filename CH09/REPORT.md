# Chapter 9: Control Unit and RV32I Execution (PR-D2.09)

## 9.1 The Datapath Is Built; the Instruction Still Does Not Drive It

### 9.1.2 Notice and Predict: Same Hardware, Different Routes

Predicted and committed before the run. Every row was observed as predicted.

| Instruction | ALU input A | ALU input B | Value for rd | Status |
|---|---|---|---|---|
| ADD | rs1 | rs2 | ALU result | Supported |
| ADDI | rs1 | I immediate | ALU result | Supported |
| LUI | - | - | U immediate | Supported |
| AUIPC | PC | U immediate | ALU result | Supported |
| JAL, JALR | - | - | PC + 4 | Supported |
| BEQ | - | - | None | Supported |
| LW, SW, FENCE, ECALL | - | - | None | Deferred |
| JALR with funct3 001, BRANCH with funct3 010 | - | - | None | Illegal |

## 9.2 A Crucial Distinction: Supported, Deferred, and Illegal

| Status | Meaning | Effect |
|---|---|---|
| Supported | Valid RV32I, executed now | Changes the PC and maybe rd |
| Deferred | Valid RV32I, executed in a later chapter | Changes nothing |
| Illegal | Not a valid instruction here | Changes nothing |

### 9.2.3 The Instruction-to-Route Contract

Control table. Codes: immediate 0 I, 1 S, 2 B, 3 U, 4 J; A 0 rs1, 1 PC; B 0 rs2, 1 immediate; WB 0 ALU, 1 PC + 4, 2 immediate.

| Class | Immediate | ALU | A | B | WB | Write rd | Next PC | Status |
|---|---|---|---|---|---|---|---|---|
| OP | - | Decoder | 0 | 0 | 0 | 1 | PC + 4 | Supported |
| OP-IMM | 0 | Decoder | 0 | 1 | 0 | 1 | PC + 4 | Supported |
| LUI | 3 | - | - | - | 2 | 1 | PC + 4 | Supported |
| AUIPC | 3 | ADD | 1 | 1 | 0 | 1 | PC + 4 | Supported |
| JAL | 4 | - | - | - | 1 | 1 | Target | Supported |
| JALR | 0 | - | - | - | 1 | 1 | Target | Supported |
| BRANCH | 2 | - | - | - | - | 0 | Target or PC + 4 | Supported |
| LOAD | 0 | - | - | - | - | 0 | PC stays | Deferred |
| STORE | 1 | - | - | - | - | 0 | PC stays | Deferred |
| MISC-MEM, SYSTEM | - | - | - | - | - | 0 | PC stays | Deferred |
| Other | - | - | - | - | - | 0 | PC stays | Illegal |

## 9.3 Arithmetic Decode Remains a Separate Verified Responsibility

### 9.3.1 Current Component Architecture

![Logic diagram: the control unit connects decode, datapath and control flow](evidence/CH09/captures/logic_diagram.png)

### 9.3.2 Compact Hardware Design Specification for the Control Unit

| Rule | Requirement |
|---|---|
| Arithmetic decode, ALU codes and selector codes of Chapters 4, 6 and 8 are kept | HDS-CTL-001 to 003 |
| One route per class, as in 9.2.3 | HDS-CTL-004 to 010 |
| LOAD, STORE, MISC-MEM and SYSTEM are deferred | HDS-CTL-011 to 013 |
| Wrong funct fields are illegal | HDS-CTL-014 to 016 |
| Only a supported instruction writes; exactly one status | HDS-CTL-017, 018 |

All 20 requirements with their tests and assertions: requirements/hds/HDS-CH09.md.

## 9.4 Independent Executable Control Oracle

CH09/model/control_oracle.py keeps one table row per class. Its 20 unit tests pass. A random program of 3,062 instructions with 436 backward jumps gives the same PC and registers as Spike.

## 9.6 Assertions: Make Control Safety Executable

| Assertion | Rule |
|---|---|
| a_one_status | Exactly one of supported, deferred and illegal is 1 |
| a_safe | Without supported there is no write, branch or jump |
| a_branch | A branch never writes rd |
| a_link | A jump writes PC + 4 |
| a_deferred | LOAD, STORE, MISC-MEM and SYSTEM are deferred, not illegal |
| a_arith, a_jalr, a_branch_f3 | Wrong funct fields are illegal |
| a_stop, a_no_write | The core keeps its PC and registers for anything not supported |

### 9.6.1 Functional Coverage: Did We Exercise the Control Space?

{{csv evidence/CH09/control_coverage.csv}}

### 9.6.2 Mandatory Defect Injection: Prove the Control Unit Can Be Wrong

All nine defects required by the book were injected and detected, all in RTL9-001 and eight of them again in the integrated tests.

### 9.6.3 Root Cause Should Name the Decision That Was Wrong

| Field | ADDI gives a wrong result |
|---|---|
| Observed | ALU input B is rs2 data |
| Expected | ALU input B is the I immediate |
| Trigger | addi x1, x0, 1 |
| Root cause | The ALU-B selector stayed 0 for OP-IMM. The ALU itself was correct. |
| Violated requirement | HDS-CTL-005 |
| Repair | Set the selector to 1 for OP-IMM |
| Regression | PASS |

## 9.7 Integrated Mini Project: Instruction-Driven Non-Memory Core Slice

**Result: PASS.** The program is fetched by the PC of the design. Every value was predicted before the run and matched. The full trace has all fields: evidence/CH09/instruction_to_state_trace.csv.

{{csv evidence/CH09/nb9_004_trace.csv|pc,instruction,class,immediate,alu_a,alu_b,register_write,next_pc}}

![GTKWave: the program runs, and st changes from 4 (supported) to 2 (deferred) at the load](evidence/CH09/captures/gtkwave_core.png)

Two required commits are visible: the taken branch at 0x2C goes to 0x34, and the jump at 0x20 writes the link 0x24 to x7.

### 9.7.1 A Deferred Instruction Must Stop Before Architectural Commit

The last instruction, lw x10, 12(x5), gives deferred = 1. x10 is not written and the PC stays at 0x3C. Spike executes this load, because Spike supports it. This is the only difference.

## 9.8 Tools and Learning Links

### 9.8.1 Notebook Exercise Track

#### NB9-001: Instruction-to-Control Table

**Result: PASS.** 15 records: seven supported classes, four deferred classes and four illegal words. Legality comes from the RV32I specification; selector codes come from the earlier chapters of this project.

{{csv evidence/CH09/nb9_001_control_table.csv|class,word,imm_kind,a_sel,b_sel,wb_sel,rf_we,status}}

#### NB9-002: Independent Control Oracle

**Result: PASS.** All combinations of opcode, funct3 and funct7:

| Status | Combinations |
|---|---|
| Supported | 4,749 |
| Deferred | 4,096 |
| Illegal | 122,227 |

A wrong record (LOAD is illegal) gives FAIL. The repaired record (LOAD is deferred) gives PASS.

#### NB9-003: Mutation Explorer

**Result: PASS.** One small instruction shows each of the nine defects.

{{csv evidence/CH09/nb9_003_mutations.csv|defect,instruction,first_wrong_field,with_defect,repaired}}

#### NB9-004: Instruction-to-State Trace

**Result: PASS.** The trace in 9.7 was made here first and then compared with the RTL and with Spike.

### 9.8.2 RTL Exercise Track

Command: `python3 common/scripts/run.py CH09`. Seed: 20261231.

![Chapter 9 regression](evidence/CH09/captures/regression.png)

#### RTL9-001: Instruction-Class Control Unit

**Result: PASS.** All 65,536 input combinations, 524,288 checks.

Deliberate defects, then repair:

{{csv evidence/CH09/defects.csv|defect,before,with_defect,repaired|exercise=RTL9-001}}

![OP-IMM selects rs2: signal b is 0](evidence/CH09/waves/RTL9-001_defect1.png)

#### RTL9-002: Control Legality and Status Assertions

**Result: PASS.** 131,072 words through the real decoder. For each defect an assertion fires.

Deliberate defects, then repair:

{{csv evidence/CH09/defects.csv|defect,before,with_defect,repaired|exercise=RTL9-002}}

#### RTL9-003: Control + Chapter 8 Datapath Integration

**Result: PASS.** 3,027 instructions: every OP and OP-IMM function, LUI, AUIPC, and rd equal to rs1, rs2 or x0. All registers are compared after each one (evidence/CH09/route_control_trace.csv).

Deliberate defects, then repair:

{{csv evidence/CH09/defects.csv|defect,before,with_defect,repaired|exercise=RTL9-003}}

![OP-IMM selects rs2 in the core](evidence/CH09/waves/RTL9-003_defect1.png)

#### RTL9-004: Control + Chapter 7 Control-Flow Integration

**Result: PASS.** 3,019 instructions: all six branches taken and not taken, JAL and JALR (evidence/CH09/branch_jump_trace.csv).

Deliberate defects, then repair:

{{csv evidence/CH09/defects.csv|defect,before,with_defect,repaired|exercise=RTL9-004}}

![BRANCH writes a register](evidence/CH09/waves/RTL9-004_defect1.png)

#### RTL9-005: Non-Memory Execution Slice

**Result: PASS.** A random program of 3,062 instructions, fetched by PC, with 409 backward jumps. 54,521 checks.

Deliberate defects, then repair:

{{csv evidence/CH09/defects.csv|defect,before,with_defect,repaired|exercise=RTL9-005}}

The program of 9.7 is run in the same way:

{{csv evidence/CH09/defects.csv|defect,before,with_defect,repaired|exercise=RTL9-005 Program}}

![LOAD classified as illegal: st is 1 instead of 2](evidence/CH09/waves/RTL9-005 Program_defect1.png)

### 9.8.3 ISA Exercise Track: Decode Meaning into Decisions

![Assembler and Spike cross-check](evidence/CH09/captures/assembler_spike.png)

#### ISA9-001: ADD vs ADDI

**Result: PASS.** add x7, x5, x12 and addi x7, x5, 12 differ in one control: the ALU-B selector is 0 for ADD and 1 for ADDI. With x5 = 7 and x12 = 11 the results are 18 and 19.

#### ISA9-002: LUI vs AUIPC

**Result: PASS.** PC = 0x100, immediate 0x12345000. LUI writes 0x12345000 (WB = 2). AUIPC writes 0x12345100 (A = 1, B = 1, WB = 0).

#### ISA9-003: JAL vs JALR

**Result: PASS.**

| Instruction at PC 0x100 | Word | Immediate | Base | Next PC | Link |
|---|---|---|---|---|---|
| jal x1, +32 | 020000EF | J | PC | 0x120 | 0x104 |
| jalr x1, 8(x5), x5 = 0x1001 | 008280E7 | I | rs1 | 0x1008 | 0x104 |

#### ISA9-004: Branch Has Bits in rd Position but No rd

**Result: PASS.** beq x5, x12, +16, word 00C28863: bits [11:7] = 16, but x16 is not written, because the write enable is 0 for BRANCH.

#### ISA9-005: LOAD Is Valid but Deferred

**Result: PASS.** lw x10, 12(x5), word 00C2A503, is valid RV32I. Status is deferred and nothing changes. Chapter 10 must add the memory request, access size, extension, alignment rule and write-back path.

## 9.9 AI Companion: Ask for Control Decisions, Not a Monolithic CPU

### 9.9.1 Engineering Decisions for the Chapter 9 Baseline

| Record | Decision | Status |
|---|---|---|
| ADR-CH09-001 | Only a supported instruction commits. A deferred or illegal one keeps the registers and the PC. | Accepted |

## 9.10 Functional Evidence Package

### 9.10.1 EduRV-32 Processor Progress

| Inherited | New | Still missing |
|---|---|---|
| All blocks of Chapters 4 to 8, unchanged | Control unit; 29 instructions run from their machine words | Eight load and store instructions |

### 9.10.2 Engineering Confidence Check

OPEN. Answered by the participant: 5 of 18 Yes, 13 Not yet (CH09/confidence_check.md).
