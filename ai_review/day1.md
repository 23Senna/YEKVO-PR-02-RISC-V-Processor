# ai_review record - Day 1, Chapters 0 to 6

This record was drafted by the AI tool from the session history, at the participant's request. The participant must read it and correct anything that is wrong.

| Field | Content |
|---|---|
| Participant | PR-02 Bramantio |
| Period | 29 to 31 December 2026 |
| AI tool used | Claude, through the Claude Code desktop app |

## Main requests to the AI

| No | Request, in short |
|---|---|
| 1 | Read the book and the 4-day WBS, list what Days 1 to 4 need, and install the open-source tools |
| 2 | Do all Day 1 work and capture everything the WBS asks for |
| 3 | Write a simple Word report, also in Indonesian |
| 4 | Check whether the new 30-day WBS and the mentor's repository change the Day 1 work |
| 5 | Use the exact book section names and check the report against the WBS |
| 6 | Shorten the report, add the missing diagram and waveforms, justify the text |
| 7 | Put the work in the participant's repository |
| 8 | Explain the chapters simply for the confidence checks |

## Work done with AI

| Part | What the AI did |
|---|---|
| Environment | Installed and checked the container tools, recorded the versions |
| Predictions | Wrote them and committed them before the first run |
| Design | Interfaces, HDS, RTL, reference models and logic diagrams |
| Verification | Testbenches, assertions, injected defects, repairs, notebooks, lint and synthesis runs |
| Documents | Written answers, drafts of the eight decision records, both Word reports |
| Repository | Commits and pushes, under the participant's name |

## Work done by the participant

| Part | What the participant did |
|---|---|
| Setup | Vivado was already installed; accepted the Docker terms and signed in; created the GitHub repository |
| Direction | Set the scope, dates and report format, and asked for corrections after reading the report |
| Decisions | Accepted the eight decision records after a short explanation by the AI |
| Confidence checks | Filled in all 146 statements: 27 Yes, 119 Not yet. The 27 were answered after short lessons written by the AI |

## How the AI output was checked

All of these checks were run by the AI, not by the participant.

| Check | Result |
|---|---|
| Clean runs in two simulators, lint and synthesis | 132 of 132 PASS |
| Injected defects detected, then repaired | 75 of 75 |
| Notebooks executed | 29 of 29 PASS |
| Encodings compared with the RISC-V assembler | 610 of 610 equal |
| Repeat from a clean copy in new containers on the same PC | PASS |

## Problems found in the AI output

| Problem | Correction |
|---|---|
| Two hexadecimal values for NB5-003 were wrong in the report | Replaced with the values from the notebook |
| Two Chapter 3 tests injected an illegal state directly after reset, so an assertion failed | The tests were corrected; the design and the assertion were not changed |
| The change-control list missed some script changes and named a wrong file | List completed and corrected |

## Limits: not checked yet

- The participant worked out part of the Day 1 predictions by hand on 31 December 2026, after the short AI lessons. All answers given were correct. SLT, SLTU, SRA and the decode of 0x00C283B3 are not answered yet.
- The participant ran the Chapter 0 AND gate test personally on 31 December 2026: PASS, exit code 0. The other tests were run only by the AI.
- The reference models and the RTL come from the same AI workflow, so their agreement is weaker than an independent review.
- Parts of the RTL closely follow the listings in the book.
- No second person has reviewed or reproduced the work.
- Timing, FPGA and physical results are not claimed.
