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
| All | Confidence checks: 27 of 146 Yes, 119 Not yet | 0.10.2, 1.9, 2.9, 3.9.1, 4.10.2, 5.11, 6.10.3 | OPEN |

The WBS also names a challenge. Chapters 0 to 6 of the book have no item with that name.

## Acceptance of BRAMANTIO-D01 (30-day WBS)

| Required | Section or evidence | Status |
|---|---|---|
| Logic diagrams | 0.5.2, 1.6, 1.7, 2.7, 3.7, 3.7.2, 4.5.1, 5.2.1, 6.3 | PASS |
| RTL and testbenches | rtl and tb folder of each chapter | PASS |
| Independent models | model folder of each chapter | PASS |
| Waveforms | Under every RTL exercise and in evidence/CHxx/waves | PASS |
| manifest.json, pull request and replay by a reviewer | Done when the work is sent to the team repository | OPEN |

## Open items

| Item | Needed from |
|---|---|
| 119 confidence statements still Not yet, Chapters 0 to 6 | Participant |
| Accept or change the eight decision records | Participant |
| ai_review record (0.9.1) | Participant |
| Review and reproduction by a second person | Peer |
| Reset style: Chapter 3 uses synchronous active-high, Chapter 7 uses asynchronous active-low | Decision before Day 2 integration |
| FPGA board (main choice Arty A7-100T) for Chapter 18, ready by Day 5 | Participant |
