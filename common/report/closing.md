# Day 1 Closing

## Minimum evidence required by the WBS

| WBS | Required | Location |
|---|---|---|
| PR-D1.00 | Notebook, command, version, manifest | CH00, evidence/CH00, README.md |
| PR-D1.01 | Truth table, RTL, self-checking test, delay reasoning | CH01, sections 1.3 to 1.6 |
| PR-D1.02 | Logic diagram, RTL, golden model, exhaustive and directed tests | CH02, sections 2.3 to 2.7 |
| PR-D1.03 | State diagram, RTL, clock and reset trace, assertions | CH03, sections 3.3 to 3.7 |
| PR-D1.04 | ALU specification, RTL, reference model, release candidate | CH04, sections 4.2 to 4.8 |
| PR-D1.05 | Register file RTL, x0 test, read and write trace, integration | CH05, sections 5.2 to 5.8 |
| PR-D1.06 | Decoder RTL, decode table, machine-word-to-ALU trace | CH06, sections 6.3 to 6.9 |

## Day 1 gate

| Requirement | Evidence | Status |
|---|---|---|
| Components derived from their specification | HDS and interface tables were committed before the first run of Chapters 2 to 6 | PASS |
| A machine word activates the correct ALU operation | 0x00C283B3 selects ADD and gives 18 | PASS |
| Every block has an oracle and a test that can detect a defect | 74 of 74 injected defects detected | PASS |
| Participant can explain and repeat the work | Confidence checks, 146 statements | OPEN |

## Final clean reproduction

Two new containers cloned only the committed files (revision 738492c) and ran every chapter. Later commits changed only the report, diagrams and waveform pictures. This was a second environment on the same PC, not a second person.

| Item | Result |
|---|---|
| Clean checks (two simulators, lint, synthesis) | 128 of 128 PASS |
| Injected defects detected, then repaired | 74 of 74 |
| Notebooks executed | 29 of 29 PASS |
| Assembler cross-check | 610 of 610 equal |

Full log: evidence/DAY1/clean_reproduction.log.

## Open items

| Item | Needed from |
|---|---|
| Confidence checks for Chapters 0 to 6 | Participant |
| Accept or change the eight decision records | Participant |
| Review and reproduction by a second person | Peer |
| Reset style: Chapter 3 uses synchronous active-high, Chapter 7 uses asynchronous active-low | Decision before Day 2 integration |
| FPGA board for Day 4 (Chapter 18) | Participant |

## What Day 1 does not prove

- No timing, FPGA, ASIC or silicon result.
- No complete instruction execution: there is no program counter, memory access or write-back yet.
- Random and boundary tests cannot cover every 32-bit input.
