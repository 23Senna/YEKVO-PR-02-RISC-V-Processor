# CH07 written answers

## 7.7.2 A Representative Root-Cause Record

| Field | Branch goes to the wrong address |
|---|---|
| Observed | beq at 0x0C goes to 0x18 |
| Expected | 0x14 |
| Trigger | Any taken branch with an offset |
| Root cause | The target used PC + 4 as its base |
| Repair | Use the current PC |
| Regression | PASS |

## ISA7-001: Backward Loop Branch

**Result: PASS.** bne x5, x6, -8 at PC 0x108, word FE629CE3.

| Condition | Next PC |
|---|---|
| x5 = 1, x6 = 0 | 0x100, the loop repeats |
| x5 = x6 | 0x10C, the loop ends |

## ISA7-002: BLT versus BLTU

**Result: PASS.** x10 = FFFFFFFF, x11 = 1, offset +16, PC 0x100.

| Instruction | Word | x10 is read as | Next PC |
|---|---|---|---|
| blt x10, x11, +16 | 00B54863 | -1 | 0x110, taken |
| bltu x10, x11, +16 | 00B56863 | 4,294,967,295 | 0x104, not taken |

## ISA7-003: JAL Link

**Result: PASS.** jal x1, +32 at PC 0x200, word 020000EF: target 0x220, link 0x204. The link is the address after the jump, not the target.

## ISA7-004: JALR Return-Like Case

**Result: PASS.** jalr x0, 4(x1) with x1 = 0x1001, word 00408067: sum 0x1005, target 0x1004. rd = x0, so no link is kept.

## ISA7-005: Misaligned Redirect Evidence Is Not Trap Commit

**Result: PASS.** jal x0, +6 at PC 0x4C, word 0060006F: candidate 0x52 is not a multiple of 4. The slice only reports it and keeps the PC. No trap register exists yet. Spike, which has traps, raises an address-misaligned exception for the same case.
