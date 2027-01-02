# Chapter 12: Understanding BIBC for Microprocessor Design (PR-D3.12)

## 12.1 Opening Engineering Question: Where Does Processor Truth Live?

### 12.1.3 Step 1 - Need: Begin with the Engineering Problem

The need is written without a solution. Example from the lab pack: "One wrong instruction word shall not damage the stored results." It does not say how.

## 12.3 Step 6 - Representation: Convert Prose into Something Engineers Can Test

### 12.3.2 Step 8 - From Architecture to HDS and Verification Obligation

The requirement "start in a known way" became five testable requirements. See DOC12-002 in 12.9.2.

## 12.4 The Five Layers of Engineering Truth

| Layer | Files of this project | Question |
|---|---|---|
| 1 Normative | RISC-V ISA, process data of a chip maker | Which external rule binds us? |
| 2 Project | HDS, interface tables, decision records | What did we decide? |
| 3 Executable | Python models, test vectors, assertions | What result do we expect? |
| 4 Implementation | RTL | How is it built? |
| 5 Evidence | Logs, traces, coverage, waveforms | What was observed? |

### 12.4.2 Document Authority Is Not the Same as Document Detail

A lower layer never corrects a higher one. Inside layer 2 an approved change or a later revision governs. Record: ADR-CH12-001, Status: Accepted.

## 12.6 Traceability Is a Causal Graph, Not a Spreadsheet Ritual

### 12.6.1 Contradictions, Gaps, and Stale Documents Are Engineering Findings

Findings in our own documents. Nothing was hidden or invented.

| Finding | State |
|---|---|
| No written user need for EduRV-32 | OPEN |
| The edition of the RISC-V ISA document was never recorded | OPEN |
| Book section 11.4.2 prints four wrong port widths | Project uses 11.5.3 |
| 269 ports in the interface tables of Chapters 2 to 11 compared with the RTL | 0 differences |

### 12.6.2 Document-to-Signal BIBC: Turn a Claim into an Observable Signature

Requirement-to-waveform matrix for HDS-CORE-001 to 040. Each rule was searched in 12,876 trace rows of the RTL. 25 requirements are visible in a waveform; 15 need other evidence. Full table: evidence/CH12/requirement_waveform_matrix.csv. Main rows:

| HDS-CORE | Signals | Expected signature | Cases | Violations |
|---|---|---|---|---|
| 003 | rst_n, PC | PC = 0 after reset | 433 | 0 |
| 014 | mem_read, rd_we | Load to x0: 1 and 0 | 83 | 0 |
| 015 | mem_write, rd_we | Store: rd_we = 0 | 945 | 0 |
| 017 | status | FENCE, ECALL, EBREAK: deferred | 417 | 0 |
| 018 | status | Unknown encoding: illegal | 15 | 0 |
| 021 | status, next_pc | Any other status: PC stays | 459 | 0 |
| 022 | status, rd_we | Any other status: 0 | 459 | 0 |
| 023 | status, mem_write | Any other status: 0 | 459 | 0 |
| 024 | status | access_misaligned | 15 | 0 |
| 025 | status | target_misaligned | 9 | 0 |

Deliberate defects, then repair:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=SYS12-001 Matrix}}

## 12.8 BIBC Documentation Lab: Find the First Contradiction

### 12.8.3 Mini-Project: Build a Processor Documentation Baseline

**Result: PASS.** The baseline registers 906 files of the Chapter 11 revision in the folder structure of Appendix C: CH12/BIBC_INPUT_PACK.

| Family | State | Files |
|---|---|---|
| 01 normative | Outside the repository; ISA edition not recorded | 0 |
| 02 product_system | Not available | 0 |
| 03 architecture | Present | 32 |
| 04 hds_interfaces | Present | 21 |
| 05 models | Present | 124 |
| 06 implementation | Present | 53 |
| 07 verification | Present | 581 |
| 08 firmware | Deferred to later chapters | 0 |
| 09 asic, 10 prototype_silicon | Not yet available | 0 |
| 11 manufacturing_lifecycle | Not applicable | 0 |
| 12 governance | Present | 19 |
| 13 student_analysis | Present | 76 |

Deliberate defects, then repair:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=CH12 Mini-project}}

## 12.9 AI Companion: Use AI to Accelerate Reading, Not Transfer Authority

### 12.9.2 Chapter 12 Exercise Tracks

Lab pack: 20 documents with the names D01 to D20. Some are real project files; some were written for this exercise with planted problems. The origin is in CH12/lab_pack_key.csv. All expected answers were written by hand before the first run.

Command: `python3 common/scripts/run.py CH12`.

![Chapter 12 regression](evidence/CH12/captures/regression.png)

#### NB12-001: Build a Document Inventory

**Result: PASS.** Every file has one ID, size and SHA-256. 12 of 20 documents state no revision, and none of them is called current. Hand prediction: 13. The hand count was wrong; the hand table was right.

| Freshness | Documents |
|---|---|
| current | D01, D02, D04, D05, D15 |
| superseded | D03 |
| candidate | D18 |
| copy of D04 | D19 |
| unknown | The other 12 |

