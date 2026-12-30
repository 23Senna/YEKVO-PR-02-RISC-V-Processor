# Day 1 Closing

## WBS checklist: core work and minimum evidence

| WBS | Required | Section in this report | Status |
|---|---|---|---|
| PR-D1.00 | BIBC and evidence ladder | 0.1.2, 0.3.1 | PASS |
| PR-D1.00 | Repository and toolchain | 0.4.1, 0.4.2 | PASS |
| PR-D1.00 | Artifact contract | 0.7.1 | PASS |
| PR-D1.00 | One gate PASS-FAIL-PASS | 0.6 | PASS |
| PR-D1.00 | Baseline notebook, command, version, manifest | 0.9.1, 0.4.1 | PASS |
| PR-D1.01 | Signed and unsigned bits | 1.5.1, 1.6 | PASS |
| PR-D1.01 | Truth table, RTL, self-checking test | 1.5.1, 1.6 | PASS |
| PR-D1.01 | Delay reasoning | 1.4 | PASS |
| PR-D1.01 | Bitfield Inspector | 1.7 | PASS |
| PR-D1.02 | Mux, decoder, encoder | 2.6.1 | PASS |
| PR-D1.02 | Field Router with logic diagram | 2.7 | PASS |
| PR-D1.02 | Golden model, exhaustive and directed tests | 2.6, 2.6.1 | PASS |
| PR-D1.03 | State diagram, RTL, clock and reset trace | 3.7, 3.7.2 | PASS |
| PR-D1.03 | Assertions | 3.6.1 | PASS |
| PR-D1.04 | ALU specification and RTL | 4.5, 4.6, 4.8.1 | PASS |
| PR-D1.04 | Reference model | 4.8 | PASS |
| PR-D1.04 | ALU release candidate | 4.9 | PASS |
| PR-D1.05 | Register file RTL, x0 test, read and write trace | 5.8.2 | PASS |
| PR-D1.05 | Integration with the ALU | 5.7.2, 5.9.1 | PASS |
| PR-D1.06 | Decoder RTL and decode table | 6.4.1, 6.4.2, 6.8.3 | PASS |
| PR-D1.06 | Machine-word-to-ALU trace | 6.9.1 | PASS |
| All | Exercise tracks, 74 of 74, and mini-projects, 7 of 7 | Chapters 0 to 6 | PASS |
| All | Confidence checks, 146 statements | 0.10.2, 1.9, 2.9, 3.9.1, 4.10.2, 5.11, 6.10.3 | OPEN |

The WBS also names a challenge. Chapters 0 to 6 of the book have no item with that name.

## WBS deliverable folders

| Folder | Required | Status |
|---|---|---|
| CHxx | Answers, predictions, notebooks, models, RTL, self-checking tests | PASS |
| CHxx | Confidence check | OPEN |
| requirements | Interfaces, HDS, decision records, change control, progress baseline | PASS |
| evidence | Commands, versions, hashes, waveforms, logs, assertions, coverage, PASS, FAIL and repair PASS | PASS |
| final | P0 and P1 ledger | Due on Day 4 |

## Acceptance of BRAMANTIO-D01 (30-day WBS)

| Required | Section or evidence | Status |
|---|---|---|
| Logic diagrams | 0.5.2, 1.6, 1.7, 2.7, 3.7.2, 4.5.1, 5.2.1, 6.3 | PASS |
| RTL and testbenches | rtl and tb folder of each chapter | PASS |
| Independent models | model folder of each chapter | PASS |
| Waveforms | Under every RTL exercise and in evidence/CHxx/waves | PASS |
| manifest.json, pull request and replay by a reviewer | Done when the work is sent to the team repository | OPEN |

## Day 1 gate

| Requirement | Evidence | Status |
|---|---|---|
| Components derived from their specification | HDS and interface tables were committed before the first run of Chapters 2 to 6 | PASS |
| A machine word activates the correct ALU operation | 0x00C283B3 selects ADD and gives 18 | PASS |
| Every block has an oracle and a test that can detect a defect | 75 of 75 injected defects detected | PASS |
| Participant can explain and repeat the work | Confidence check | OPEN |

## Final clean reproduction

Two new containers cloned only the committed files (revision 3faaa27) and ran every chapter. Later commits changed only the report, its diagrams and supporting documents. This was a second environment on the same PC, not a second person.

| Item | Result |
|---|---|
| Clean checks (two simulators, lint, synthesis) | 132 of 132 PASS |
| Injected defects detected, then repaired | 75 of 75 |
| Notebooks executed | 29 of 29 PASS |
| Assembler cross-check | 610 of 610 equal |

Full log: evidence/DAY1/clean_reproduction.log.

## Open items

| Item | Needed from |
|---|---|
| Confidence checks for Chapters 0 to 6 | Participant |
| Accept or change the eight decision records | Participant |
| ai_review record (0.9.1) | Participant |
| Review and reproduction by a second person | Peer |
| Reset style: Chapter 3 uses synchronous active-high, Chapter 7 uses asynchronous active-low | Decision before Day 2 integration |
| FPGA board (main choice Arty A7-100T) for Chapter 18, ready by Day 5 | Participant |

## What Day 1 does not prove

- No timing, FPGA, ASIC or silicon result.
- No complete instruction execution: there is no program counter, memory access or write-back yet.
- Random and boundary tests cannot cover every 32-bit input.
