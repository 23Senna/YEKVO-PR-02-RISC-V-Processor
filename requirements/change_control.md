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