Deliberate defects, then repair:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=NB12-001}}

#### NB12-002: Authority-Layer Classifier

**Result: PASS.** 20 of 20 as predicted. The program reads only the content.

{{csv evidence/CH12/authority_map.csv|file,name,family,confidence}}

Deliberate defects, then repair:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=NB12-002}}

#### NB12-003: Traceability Graph Builder

**Result: PASS.** Feature: an unhandled instruction never writes memory. 8 complete paths from need to evidence. Solid = written in a file; dashed = our conclusion; dotted = missing.

![Traceability graph for HDS-CORE-023](evidence/CH12/captures/trace_graph.png)

Deliberate defects, then repair:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=NB12-003}}

#### NB12-004: Contradiction Detector

**Result: PASS.** 16 pairs disagree about the reset address, as predicted. The store strobe width has no conflict. The program names both sources and does not choose.

| Reset address | Documents |
|---|---|
| 00000000 | D02 (architecture), D04 (requirements 1.1), D15 (change request), D19 (copy) |
| 00000080 | D03 (requirements 1.0), D06 (drawing), D09 (RTL), D10 (test) |

Deliberate defects, then repair:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=NB12-004}}

#### DOC12-001: Document Card for an Unknown Artifact

**Result: PASS.** The unnamed file is a timing library of an SRAM macro. Full card: CH12/docs/DOC12-001_document_card.md.

| Field | Content |
|---|---|
| Layer | 1 Normative. The chip maker gives these values; we must accept them. |
| Revision, date | 1.0.0, 21 August 2025 |
| Claims | Output changes after the clock edge; address must be stable before it; area 140,182.69 square micrometres |
| Cannot support | That the memory stores correct data, or the speed of a processor |
| Open | Status; whether a newer release exists |

Deliberate defects, then repair:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=DOC12-001}}

#### DOC12-002: Requirement to HDS

**Result: PASS.** Source: "After power-up the unit shall start in a known way."

| ID | Requirement |
|---|---|
| HDS-RST-001 | While rst_ni = 0 the PC shall be 00000000, also without a clock edge |
| HDS-RST-002 | While rst_ni = 0 there shall be no commit, no memory request and no strobe |
| HDS-RST-003 | The instruction at address 0 shall commit at the first rising edge with rst_ni = 1 |
| HDS-RST-004 | If reset comes before the edge, the instruction of that cycle shall change nothing |
| HDS-RST-005 | Registers x1 to x31 and the memory shall keep their values |

Open: safe end of reset, shortest reset time, status outputs during reset.

Deliberate defects, then repair:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=DOC12-002}}

#### DOC12-003: Interface Contract Reconstruction

**Result: PASS.** Data-memory port of the Chapter 11 core. Each property names its source file.

| Property | Value | Source |
|---|---|---|
| mem_addr_o, mem_wdata_o | 32 bits, core to memory | CH11_interfaces.md, RTL |
| mem_read_o, mem_write_o | 1 bit, core to memory | CH11_interfaces.md, RTL |
| mem_wstrb_o | 4 bits, strobe 0 = lowest byte | CH11_interfaces.md, RTL |
| mem_rdata_i | 32 bits, same cycle | ADR-CH11-001 |
| Write | Rising clock edge | Memory model |
| During reset | No request | ADR-CH11-002 |
| Wait signal, memory error | Not defined | Gap |

Conflict with book section 11.4.2:

| Port | Book | RTL |
|---|---|---|
| mem_write_o | out 32 | out 1 |
| mem_wdata_o | out 4 | out 32 |
| mem_wstrb_o | out 32 | out 4 |
| mem_rdata_i | in 1 | in 32 |

Deliberate defects, then repair:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=DOC12-003*}}

#### DOC12-004: First Contradiction and Authority Resolution

**Result: PASS.**

| Step | Statement | Reset address |
|---|---|---|
| 1 | Need D01 | Not stated |
| 2 | Architecture D02 | 00000000 |
| 3 | Requirements 1.1 D04 | 00000000 |
| 4 | **First conflict:** RTL D09 | 00000080 |
| 5 | Test D10 | 00000080 |

Requirements 1.1 govern, because change request CR-07 is approved and replaces 1.0. Change the RTL, the test and the drawing. Do not change the requirements. RTL and test agree with each other, so the old test gives PASS although both are wrong.

Deliberate defects, then repair:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=DOC12-004}}

#### DOC12-005: Controlled Change-Impact Analysis

**Result: PASS.** Proposal: use write-back code 3 for load data. A scan finds every project file that uses the selector.

| Action | Files | Examples |
|---|---|---|
| Change | 28 | RTL of Chapters 8 to 11, assertions, models, HDS, interface tables |
| Test again | 9 | Testbenches and notebooks |
| New record | 2 | Frozen predictions |

Proposed decision: reject. The core works, and a timing benefit was not measured.

Deliberate defects, then repair:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=DOC12-005*}}

#### SYS12-001: Requirement to Waveform

