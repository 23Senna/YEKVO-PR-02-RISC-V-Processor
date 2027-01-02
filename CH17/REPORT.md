# Chapter 17: From Verified Blocks to a Complete Processor Core (PR-D4.17)

## 17.1 Opening Engineering Question: We Have Verified Blocks - Do We Have a Processor?

Every block passed its own tests. This does not prove that the processor is right. One wire from the wrong stage is enough to break it.

### 17.1.1 BIBC Step 1: Need - One Executable Machine, Not a Folder of Modules

Needed: one core that runs a program from reset to the last store, without help from the testbench.

### 17.1.2 BIBC Steps 2-3: Put Every Block on the Table Before Drawing Wires

{{csv CH17/docs/inventory.csv|responsibility,owner,kind,boundary}}

The full table with inputs, outputs and inherited requirements: CH17/docs/inventory.csv. No responsibility is without an owner.

### 17.1.3 BIBC Step 4: Signature - An Ordered Architectural Commit Trace

Predicted and committed before the run. Golden program, registers and memory start with 0.

{{csv evidence/CH17/isa17_001_commits.csv|commit,pc,instruction,effect}}

### 17.1.4 BIBC Steps 5-7: Connect Contracts Before Signals

First the contract of each connection is written, then the wire is drawn. Two ports with the same name are not yet a contract.

## 17.2 Four Views Before One Full Processor Schematic

The views are generated from the connection matrix. The number on a line is the row in the matrix. Solid = data, thick = state transfer, dashed = control, dotted = status.

### 17.2.1 View 1 - Processor Datapath

![Datapath view](evidence/CH17/captures/view_datapath.png)

### 17.2.2 View 2 - Pipeline State and Token Movement

![Pipeline state view](evidence/CH17/captures/view_state.png)

### 17.2.3 View 3 - Control Overlay: Decode, Hazard, Stall, Redirect, and Kill

![Control view](evidence/CH17/captures/view_control.png)

### 17.2.4 View 4 - Commit and Architectural Authority

![Commit and authority view](evidence/CH17/captures/view_authority.png)

## 17.3 The Interface Connection Matrix - The Most Important Integration Artifact

{{csv CH17/docs/connection_matrix.csv|id,producer,meaning,consumer,class}}

42 rows with 115 wires. Time, condition and predicted failure of each row: CH17/docs/connection_matrix.csv.

### 17.3.1 Classify Every Connection: Data, Control, Status/Authority, State Transfer, Observation

| Class | Question | Example |
|---|---|---|
| DATA | Which value? | C18 |
| CONTROL | Which choice? | C17 |
| STATUS | Is it allowed? | C34 |
| STATE | What is stored at the clock edge? | C20 |
| OBSERVATION | What does the test see? | C39 |

### 17.3.4 Hardware Design Specification: HDS-PI-001-050

| Group | HDS-PI |
|---|---|
| Meaning and owners of connections | 001 to 010 |
| State, reset, movement | 011 to 020 |
| Same instruction for data, control and permission | 021 to 030 |
| Memory, commit, observation, limits | 031 to 040 |
| Evidence | 041 to 050 |

All 50 requirements with tests and assertions: requirements/hds/HDS-CH17.md. The numbers in the book are printed shifted, so the order of the sentences is used.

## 17.4 Selected HDS Architecture Realization - HDS-PI-026

HDS-PI-026: every field that crosses a connection belongs to the intended instruction and arrives in the intended cycle.

![Architecture view of HDS-PI-026](evidence/CH17/captures/hds_pi_026.png)

### 17.4.1 Anchor C - Selected L4 IP: The Integrated EduRV-32 Processor Core

| Inside the core | Outside |
|---|---|
| PC, pipeline registers, decode, register file, hazard, ALU, memory request, redirect, commit, trace | Memories, clock source, board reset, peripherals, bus, caches, traps, test structures |

### 17.4.2 L4 External Interface Contract

| Port | Meaning |
|---|---|
| clk_i, rst_ni | Clock, reset (0 = reset) |
| imem_addr_o, imem_rdata_i | Fetch address and instruction in the same cycle |
| dmem_req_o, dmem_we_o, dmem_addr_o, dmem_wdata_o, dmem_be_o, dmem_rdata_i | One data port for load and store |
| commit_* | Observation of each commit |

Frozen as revision 1.0: requirements/interfaces/CH17_interfaces.md.

| Record | Decision | Status |
|---|---|---|
| ADR-CH17-001 | One data port. The store writes in MEM, not in WB. | Accepted |
| ADR-CH17-002 | The top level contains only blocks and wires. The core fetches in every cycle. | Accepted |

