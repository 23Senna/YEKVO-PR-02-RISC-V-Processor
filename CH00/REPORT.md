# Chapter 0 - Reproducible Engineering Baseline (PR-D1.00)

**Goal.** Show that the environment can compile, run, fail when expected, and recover.

## 0.1 Work completed

| Task from the book | Result | Evidence |
|---|---|---|
| Install tools and record versions | PASS | evidence/CH00/tool_versions.txt |
| Create the repository and commit a clean baseline | PASS | Git commit "Clean environment baseline" |
| AND gate, PASS-FAIL-PASS | PASS | evidence/CH00/pass_fail_pass.log |
| Independent model of the gate, compared with the RTL | PASS | CH00/model/and_model.py |
| README with setup and run commands | PASS | README.md |
| One-page notebook entry | PASS | CH00/engineering_notebook.md |
| Open limitations | PASS | CH00/open_limitations.md |
| Reproduce from a clean checkout | PASS | evidence/DAY1/clean_reproduction.log |

## 0.2 Tool versions

![Tool versions printed inside the container](evidence/CH00/captures/tool_versions.png)

Vivado 2025.2.1 is also installed on Windows and passed a small simulation and synthesis check (evidence/ENVIRONMENT.md).

## 0.3 AND-gate experiment

![Logic diagram: the gate and the reference model receive the same inputs](evidence/CH00/captures/logic_diagram.png)

Prediction: with the OR defect, the first failure is at a=0, b=1. Observed: the same.

| Step | Design | Result |
|---|---|---|
| 1 | y = a AND b | PASS |
| 2 | Defect: y = a OR b | FAIL at a=0, b=1, y=1, expected 0 |
| 3 | Repaired, identical to the original | PASS |

![PASS-FAIL-PASS run with the book's commands](evidence/CH00/captures/pass_fail_pass.png)

![GTKWave capture of the clean gate: y is 1 only when a and b are 1](evidence/CH00/captures/gtkwave_clean.png)

![GTKWave capture of the defective gate](evidence/CH00/captures/gtkwave_defect.png)

![Annotated waveform of the defective gate](evidence/CH00/waves/CH00 AND gate_defect1.png)

## 0.4 Other checks

{{csv evidence/CH00/results.csv}}

## 0.5 Clean reproduction

A new container cloned only the committed files, ran the README command and got the same result: 8 of 8 clean checks passed, and the defect was detected by both testbenches and repaired. This was a second environment on the same PC, not a second person.

## 0.6 Limits

This proves the behaviour of one gate in simulation. It does not prove timing, FPGA behaviour or any processor function.