**Result: PASS.** The waveform was written from HDS-RST-001 to 005 and HDS-CORE-023 before the run. All 12 cycles match. Program: addi x1, x0, 0x40; sw x1, 0(x1); an illegal store.

![Prediction, drawn from the hand-written table](evidence/CH12/captures/predicted_waveform.png)

![Observation: the core. Reset at 77 ns arrives while the store waits for its edge, and nothing is written.](evidence/CH12/captures/observed_waveform.png)

In the first run a broken store decoder was not seen, because the alignment check also blocked the store. The defect was made stronger and was then found.

Deliberate defects, then repair:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=SYS12-001}}

![Core commits during reset](evidence/CH12/waves/SYS12-001_defect1.png)

#### SYS12-002: Evidence Boundary Challenge

**Result: PASS.**

| Artifact | It shows | It does not show |
|---|---|---|
| Regression log | 27 checks and 34 defects ended as expected | No error in programs that were not run |
| Coverage table | 37 of 37 instructions ran | That the coverage points are the right ones |
| Synthesis result | No latch, 6,284 generic cells | Clock speed or chip area |
| RTL trace | This misaligned store did not write | That no store can ever write by mistake |
| Spike log | 60 programs give equal results | The stop policy; it is our own decision |
| Logic diagram | The intended connections | That the RTL is connected like this |

Deliberate defects, then repair:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=SYS12-002}}

#### SYS12-003: Reproducibility Record

**Result: PASS.** The Chapter 11 regression was repeated from a clean copy in a new container. Criterion, fixed before the run: equal result tables, source hashes and RTL traces.

| Item | Record |
|---|---|
| Command | `bash CH12/toolchain/reproduce.sh` |
| Tools | Icarus 14.0, Verilator 5.054, Yosys 0.71 |
| Seed | 20270101 |
| Files compared | 10, all equal |
| Deliberate defect | One number changed in the recorded table: FAIL. Repaired: PASS. |
| May differ | Run time, host name, folder |
| Log | evidence/CH12/reproducibility.log |

#### SYS12-004: Ten-Document Engineering Defense

**Result: PASS.** Written defense. Oral defense: NOT RUN. Claim: an instruction that the core does not accept never changes a stored value.

| No | Document | Layer |
|---|---|---|
| 1 | HDS-CH11.md, HDS-CORE-023 | 2 |
| 2 | ADR-CH11-001.md | 2 |
| 3 | CH11_interfaces.md | 2 |
| 4 | CH11/predictions.md | 2 |
| 5 | step_model.py | 3 |
| 6 | core_sva.sv, a_no_bad_memory | 3 |
| 7 | edurv32_singlecycle_core.sv | 4 |
| 8 | results.csv | 5 |
| 9 | defects.csv | 5 |
| 10 | trace_stops_rtl.csv | 5 |

| Required | Answer |
|---|---|
| Contradiction | Port widths in book section 11.4.2 |
| Missing link | No written user need; no second-person review |
| Claim that is refused | "The core can never write by mistake." There is no formal proof. |

Deliberate defects, then repair:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=SYS12-004}}

#### SYS12-005: Independent Document-to-Design Transfer

**Result: PASS.** Unfamiliar package: the SRAM macros of the open IHP SG13G2 process (244 files, Apache License 2.0). Macro: 1024 words x 32 bits. Only the datasheet was read before the prediction.

| Operation | Output before the edge | Output after the edge |
|---|---|---|
| Read word 5 | unknown | 11223344 |
| Read word 6 | 11223344 | AABBCCDD |
| Write byte 1 of word 5 | AABBCCDD | AABBCCDD |
| Read word 5 | AABBCCDD | 1122EE44 |

| Type | Statement |
|---|---|
| Fact | Widths, area and delay agree in all files that state them. Clock to data is 7.32 ns at the slow corner. |
| Fact | Data come one cycle later. The Chapter 11 core expects them in the same cycle. |
| Gap | Content after power-up; silicon measurements; how one port serves fetch and load |
| Recommendation | Build the multi-cycle core (Chapter 13) and a memory model with one cycle of delay. Then compare the same architectural trace. |

Deliberate defects, then repair:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=SYS12-005*}}

### 12.9.3 Chapter 12 Readiness Gate

| Required | Evidence | Status |
|---|---|---|
| Inventory and layers | NB12-001, NB12-002 | PASS |
| Revision review | NB12-001 | PASS |
| Requirement to architecture | NB12-003 | PASS |
| Architecture to HDS | DOC12-002 | PASS |
| HDS to signature | 12.6.2 | PASS |
| Contradiction | NB12-004, DOC12-004 | PASS |
| Missing evidence | 12.6.1, 12.8.3 | PASS |
| Document to waveform | SYS12-001 | PASS |
| Change impact | DOC12-005 | PASS |
| Reproducibility | SYS12-003 | PASS |
| Written defense | SYS12-002, SYS12-004 | PASS |
| Participant's own answers | CH12/confidence_check.md: 5 of 10 Yes, 5 Not yet | OPEN |

## 12.10 Bridge to Chapter 13: Change Timing Without Losing Meaning

The next core may use more clock cycles. It must keep the same PC, register and memory results for every instruction.
