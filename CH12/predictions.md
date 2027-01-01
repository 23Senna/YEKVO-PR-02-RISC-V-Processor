# CH12 predictions (written and committed before any CH12 run)

## Lab pack: 20 documents without names

Layers by hand: normative D07; project D01 to D06, D15, D18, D19; executable D08, D10, D16, D20; implementation D09, D17; evidence D11 to D14. File: `CH12/expected/layers.csv`.

Identity by hand: 13 documents state no revision. Current: D01, D02, D04, D05, D15. Superseded: D03. Candidate: D18. Copy: D19 of D04. File: `CH12/expected/inventory.csv`.

Contradictions by hand: reset address 0 in D02, D04, D15, D19 and 80 in D03, D06, D09, D10. This gives 4 x 4 = 16 pairs. Strobe width: 4 everywhere, no conflict. File: `CH12/expected/conflicts.csv`.

First contradiction on the way from need to test: requirements 1.1 (0) against RTL (80).

## Trace graph for HDS-CORE-023

At least one complete path from the need to evidence. Two open links: acceptance of the decision record, second-person review.

## Requirement-to-waveform matrix

25 of the 40 HDS-CORE requirements can be seen in the trace. The other 15 need other evidence. Violations: 0. Every one of the 25 has at least one case.

## Interface tables against RTL

Project tables of Chapters 2 to 11: no difference in direction or width. Port list in book section 11.4.2: four differences (mem_write_o, mem_wdata_o, mem_wstrb_o, mem_rdata_i).

## SYS12-001: waveform from HDS-RST-001 to 005 and HDS-CORE-023

Program: addi x1, x0, 0x40; sw x1, 0(x1); illegal store 0030B023. Sampled just before each rising edge.

| Cycle | rst_n | Fetch address | commit_valid | rd_we | mem_write | Word at 40 |
|---|---|---|---|---|---|---|
| 0, 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2 | 1 | 0 | 1 | 1 | 0 | 0 |
| 3 | 1 | 4 | 1 | 0 | 1 | 0 |
| 4, 5 | 1 | 8 | 0 | 0 | 0 | 40 |
| 6 | 0 | 0 | 0 | 0 | 0 | 40 |
| 7 | 1 | 0 | 1 | 1 | 0 | 40 |
| 8 (word cleared by the test; reset while sw waits) | 0 | 0 | 0 | 0 | 0 | 0 |
| 9 | 1 | 0 | 1 | 1 | 0 | 0 |
| 10 | 1 | 4 | 1 | 0 | 1 | 0 |
| 11 | 1 | 8 | 0 | 0 | 0 | 40 |

Defects: commit during reset gives the first difference in cycle 0, commit_valid. Reset address 80 gives cycle 0, fetch address. Illegal store decoded as a word store gives cycle 4, commit_valid.

## SYS12-005: unfamiliar SRAM package (only the datasheet was read)

The 17 signals have the same width in all five views. The area is the same in datasheet, timing library and layout view. The datasheet delay lies inside the range of the timing library. A_DOUT changes only after the clock edge, so the macro cannot answer in the same cycle as the Chapter 11 memory.

## DOC12-005: change of write-back code 3

39 files use the selector: 28 change, 9 are tested again, 2 frozen records get a new record.