### 17.4.4 The Full Integrated Processor Schematic

![Full processor schematic](evidence/CH17/captures/view_full.png)

## 17.5 State-Ownership and Next-State Priority Matrix

{{csv CH17/docs/priority.csv}}

Hazard and redirect only make requests. One block (State arbiter) decides the next state.

### 17.5.1 Reset Integration: The First Full-Core Transaction

**Result: PASS.** Reset at 16 different moments with 0 to 4 old instructions in the pipeline. The first fetch is always 0, the first commit is always in cycle 5, and nothing is written before it.

### 17.5.2 Anchor C Continued - L4 Integrated Core to L5 RTL Hierarchy

| Responsibility | RTL |
|---|---|
| Decode | edurv32_core_decode |
| Hazard | edurv32_core_hazard |
| Execute | edurv32_core_execute |
| Redirect, kill | edurv32_core_redirect |
| Memory path | edurv32_core_memory |
| Commit | edurv32_core_commit |
| State arbiter | edurv32_flow_next |
| State | edurv32_pc, edurv32_pipe_reg (4 x), edurv32_regfile |

## 17.6 Preferred Single-Owner Next-State Pattern

Each pipeline register has one write enable and one valid bit, and both come from the same block.

### 17.6.1 Full-Core RTL Connection Review Checklist

The checklist has 14 items. 13 pass with tool evidence. One is OPEN: the explanation by another person. File: CH17/docs/review_checklist.md.

### 17.6.2 The First Complete Processor Program

{{csv evidence/CH17/isa17_001_cycles.csv}}

### 17.6.3 Integrated L6 Evidence Architecture

{{csv evidence/CH17/results.csv|exercise,check,result}}

### 17.6.4 Independent Architectural Oracle

The step model of Chapter 11. It knows no cycles and no wires.

## 17.7 Independent Schedule and Integration Model

The schedule model gives stage, stall, source, redirect and the memory request for every cycle.

### 17.7.1 From Meaning to Evidence - One Complete Processor Golden Trace

![GTKWave: forwarding (fa, fb), redirect (turn), store (mwe) and commits (st) of the golden program](evidence/CH17/captures/gtkwave_golden.png)

### 17.7.2 Directed Integration Verification Matrix

**Result: PASS.** 58,601 commits and 85,873 cycles are equal to the models. 1,408 stalls, 6,999 redirects, 15,424 memory requests. No difference. All programs of Chapters 11, 14, 15 and 16 run again on this core.

### 17.7.3 Assertions for Integration Invariants

32 assertions. They compare both sides of a connection: same PC, same instruction, same cycle. File: CH17/sva/core17_sva.sv.

### 17.7.4 Coverage for Processor Integration

{{csv evidence/CH17/integration_coverage.csv}}

## 17.8 Intentional Integration Defect Campaign

Every defect changes only wires in the top level. No block is changed.

{{csv evidence/CH17/checker_matrix.csv|no,defect,connection,first_difference,prediction}}

All eleven first differences were predicted before the first run. Defect 12, the reset that is not connected to MEM/WB, is found by the reset test.

### 17.8.1 First-Divergence Debugging for Integration Failures

| Kind | Defects |
|---|---|
| Connection | 1, 2, 3, 5, 6, 7, 9, 10, 11 |
| State update | 4, 12 |
| Permission for an effect | 8 |

### 17.8.2 Repair and Cumulative Regression

{{csv evidence/CH17/defects.csv|exercise,defect,with_defect,repaired,verdict}}

In the first run the core passed, but two defect definitions in the test list were wrong: one did not compile, one was combined with programs that cannot show it. Both were corrected and the full run was repeated.

### 17.8.3 Performance and Physical Awareness Without False Closure

{{csv evidence/CH17/performance.csv}}

Synthesis: no latches, 9,033 cells before technology mapping (Chapter 16: 9,139). Clock speed was not measured here.

## 17.9 Integration Delta from Chapter 16

| Chapter 16 | Chapter 17 |
|---|---|
| Testbench decides when an instruction is fetched | The core fetches alone |
| Two memory ports, store in WB | One memory port, store in MEM |
| Gates between blocks | No logic in the top level |

### 17.9.2 Tool and Reproducibility Record

Revision, commands, seed 20270101 and versions: evidence/CH17/regression.log. Checksums of all files: CH17/docs/package_manifest.csv.

### 17.9.3 Exercise Tracks - Integration Should Feel Systematic, Not Mysterious

#### ARCH17-001: Processor Responsibility Inventory

Table: 17.1.2. Log with nine issues (seven closed, two open): CH17/docs/issue_log.md. Example: in the first revision nobody owned the question "may a new instruction be fetched?".

