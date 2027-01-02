# Day 4 Closing

## WBS checklist: core work and minimum evidence

| WBS | Required | Section in this report | Status |
|---|---|---|---|
| PR-D4.15 | Dependency oracle | 15.2.1, 15.5.3, 15.7.1 | PASS |
| PR-D4.15 | Hazard RTL, directed tests and repair | 15.7.2, 15.8.1, 15.10.1 | PASS |
| PR-D4.16 | Wrong-path side-effect tests, token trace | 16.6, 16.7, 16.9.3 | PASS |
| PR-D4.16 | Cumulative regression | evidence/DAY4/clean_reproduction.log | PASS |
| PR-D4.17 | Frozen core boundary, RTL hierarchy | 17.4, 17.5.2 | PASS |
| PR-D4.17 | Connection matrix, HDS-PI-001 to 050, golden program | 17.3, 17.9.3 | PASS |
| PR-D4.17 | P0 evidence package | 17.10 | PASS |
| PR-D4.18 | Integration tests, UART decode mutation | 18.10.1 | PASS |
| PR-D4.18 | Synthesis, timing, bitstream | 18.10.1 | PASS for ULX3S; Arty: synthesis only |
| PR-D4.18 | Board evidence | 18.11 | OPEN |
| All | Exercise tracks, 45 of 46 (EVID17-001 needs a second person) | Chapters 15 to 18 | OPEN |
| All | Confidence checks | 15.11.3, 16.11, 17.10.3, 18.12 | OPEN |

## P0 - Processor Integration

| Group | Evidence | Status |
|---|---|---|
| Contracts and connections | 17.1.2, 17.2, 17.3, 17.4 | PASS |
| RTL and behaviour | 17.5, 17.6, 17.9.3 | PASS |
| Verification | 17.7, 17.8 | PASS |
| Provenance | 17.9.2, CH17/docs/package_manifest.csv | PASS |
| Second-person review | CH17/docs/review_checklist.md | OPEN |

## P1 - FPGA SoC Integration

| Group | Evidence | Status |
|---|---|---|
| SoC contracts | 18.3, 18.4, 18.6, 18.10.1 | PASS |
| FPGA implementation | 18.8, 18.10.1 | PASS for ULX3S; OPEN for Arty A7-100T |
| Physical observation | 18.11 | OPEN |

P1 stays OPEN because no board was used. All conditions: final/P0_ledger.csv and final/P1_ledger.csv.

## Gate Day 4

| Condition | Evidence | Status |
|---|---|---|
| P0 is finished if all integration conditions are met | 17.10.4 | PASS, second-person review OPEN |
| P1 is PASS only with all physical FPGA evidence | 18.11 | OPEN |
| Claims without proof are listed as OPEN | 18.11 | PASS |

## Acceptance of BRAMANTIO-D04 (30-day WBS)

| Required | Section or evidence | Status |
|---|---|---|
| Evidence for core and FPGA separated | evidence/CH17, evidence/CH18/fpga | PASS |
| New test cases, Chapters 15 to 18 | 15.10.1, 16.9.3, 17.7.2, 18.10.1 | PASS |
| Exam G1: knowledge, skill, defense | - | OPEN |
| manifest.json | evidence/bramantio/day-04/manifest.json | OPEN |

The manifest stays OPEN until a reviewer has repeated the tests.

## Open items

| Item | Needed from |
|---|---|
| Confidence checks, Chapters 15 to 18 | Participant |
| Exam G1 | Participant, mentor |
| Board, and the Vivado build for the Arty A7-100T | Participant, team |
| Pull request to the team repository | Participant |
| Review and replay of the tests by a second person | Peer |
| Events from outside the program, traps and interrupts | Chapter 19 |
