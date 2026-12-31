# ai_review record - Day 2, Chapters 7 to 10

This record was drafted by the AI tool from the session history, at the participant's request. The participant must read it and correct anything that is wrong.

| Field | Content |
|---|---|
| Participant | PR-02 Bramantio |
| Period | 31 December 2026 |
| AI tool used | Claude, through the Claude Code desktop app |

## Main requests to the AI

| No | Request, in short |
|---|---|
| 1 | Do Day 2 with the same process as Day 1 |
| 2 | Change the report title to the WBS title, mark the seven design decisions as accepted, and push |
| 3 | Give simple lessons for the confidence checks and make a form for own predictions |
| 4 | Put the confidence counts in the report and push |
| 5 | Check the predictions and fill in what is left |

## Work done with AI

| Part | What the AI did |
|---|---|
| Predictions in the CHxx folders | Wrote them and committed them before the first run |
| Design | Interfaces, HDS, RTL, reference models and logic diagrams |
| Verification | Testbenches, assertions, injected defects, repairs, notebooks, lint and synthesis runs, comparison with the assembler and Spike |
| Documents | Written answers, drafts of the seven decision records, both Word reports |
| Repository | Commits and pushes, under the participant's name |

## Work done by the participant

| Part | What the participant did |
|---|---|
| Direction | Started Day 2, chose the report title and asked for the pushes |
| Decisions | Accepted the seven decision records after a one-line explanation of each by the AI |
| Confidence checks | Filled in all 79 statements: 30 Yes, 49 Not yet. This was done after short lessons written by the AI |
| Own predictions | Filled in my_work/day2_hand_predictions.md after the lessons |

## How the AI output was checked

All of these checks were run by the AI, not by the participant.

| Check | Result |
|---|---|
| Clean runs in two simulators, lint and synthesis | 96 of 96 PASS |
| Injected defects detected, then repaired | 107 of 107 |
| Notebooks executed | 20 of 20 PASS |
| Predicted words compared with the RISC-V assembler | 41 of 41 equal |
| Random programs compared with Spike | 11,092 instructions, 0 differences |
| Chapters 0 to 10 repeated from a clean copy in new containers on the same PC | PASS |

## Problems found in the AI output

| Problem | Correction |
|---|---|
| Chapter 7: an assertion gave a false alarm for a reset between two clock edges | The assertion was corrected; the RTL was not changed |
| Chapter 8: one injected defect was hidden by a second guard, so the test still passed | The defect was moved to the guard of the slice and is now detected |
| Chapter 9: the first run failed in Icarus because of a file name and registers without a start value | The testbench and the random program were corrected |
| Chapter 10: the final status had no owner in the architecture matrix | The block edurv32_mem_compose was added |
| Chapter 10: notebook NB10-002 stopped with an error | One variable was corrected and the notebook was run again |
| Report: it said that all nine Chapter 9 defects were detected again in the integrated tests | Corrected to eight |

## Limits: not checked yet

- The participant's own predictions: next addresses and signed or unsigned branches are all correct, routes 4 of 6 and status 4 of 6. The load and store questions are not answered yet.
- The participant has not run the Day 2 tests personally.
- The reference models and the RTL come from the same AI workflow, so their agreement is weaker than an independent review. Spike and the assembler are independent of it.
- No second person has reviewed or reproduced the work.
- Timing, FPGA and physical results are not claimed.
