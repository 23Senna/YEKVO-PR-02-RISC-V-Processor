# Day 3 Closing

## WBS checklist: core work and minimum evidence

| WBS | Required | Section in this report | Status |
|---|---|---|---|
| PR-D3.11 | Core RTL | 11.3.3, 11.8.3 | PASS |
| PR-D3.11 | Architectural trace | 11.6, 11.8.3 | PASS |
| PR-D3.11 | Cumulative regression | evidence/DAY3/clean_reproduction.log | PASS |
| PR-D3.12 | Documentation baseline | 12.8.3 | PASS |
| PR-D3.12 | Requirement-to-waveform matrix | 12.6.2 | PASS |
| PR-D3.12 | First contradiction | 12.6.1, 12.9.2 | PASS |
| PR-D3.13 | Multi-cycle RTL, state and commit trace, two-oracle comparison | 13.3.1, 13.6.3, 13.9.3 | PASS |
| PR-D3.14 | Pipeline RTL, stage diagram, schedule and commit oracle | 14.3.1, 14.6.3, 14.6.4, 14.8.3 | PASS |
| All | Exercise tracks, 57 of 57, and mini-projects, 2 of 2 | Chapters 11 to 14 | PASS |
| All | Confidence checks, 55 statements | 11.10.2, 12.9.3, 13.10.4, 14.12.1 | OPEN |

## Gate Day 3

| Condition | Evidence | Status |
|---|---|---|
| Single-cycle, multi-cycle and pipeline are compared by the same architectural effects | 14.9.4 | PASS |
| The basic pipeline is not called hazard-complete | 14.2.4, 14.12.2 | PASS |
| Claims stay inside the support and tests of Chapter 14 | 14.8.2, 14.8.3, 14.11.3 | PASS |

## Acceptance of BRAMANTIO-D03 (30-day WBS)

| Required | Section or evidence | Status |
|---|---|---|
| Core models | 11.4.3, 13.6.3, 14.6.3, 14.6.4 | PASS |
| Commit traces | 11.6, 13.9.3, 14.11 | PASS |
| Tests of Chapters 11 to 14 | 11.8, 12.9.2, 13.9.2, 14.8 | PASS |
| manifest.json | evidence/bramantio/day-03/manifest.json | OPEN |

The manifest is filled in. It stays OPEN because the WBS allows PASS only after a reviewer has repeated the tests.

## Open items

| Item | Needed from |
|---|---|
| Confidence checks of Chapters 11 to 14, 55 statements | Participant |
| Acceptance of the eight decision records ADR-CH11 to ADR-CH14 | Participant |
| Oral defense, 12.9.2 | Participant |
| Pull request to the team repository | Participant |
| Review and replay of the tests by a second person | Peer |
| Dependencies between instructions, and removal of wrong-path instructions | Chapters 15 and 16 |
