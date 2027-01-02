# Chapter 16: Control Hazards, Redirect, Kill, and Precise Commit (PR-D4.16)

## 16.1 Opening Engineering Question: Correct Data, Wrong Instruction?

### 16.1.1 BIBC Step 1: Need - Preserve Program Meaning After a Redirect

A branch decides late. The instructions behind it are already in the pipeline. When the branch is taken, these instructions do not belong to the program and must have no effect.

### 16.1.2 BIBC Steps 2-3: Stimulus and Observation

Predicted and committed before the run. beq x0, x0, +12. Start values: x6 = 666, x8 = 888 (hexadecimal).

{{csv evidence/CH16/nb16_001_authority.csv|pc,instruction,path,effect|program=ISA16-001}}

### 16.1.3 BIBC Step 4: Signature - Redirect Plus Revoked Authority

Two things must be right: the PC goes to the target, and every younger instruction loses its permission.

## 16.2 BIBC Steps 5-7: Responsibilities Before Component Names

### 16.2.1 Inherited Chapter 14 and Chapter 15 Contracts

![Chapter 16 core. Thick boxes are new.](evidence/CH16/captures/logic_diagram.png)

HDS-PL-038 of Chapter 14 and HDS-DH-040 of Chapter 15 are now solved. No rule for the distance between instructions remains.

| Record | Decision | Status |
|---|---|---|
| ADR-CH16-001 | The branch decides in EX; two younger instructions are removed; no prediction | Accepted |
| ADR-CH16-002 | An unhandled instruction stops the program from MEM. This is not a trap. | Accepted |

### 16.2.3 Hardware Design Specification: HDS-CH-001-050

| Group | Rule | HDS-CH |
|---|---|---|
| Meaning | Branch and jump as in RISC-V; commits equal the sequential model | 001 to 010 |
| Decision | Only a valid and permitted instruction redirects; its target belongs to it; older instructions stay | 011 to 020 |
| Removal | Younger instructions write no register and no memory | 021 to 030 |
| Time and limits | Priority over a stall, target fetch, reset, no prediction | 031 to 040 |
| Evidence | Two models, tests, assertions, defects | 041 to 050 |

All 50 requirements with tests and assertions: requirements/hds/HDS-CH16.md. The numbers 041 to 050 are printed shifted in the book, so the order of the sentences is used.

## 16.3 Selected HDS Architecture Realization - HDS-CH-026

HDS-CH-026: an instruction that is removed by an older redirect has no effect.

![Architecture view of HDS-CH-026 for the golden program](evidence/CH16/captures/hds_ch_026.png)

### 16.3.2 L4 IP Purpose, Boundary, and Non-Responsibilities

![Boundary of the IP](evidence/CH16/captures/ip_boundary.png)

| Inside | Outside |
|---|---|
| Check of the decision, younger instructions, next PC, next valid bits, trace | Comparison and target, forwarding and stall, registers, memory, commit gate, prediction, traps |

### 16.3.3 L4 External Interfaces and Internal Responsibilities

| Input | From | Fields |
|---|---|---|
| Decision | EX | valid, permitted, taken, PC, target of one instruction |
| Stop | MEM | valid, unhandled, PC |
| Stall | ID | wait for a load |

## 16.4 L4 State Ownership and Temporal Contract

The IP holds no state. The PC register owns the PC and each pipeline register owns its valid bit. The IP only calculates the next value.

### 16.4.1 Redirect versus Stall: Priority Without Resurrection

| First condition that holds | PC | IF/ID | ID/EX | EX/MEM |
|---|---|---|---|---|
| Reset | 0 | empty | empty | empty |
| Stop in MEM | its own PC | empty | empty | empty |
| Redirect in EX | target | empty | empty | the branch itself |
| Stall | hold | hold | empty | load |
| Normal | PC + 4 | new | from ID | from EX |

Finding: a redirect from EX and a stall can never meet, because EX holds either a branch or a load. In 86,300 cycles it happened 0 times. Only the stop from MEM met a stall, 23 times. The priority is tested with these cases.

### 16.4.2 Anchor C Continued - L4 IP to Selected L5 RTL Architecture

The selected RTL block is the kill generator. It has no register and decides only which stages are younger.

## 16.5 Selected RTL Responsibility Map

| Responsibility | RTL | Kind |
|---|---|---|
| Check of the decision | edurv32_redirect_qualify | combinational |
| Younger instructions | edurv32_kill_gen | combinational |
| Next PC and valid bits | edurv32_flow_next | combinational |
| PC | edurv32_pc | register |
| Valid bits | edurv32_pipe_reg | register |

