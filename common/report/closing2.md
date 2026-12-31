# Day 2 Closing

## WBS checklist: core work and minimum evidence

| WBS | Required | Section in this report | Status |
|---|---|---|---|
| PR-D2.07 | Control-flow RTL | 7.3.3, 7.9.3 | PASS |
| PR-D2.07 | Branch and jump trace | 7.8, 7.10.1 | PASS |
| PR-D2.07 | Target oracle | 7.4.2 | PASS |
| PR-D2.08 | Datapath diagram | 8.2 | PASS |
| PR-D2.08 | Signal ownership | 8.2 | PASS |
| PR-D2.08 | Cycle trace | 8.6.2 | PASS |
| PR-D2.09 | Control table and RTL | 9.2.3, 9.8.2 | PASS |
| PR-D2.09 | Expected commit | 9.7, 9.7.1 | PASS |
| PR-D2.09 | Non-memory core slice | 9.7 | PASS |
| PR-D2.10 | Memory RTL driven by the HDS | 10.4.4, 10.8.4 | PASS |
| PR-D2.10 | Independent expected bytes | 10.5.1, 10.8.3 | PASS |
| PR-D2.10 | Load and store trace | 10.9.1 | PASS |
| All | Exercise tracks, 56 of 56, and mini-projects, 4 of 4 | Chapters 7 to 10 | PASS |
| All | Confidence checks, 79 statements | 7.11.3, 8.10.2, 9.10.2, 10.10.2 | OPEN |

## Gate Day 2

| Condition | Evidence | Status |
|---|---|---|
| Legal instructions give the expected register and memory effect | 9.7, 10.8.4, 10.9.1 | PASS |
| Instructions outside the profile are not counted as supported | 9.2, 9.7.1 | PASS |
| Byte, halfword and word are tested | 10.6.3, 10.6.4, 10.7.2 | PASS |

## Open items

| Item | Needed from |
|---|---|
| 79 confidence statements, Chapters 7 to 10 | Participant |
| Acceptance of seven decision records | Participant |
| Review and reproduction by a second person | Peer |
| manifest.json and pull request to the team repository | Participant |
