# ai_review record - Day 3, Chapters 11 to 14

This record was drafted by the AI tool from the session history, at the participant's request. The participant must read it and correct anything that is wrong.

| Field | Content |
|---|---|
| Participant | PR-02 Bramantio |
| Period | 1 and 2 January 2027 |
| AI tool used | Claude, through the Claude Code desktop app |

## Main requests to the AI

| No | Request, in short |
|---|---|
| 1 | Do Day 3 with the same process as Days 1 and 2, and push |
| 2 | Add the day manifests that were missing |
| 3 | Mark the eight design decisions as accepted and correct the submitted zip files |
| 4 | Give simple lessons for the confidence checks and make a form for own predictions |
| 5 | Check the predictions, write this record and push |

## Work done with AI

| Part | What the AI did |
|---|---|
| Predictions in the CHxx folders | Wrote them and committed them before the first run |
| Design | Interfaces, HDS, RTL of the three cores, reference models and logic diagrams |
| Verification | Testbenches, assertions, injected defects, repairs, notebooks, lint and synthesis runs, comparison with the assembler and Spike |
| Documents | Written answers, document packs of Chapter 12, drafts of the eight decision records, both Word reports, day manifests, licence list |
| Repository | Commits and pushes, under the participant's name |

## Work done by the participant

| Part | What the participant did |
|---|---|
| Direction | Started Day 3 and approved the pushes |
| Review | Found that the day manifest of the 30-day WBS was missing |
| Decisions | Accepted the eight decision records |
| Submission | Uploaded the corrected Day 1 and Day 2 zip files |
| Confidence checks | Filled in all 55 statements: 26 Yes, 29 Not yet. This was done after short lessons written by the AI. The AI also suggested which statements to leave as Not yet |
| Own predictions | Filled in my_work/day3_hand_predictions.md after the lessons |

## How the AI output was checked

All of these checks were run by the AI, not by the participant.

| Check | Result |
|---|---|
| Clean runs in two simulators, lint and synthesis | 138 of 138 PASS |
| Injected defects detected, then repaired | 161 of 161 |
| Notebooks executed | 20 of 20 PASS |
| Chapter 11 program words compared with the RISC-V assembler | 209 of 209 equal |
| Chapter 11 random programs compared with Spike | 5,395 instructions, 0 differences |
| Chapters 0 to 14 repeated from a clean copy in new containers on the same PC | PASS |

## Problems found in the AI output

| Problem | Correction |
|---|---|
| Chapter 11: two testbenches had a wrong include line, and the Spike step limit was wrong | Corrected after the first run; the RTL was not changed |
| Chapter 12: the port reader failed on comments with commas, and a count made by hand was 13 instead of 12 | The reader was corrected; the wrong count stays visible in the notebook |
| Chapter 13: a testbench started without a real reset edge, and a lifetime check removed a value too early | The testbench and the check were corrected; the RTL was not changed |
| Chapter 14: an assertion also checked registers of instructions that read nothing | The assertion was corrected |
| Chapter 14: the predictions for defects 5 and 8 were incomplete | Written down in notebook NB14-004 |
| The day manifests were not made and not mentioned, so the Day 1 and Day 2 zip files were submitted without them | Manifests made for Days 1 to 3; zip files corrected |
| Coverage of Chapters 1 to 4, disassembly of the Chapter 14 programs, review notes and the licence list were missing | Added |

## Limits: not checked yet

- The participant's own predictions: questions 1, 2, 3 and 5 are all correct, and 2 of 5 cycle counts in question 4. Question 6 is not answered yet.
- The participant has not run the Day 3 tests personally.
- The reference models and the RTL come from the same AI workflow, so their agreement is weaker than an independent review. Spike and the assembler are independent of it.
- No second person has reviewed or reproduced the work.
- Not every evidence item of the exercises in Chapters 0 to 11 has been compared with the book again.
- Timing, FPGA and physical results are not claimed.