## 16.6 Precise Commit: Kill Must Reach Every Side-Effect Boundary

Each write checks the valid bit of its own instruction. A removed instruction still moves through the pipeline as old bits, but it can do nothing.

### 16.6.1 Independent Architectural Oracle

The step model of Chapter 11 runs one instruction after another. It never sees the wrong path.

### 16.6.2 Independent Schedule and Authority Model

The second model knows the program order. It gives the owner of each redirect, the removed instructions and the cycle. It has no kill signals.

### 16.6.3 From Meaning to Evidence - One Complete Golden Worked Trace

{{csv evidence/CH16/nb16_002_cycles.csv}}

T1 = beq, T2 = addi x6, T3 = addi x8, T4 = addi x7.

![GTKWave: turn = 1 and kill = 3 in the cycle in which beq is in EX. Only two commits (cv).](evidence/CH16/captures/gtkwave_golden.png)

## 16.7 Directed Verification Matrix

{{csv evidence/CH16/results.csv|exercise,check,result|exercise=RTL16-005*}}

**Result: PASS.** 54,051 commits and 86,300 cycles are equal to the models. 6,665 redirects, 577 stops and 14,132 removed instructions. No difference.

### 16.7.1 Assertions for Redirect and Authority Invariants

An extra check in simulation gives each fetched instruction a number. It marks all numbers younger than the owner as rejected. No register write, store, load, commit or redirect of a rejected number ever happened. It does not use the kill signals.

### 16.7.2 Coverage: Path, Kill Depth, and Side-Effect Risk

{{csv evidence/CH16/control_coverage.csv}}

### 16.7.3 Intentional Defect Campaign

{{csv evidence/CH16/defects.csv|exercise,defect,with_defect,repaired,verdict}}

## 16.8 First-Divergence Debugging

The first difference of twelve defects was predicted before the first run. All twelve were correct. For defect 10 one other checker reacted one cycle earlier than predicted.

{{csv evidence/CH16/checker_matrix.csv|no,defect,first_difference,prediction}}

Finding: the golden program does not show defect 3. Its target is three instructions away, and the PC has already reached this address. A program with another distance was needed.

### 16.8.1 Repair and Cumulative Regression

In the first run one block testbench did not build in Verilator: the tool could not read file values directly into single bits of a vector. The testbench was changed, the RTL was not. Then the full regression passed.

### 16.8.2 Performance Meaning and Physical Awareness

{{csv evidence/CH16/performance.csv}}

A taken branch or jump costs two cycles. Finding: the last line is slower than in Chapter 15. These programs contain many jumps to the next instruction. They now also cost two cycles.

Synthesis: no latches, 9,139 cells before technology mapping (Chapter 15: 9,120). Clock speed was not measured.

## 16.9 Integration Delta from Chapter 15

### 16.9.2 Tool and Reproducibility Record

Revision, commands, seed 20270101 and tool versions: evidence/CH16/regression.log. Programs: evidence/CH16/programs.

### 16.9.3 Exercise Tracks - Chapter 16 Is the Student Design Transition

#### NB16-001: Accepted-Path Authority Explorer

![Screenshot: NB16-001](evidence/CH16/captures/nb16_001.png)

The last lines show what the rejected instructions would have done. These effects are forbidden.

#### NB16-002: Redirect and Kill Schedule Model

![Screenshot: NB16-002](evidence/CH16/captures/nb16_002.png)

The owner T1 stays, because it made the decision and must still commit. Instructions in MEM and WB are older.

#### NB16-003: Redirect-versus-Stall Explorer

![Screenshot: NB16-003](evidence/CH16/captures/nb16_003.png)

![GTKWave: first stall, then turn two cycles later](evidence/CH16/captures/gtkwave_wait.png)

Defect: the stall wins over the removal. The waiting instruction stays in ID after the stop. First difference: valid bit of ID in cycle 6.

#### HDS16-001: Reconstruct HDS-CH-026 from a Blank Page

{{csv evidence/CH16/hds_ch_026.csv}}

![Screenshot: HDS16-001](evidence/CH16/captures/hds16_001.png)

Meaning, owners, flow, three failure signatures and the comparison with the chapter: CH16/selected_hds/HDS-CH-026.md.

#### IP16-001: Build the L4 Redirect and Wrong-Path Authority Control IP

The IP was described without RTL names. Boundary and interfaces are in 16.3.2 and 16.3.3. Ownership, timing, failures, trace matrix and the gate of Appendix E: CH16/selected_ip/ip_dossier.md. Map to RTL and the gate of Appendix F: CH16/selected_ip/rtl_dossier.md.