#### ARCH17-002: Interface Connection Matrix

Matrix: 17.3. The first revision had 40 rows. The check against the RTL found two missing rows: C41 (WB value to ID) and C42 (observation).

#### ARCH17-003: Four Schematic Views

Four views: 17.2. Table that shows each row in its views: CH17/docs/view_trace.csv. Every row of the full schematic is in at least one simpler view.

#### ARCH17-004: Full Processor Schematic Review

Schematic: 17.4.4. Checklist: 17.6.1. Review by another person: OPEN.

#### RTL17-001: Structural Top-Level Skeleton

![Screenshot: RTL17-001](evidence/CH17/captures/connect.png)

**Result: PASS.** Yosys reads the RTL and lists the real wires. They are equal to the matrix. Lint: 0 warnings.

#### RTL17-002: State-Owner Priority Implementation

{{csv evidence/CH17/rtl17_002_state.csv|cycle,PC,ID,EX,MEM,stall,stop,kill}}

Cycle 5: stop and stall together. The stop wins: in cycle 6 all stages are empty.

![Defect: stall has priority. The waiting instruction stays valid in ID.](evidence/CH17/waves/RTL17-002_defect1.png)

#### RTL17-003: Same-Token Memory Transaction

{{csv evidence/CH17/rtl17_003_store.csv}}

{{csv evidence/CH17/rtl17_003_memory.csv}}

![Defect: byte enable one cycle late. Address 80 and data AB000000 are right, be is 0.](evidence/CH17/waves/RTL17-003_defect1.png)

#### RTL17-004: Same-Token Commit Transaction

{{csv evidence/CH17/rtl17_004_commit.csv}}

The last column is the rd one stage earlier. It is always different, so a wrong wire is visible at once.

![Defect: rd from EX/MEM. The value AB goes to x9 instead of x5.](evidence/CH17/waves/RTL17-004_defect1.png)

#### ISA17-001: First Complete Processor Program

![Screenshot: ISA17-001](evidence/CH17/captures/isa17_001.png)

![Screenshot: ISA17-001](evidence/CH17/captures/isa_check.png)

Result: x5 = 17, x6 = 10, x7 = 12, x8 unchanged, memory[0] = 12. Source: CH17/programs/golden.s. Disassembly and hash: evidence/CH17/isa17_disassembly.txt.

#### DBG17-001: Correct Blocks, Broken Processor

{{csv evidence/CH17/dbg17_001.csv}}

![Screenshot: DBG17-001](evidence/CH17/captures/dbg17_001.png)

MEM/WB, the producer, is right. The input of the commit block is the first wrong value. So the connection C36 is wrong (HDS-PI-026 and 027). Repair: one wire, then the full regression.

#### EVID17-001: Build the Processor Integration Evidence Package

Package: CH17/docs/package_manifest.csv with the checksum of every file. Steps for another person: CH17/docs/reproduce.md. Reproduction in a new container: evidence/DAY4/clean_reproduction.log. Reproduction by another person: OPEN.

## 17.10 Misconception Repair

### 17.10.1 Functional Evidence Package and Repository Layout

| Part | Location |
|---|---|
| Architecture, matrix, views, checklist | CH17/docs |
| Requirements, interfaces, decisions | requirements |
| Selected requirement | CH17/selected_hds/HDS-PI-026.md |
| RTL, testbench, assertions, models, programs | CH17 |
| Results | evidence/CH17 |

### 17.10.3 Engineering Confidence Check

OPEN. Answered by the participant: 4 of 16 Yes, 12 Not yet (CH17/confidence_check.md).

### 17.10.4 Chapter 17 Processor Integration Gate - P0

| Requirement | Status |
|---|---|
| Inventory without a missing owner | PASS |
| HDS-PI-001 to 050, selected HDS-PI-026 | PASS |
| Boundary and interfaces frozen, connection matrix complete | PASS |
| Four views and the full schematic | PASS |
| State owners and priority | PASS |
| Hierarchy clean, no double driver, no open input | PASS |
| Forwarding, memory and commit of the same instruction | PASS |
| Reset to first commit | PASS |
| Oracle, schedule model, golden program | PASS |
| Assertions, coverage, defects, diagnosis, repair | PASS |
| Regression of Chapters 14 to 17, provenance | PASS |
| Limits: no wait states, traps, prediction, clock crossing, FPGA or ASIC claim | PASS |
| Review and reproduction by a second person | OPEN |

P0 passes for all technical conditions. The signature of a reviewer is OPEN.

## 17.11 Bridge to Chapter 18 - FPGA: A World of Models

The core is frozen now. Chapter 18 puts memory, a UART and a board around it without changing it.
