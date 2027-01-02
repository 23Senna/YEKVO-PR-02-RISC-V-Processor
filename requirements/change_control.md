# Change control

A frozen interface changes only with a decision record, a reason, updated models, RTL, tests and documents, and a full regression.

## Frozen interfaces

| Interface | Frozen in | Used unchanged by | Changes after freeze |
|---|---|---|---|
| ALU ports and operation codes 0 to 9 | Chapter 4 | Chapters 5 and 6 | None |
| Register-file ports and read/write timing | Chapter 5 | Chapter 6 | None |
| Field, immediate and decoder outputs | Chapter 6 | First use on Day 2 | None |

## Changes made during Day 1

| Chapter | Change | Reason | Revision |
|---|---|---|---|
| 1 | Input names of execute_allowed corrected in the notebook | They differed from the book | 79ac8ac |
| 3 | Illegal-state injections in the test vectors moved one cycle away from resets | The test, not the design, broke the reset assertion | b64b8c1 |
| 6 | Unused opcode bits documented in the immediate generator | Lint warning; the behaviour is the same | 46e5009 |
| 0 | Independent model and second testbench added | Required by the 30-day WBS | 4980101 |
| 2 | The index-31 decoder defect limited to the 32-output size | In the smaller decoder the defect also changed another index | 2911723 |
| All | Regression script: result table, saved traces, source revision in the log, defects with several edits, zero cells reported as 0 | Better records; pass and fail rules did not change | a10735f, 652a413, b64b8c1, f412a84, 46e5009 |

No design or testbench needed a correction to pass a test.

## Days 2 and 3

| Interface | Frozen in | Used unchanged by | Changes after freeze |
|---|---|---|---|
| PC, branch compare, control flow | Chapter 7 | Chapters 8 to 18 | None |
| Operand and write-back selectors | Chapter 8 | Chapters 9 to 18 | None |
| Control unit | Chapter 9 | Chapters 10 to 18 | None |
| Memory decode, load and store units | Chapter 10 | Chapters 11 to 18 | None |
| Status and commit logic | Chapter 11 | Chapters 13 to 18 | None |
| Pipeline registers and bundles | Chapter 14 | Chapters 15 to 18 | None |

## Day 4

| Interface | Frozen in | Used unchanged by | Changes after freeze |
|---|---|---|---|
| Core boundary revision 1.0 | Chapter 17 | Chapter 18 | None |
| Memory map and UART registers | Chapter 18 | - | None |

| Chapter | Change | Reason | Revision |
|---|---|---|---|
| 17 | One memory port, store in MEM instead of WB (ADR-CH17-001) | A real memory has one data port | 107c96b |
| 17 | Two defect definitions in the test list corrected | One did not compile, one used programs that cannot show it | 4dec006 |
| 18 | Package values used through local names | Yosys does not read an import inside a module | a224fe9 |
| 18 | RAM contents of the address test changed | The first run did not detect one defect, because the words were 0 | a224fe9 |
| 18 | RAM assertion is off during reset; board test starts after the first clock edge | The test loads the RAM during reset; flip-flops are unknown in simulation before the first edge | a224fe9 |
| All | run.py: a test may ask for lint without synthesis | The board tops are synthesized by CH18/fpga/build.sh | a224fe9 |
| 18 | Arty A7-100T built with Vivado | Earlier files said that Vivado is not installed. That was wrong: it is on drive E (evidence/ENVIRONMENT.md) | This commit |

No function of the RTL needed a correction to pass a test.

### Commit numbers of 2 January 2027

GitHub refuses files over 100 MB. Before the first push of Day 4, the commits from Chapter 16 on were written again with the large wave files packed as .vcd.gz. Nothing else in the commits changed. Dates and messages are the original ones. The commit numbers in this file and in the regression logs of Chapters 15, 17 and 18 were corrected.

| Number at the time of the run | Number now |
|---|---|
| 7efac28 | 7fe640d |
| 25c2f49 | 107c96b |
| 2d3544f | 4dec006 |
| 623c859 | 967c8dd |
| 2b3a4aa | 311f17d |
| 50952e9 | a224fe9 |
| 2c444c3 | c771b28 |
| 5987754 | 5e5e158 |
| 67fbcb4 | 61b6664 |
| 847a189 | d8d0300 |
| 0cddb7a | 19679e5 |
| 0a5e7e2 | f984058 |