#### RTL16-001: Redirect Qualifier

**Result: PASS.** All 16 combinations of the four flags with 64 address pairs each. Only one combination redirects.

Root cause of the first defect: the valid bit is not checked. Repair: an empty slot never redirects.

![Empty slot: redirect (r) is 1, expected (e) is 0](evidence/CH16/waves/RTL16-001_defect1.png)

#### RTL16-002: Younger-Token Kill Generator

**Result: PASS.** All 72 legal combinations of filled stages, redirect and stop. Each of the three outputs was broken once.

![The instruction in ID is not removed: kd is 0](evidence/CH16/waves/RTL16-002_defect1.png)

#### RTL16-003: PC and Valid Next-State Integration

**Result: PASS.** All 64 combinations of the six flags with 16 address sets each, then the four cases of the book and a stop during a stall. State table: 16.4.1.

![Redirect: next PC (n) is not the target, expected (en) is the target](evidence/CH16/waves/RTL16-003_defect1.png)

#### RTL16-004: Wrong-Path Side-Effect Check

**Result: PASS.** 112 programs: 14 branches and jumps in front of 8 kinds of younger instructions. Each write path was broken once. The ledger check and the invariant checker found both.

![Empty slot in WB: we = 1 although the instruction was removed](evidence/CH16/waves/RTL16-004_defect1.png)

Root cause: the register write does not check the valid bit. Repair: use the output of the commit gate.

#### RTL16-005: Integrated Ch14-Ch16 Five-Stage Core

**Result: PASS.** All programs of Chapters 11, 14 and 15 run again without empty slots, together with 550 random programs with branches. Results: 16.7.

![The instruction in ID is not removed: kill is 1, expected 3](evidence/CH16/waves/RTL16-005_defect1.png)

#### ISA16-001: Taken Branch with Visible Wrong-Path Writes

The table shows the commits of all programs. All values were written by hand before the run. Disassembly: evidence/CH16/isa16_disassembly.txt.

{{csv evidence/CH16/isa16_commits.csv}}

ISA16-001: x6 and x8 do not change. Zero commits from the wrong path.

#### ISA16-002: Not-Taken Branch Must Not False-Kill

The branch is not taken. Nothing is removed and no cycle is lost. With the defect the two instructions are fetched twice: the results stay right, but two cycles are lost.

#### ISA16-003: Wrong-Path Store Must Never Escape

{{csv evidence/CH16/isa16_memory.csv}}

The memory does not change. With the defect the store is seen at the write itself in cycle 6.

#### ISA16-004: JAL Owner Remains Authoritative

jal writes its own link x1 = 4, although it removes the two younger instructions.

#### ISA16-005: Data Hazard Feeding a Branch

005a: the branch gets x5 from EX/MEM and needs no stall. 005b: the branch waits one cycle for the load. It does not redirect before it has the new x5.

## 16.10 AI Companion: Ask About Authority, Not "Write a Flush Unit"

### 16.10.2 Functional Evidence Package and Repository Layout

| Required | Location |
|---|---|
| HDS, interfaces | requirements/hds/HDS-CH16.md, requirements/interfaces/CH16_interfaces.md |
| Selected HDS, IP and RTL dossier | CH16/selected_hds, CH16/selected_ip |
| Two models | CH11/model/step_model.py, CH16/model/authority.py |
| RTL, testbench, assertions | CH16/rtl, CH16/tb, CH16/sva |
| Traces, coverage, defects | evidence/CH16, 16.7.2, 16.7.3 |

### 16.10.3 Processor Inventory and Capability Delta

| Before | After |
|---|---|
| 5 empty slots after every change of the PC | No rule for the programmer; 2 lost cycles for each taken branch or jump |

## 16.11 Engineering Confidence Check

OPEN. Answered by the participant: 4 of 12 Yes, 8 Not yet (CH16/confidence_check.md).

### 16.11.1 Chapter 16 Readiness Gate

| Requirement | Status |
|---|---|
| HDS-CH-001 to 050 linked to tests | PASS |
| HDS-CH-026, IP dossier, RTL dossier | PASS |
| Redirect, target, removal, next state | PASS |
| Redirect and stall: no early redirect, nothing comes back | PASS |
| No wrong-path register write or store | PASS |
| Both models, assertions, coverage, defects, regression of Chapters 14 and 15 | PASS |
| Limits written down | PASS |
| Explanation by the participant, review by a second person | OPEN |

### 16.11.2 Bridge to Chapter 17 - From Verified Blocks to a Complete Processor Core

All parts of the processor exist now. Chapter 17 connects them as one complete core and checks every connection.
