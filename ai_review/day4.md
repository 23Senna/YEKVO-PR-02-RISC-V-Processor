# ai_review record - Day 4, Chapters 15 to 18

This record was drafted by the AI tool from the session history, at the participant's request. The participant must read it and correct anything that is wrong.

| Field | Content |
|---|---|
| Participant | PR-02 Bramantio |
| Period | 2 January 2027 |
| AI tool used | Claude, through the Claude Code desktop app |

## Main requests to the AI

| No | Request, in short |
|---|---|
| 1 | Do Day 4 with the same process as Days 1 to 3 |
| 2 | Write the local commits again without the large wave files, and push |
| 3 | Mark the eight design decisions as accepted |
| 4 | Give short lessons for the confidence checks |
| 5 | Check the predictions, write this record and push |

## Work done with AI

| Part | What the AI did |
|---|---|
| Predictions in the CHxx folders | Wrote them and committed them before the first run |
| Design | Interfaces, HDS, RTL of the hazard core, the control core, the integrated core and the SoC, reference models, connection matrix and diagrams |
| Verification | Testbenches, assertions, injected defects, repairs, notebooks, lint and synthesis runs |
| FPGA | Board tops, constraints, builds with timing and bitstream for the Arty A7-100T and the ULX3S, simulation of the netlists |
| Documents | Written answers, drafts of the eight decision records, P0 and P1 ledgers, both Word reports, day manifest, licence list |
| Repository | Commits and pushes, under the participant's name |

## Work done by the participant

| Part | What the participant did |
|---|---|
| Direction | Started Day 4 and approved rewriting the commits and the push |
| Decisions | Accepted the eight decision records |
| Confidence checks | Filled in all 52 statements: 16 Yes, 36 Not yet. This was done after short lessons written by the AI. The AI also suggested which statements to leave as Not yet |
| Own predictions | Filled in my_work/day4_hand_predictions.md after the lessons |

## How the AI output was checked

All of these checks were run by the AI, not by the participant.

| Check | Result |
|---|---|
| Clean runs in two simulators, lint and synthesis | 174 of 174 PASS |
| Injected defects detected, then repaired | 231 of 231 |
| Notebooks executed | 15 of 15 PASS |
| Chapter 17 core compared with the models | 58,601 commits and 85,873 cycles, 0 differences |
| Chapter 18 SoC compared with the models | 10,327 commits and 3,153 requests, 0 differences |
| ULX3S timing in the tool | 56.97 MHz, 25 MHz required |
| Arty A7-100T timing in Vivado | 65.92 MHz, 25 MHz required; the routed netlist sends the text |
| Chapters 0 to 18 repeated from a clean copy in new containers on the same PC | 540 checks PASS, 574 defects detected and repaired |

## Problems found in the AI output

| Problem | Correction |
|---|---|
| Chapter 16: one block testbench did not build in Verilator | The testbench was corrected; the RTL was not changed |
| Chapter 17: two defect definitions were wrong. One did not compile, one used programs that cannot show it | Corrected, and the full run was repeated |
| Chapter 18: Yosys could not read a package import inside a module | The RTL uses local names now |
| Chapter 18: one defect was not detected, because the tested RAM words were 0 | The test uses other values now, and the defect is detected |
| Chapter 18: the number of flip-flops was predicted too high (1,694 to 1,726; found 453 and 451) | The wrong prediction stays visible in the report |
| The final folder, progress baseline, change control and code coverage of Day 4 were missing at first | Added before the first push |
| Wave files over 100 MB were committed, and GitHub refuses them | The unpushed commits were written again with packed files. The old and new commit numbers are in requirements/change_control.md |
| The files said that Vivado is not installed, although it is on drive E. The first push of Day 4 contained this error | The Arty A7-100T was built with Vivado, and the files were corrected |

## Limits: not checked yet

- The participant's own predictions: questions 1, 2, 4, 5 and 7 are all correct. Questions 3 and 6 are not answered yet.
- The participant has not run the Day 4 tests personally.
- The reference models and the RTL come from the same AI workflow, so their agreement is weaker than an independent review.
- No second person has reviewed or reproduced the work.
- No FPGA board was used, so P1 is OPEN.
- Exam G1 is not done.
- Not every evidence item of the exercises in Chapters 0 to 11 has been compared with the book again.
- ASIC timing and physical results are not claimed.
