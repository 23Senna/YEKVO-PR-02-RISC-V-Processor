# Chapter 0: Before We Build a Processor (PR-D1.00)

## 0.1 Why This Book Is Built, Not Read

### 0.1.2 Build Intuition Before Concept

The BIBC cycle applied to the first gate:

| Step | AND gate |
|---|---|
| Notice | The output is 1 only when both inputs are 1 |
| Predict | With AND replaced by OR, the first failure is at a=0, b=1 |
| Observe | The test failed at a=0, b=1 |
| Signature | y = 1, expected 0 |
| Intuition | OR needs one active input; AND needs both |
| Formalize | y = a AND b |
| Implement | CH00/rtl/and_gate.sv |
| Verify | Two testbenches and one independent model |
| Decision | Accept the gate after PASS-FAIL-PASS |
| Reflection | A test with only 00 and 11 would accept the wrong gate |

## 0.3 From AI Assistance to an Engineering Knowledge Base

### 0.3.1 The Evidence Ladder

| Level | Evidence | Day 1 status |
|---|---|---|
| V0 | Requirement and interface review | Written; review by a second person OPEN |
| V1 | Independent reference model | PASS |
| V2 | Compile and lint clean | PASS |
| V3 | Directed self-checking tests | PASS |
| V4 | Random and model comparison | PASS |
| V5 | Assertions and formal checks | Assertions PASS; formal NOT RUN |
| V6 | Coverage review | Reported in 5.6.2 and 6.6.2 |
| V7 | Synthesis and timing review | Synthesis PASS; timing NOT RUN |
| V8 | FPGA validation | NOT RUN |

The reference models and the RTL come from the same workflow. The book treats such agreement as weaker evidence than a review by a second person, so that review is still open.

## 0.4 The EduRV-32 Growth Model

### 0.4.1 Toolchain: Start Open, Keep the Flow Reproducible

![Tool versions printed inside the container](evidence/CH00/captures/tool_versions.png)

Vivado 2025.2.1 is also installed on Windows and passed a small simulation and synthesis check (evidence/ENVIRONMENT.md).

### 0.4.2 Repository Structure: A Learning Workspace and an Engineering Record

| Folder | Content |
|---|---|
| CHxx | Answers, predictions, notebooks, models, RTL, tests, confidence check |
| requirements | Interfaces, HDS, decision records, change control, progress baseline |
| evidence | Commands, versions, hashes, logs, waveforms, captures |
| final | P0 and P1 ledger, used on Day 4 |
| common | Shared scripts |

## 0.5 The Document Hierarchy You Will Learn to Use

### 0.5.2 First Experiment: One Gate, End to End

![Logic diagram: the gate and the reference model receive the same inputs](evidence/CH00/captures/logic_diagram.png)

| a | b | y expected | y observed |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 1 | 0 | 0 |
| 1 | 0 | 0 | 0 |
| 1 | 1 | 1 | 1 |

Chain: requirement, table, RTL, testbench, model, simulation, result. The model (CH00/model/and_model.py) does not copy the RTL.

## 0.6 PASS-FAIL-PASS: Prove That the Test Can Detect a Defect

| Step | Design | Result |
|---|---|---|
| 1 | y = a AND b | PASS |
| 2 | Defect: y = a OR b | FAIL at a=0, b=1, y=1, expected 0 |
| 3 | Repaired, identical to the original | PASS |

![PASS-FAIL-PASS run with the book's commands](evidence/CH00/captures/pass_fail_pass.png)

### 0.6.1 Waveforms Are for Diagnosis, Not for Declaring Correctness

![GTKWave capture of the clean gate: y is 1 only when a and b are 1](evidence/CH00/captures/gtkwave_clean.png)

![GTKWave capture of the defective gate](evidence/CH00/captures/gtkwave_defect.png)

![Annotated waveform of the defective gate](evidence/CH00/waves/CH00 AND gate_defect1.png)

## 0.7 Exercises Without a Single Correct Output

### 0.7.1 The Chapter Artifact Contract

| Artifact | Location |
|---|---|
| Concept notebooks | Notebook folder, Chapters 1 to 6 |
| Interface tables | requirements/interfaces |
| RTL and self-checking testbenches | rtl and tb folder of every chapter |
| Assertions | sva folder, Chapters 2 to 6 |
| Defect campaign | evidence/CHxx/defects.csv |
| ISA exercises | answers.md, Chapters 1 to 6 |
| Engineering decisions | requirements/adr |
| Progress record | requirements/progress_baseline.md |
| Evidence manifest | ip_manifest.md of every chapter |
| Confidence check | confidence_check.md of every chapter (OPEN) |

### 0.7.2 Interface Freeze and Change Control

| Frozen interface | Used unchanged by |
|---|---|
| ALU ports and operation codes (Chapter 4) | Chapters 5 and 6 |
| Register-file ports and timing (Chapter 5) | Chapter 6 |

Changes to tests, models and designs on Day 1 are listed in requirements/change_control.md.

## 0.9 Chapter-by-Chapter Roadmap

### 0.9.1 Chapter 0 Mini-Project: Reproducible Engineering Baseline

| Part | Task | Result | Evidence |
|---|---|---|---|
| Environment | Install the tools and record versions | PASS | evidence/CH00/tool_versions.txt |
| Environment | Create the repository and commit a clean baseline | PASS | Git commit 05c0bed |
| Executable evidence | AND gate PASS, OR defect FAIL, repair PASS | PASS | evidence/CH00/pass_fail_pass.log |
| Documentation | README with setup and run commands | PASS | README.md |
| Documentation | Logs | PASS | evidence/CH00/regression.log |
| Documentation | One-page notebook entry | PASS | CH00/engineering_notebook.md |
| Documentation | ai_review record, if used | PASS | ai_review/day1.md |
| Documentation | Open environment limitations | PASS | CH00/open_limitations.md |
| Independent reproduction | Repeat from a clean checkout with the README only | PASS | evidence/DAY1/clean_reproduction.log |

Chapter 0 checks (two simulators, lint and synthesis): 8 of 8 PASS, listed in evidence/CH00/results.csv.

All of Day 1 was also repeated from a clean copy (revision 3faaa27) in two new containers on the same PC, not by a second person. Later commits changed only the report, its pictures and supporting documents.

| Clean copy, Chapters 0 to 6 | Result |
|---|---|
| Clean checks (two simulators, lint, synthesis) | 132 of 132 PASS |
| Injected defects detected, then repaired | 75 of 75 |
| Notebooks executed | 29 of 29 PASS |
| Assembler cross-check | 610 of 610 equal |

## 0.10 Engineering Decision: What Counts as Done?

A block is done when the interface is written, the model exists, RTL compiles and passes lint, tests and assertions pass, required defects are detected, synthesis has no unexplained warning, and limits are recorded. Chapter 0 proves one gate in simulation only, not timing, FPGA or any processor function.

### 0.10.2 Engineering Confidence Check

OPEN. Answered by the participant: 4 of 16 Yes, 12 Not yet (CH00/confidence_check.md).
