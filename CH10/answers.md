# CH10 written answers

## 10.7.4 Root Cause Must Name the Broken Responsibility

| Field | LBU gives a negative value |
|---|---|
| Observed | FFFFFF80 |
| Expected | 00000080 |
| Trigger | lbu x7, 1(x5), byte 80 |
| Root cause | The load unit ignored the unsigned control. Address, memory and byte selection were correct. |
| Violated requirement | HDS-MEM-010 |
| Repair | Fill with zeros when the load is unsigned |
| Regression | PASS |

## ISA10-001: LB vs LBU

**Result: PASS.** The byte 80 is loaded from 0(x5).

| Instruction | Word | funct3 | Result | As a number |
|---|---|---|---|---|
| lb x10, 0(x5) | 00028503 | 000 | FFFFFF80 | -128 |
| lbu x11, 0(x5) | 0002C583 | 100 | 00000080 | 128 |

## ISA10-002: LH vs LHU

**Result: PASS.** The halfword 8000 is loaded from 2(x5).

| Instruction | Word | funct3 | Result | As a number |
|---|---|---|---|---|
| lh x10, 2(x5) | 00229503 | 001 | FFFF8000 | -32,768 |
| lhu x11, 2(x5) | 0022D583 | 101 | 00008000 | 32,768 |

## ISA10-003: SB Byte-Lane Sweep

**Result: PASS.** sb x6, n(x5) with x6 = A1B2C3D4 and an empty memory word. Only D4 is stored.

| n | Strobe | Memory word |
|---|---|---|
| 0 | 0001 | 000000D4 |
| 1 | 0010 | 0000D400 |
| 2 | 0100 | 00D40000 |
| 3 | 1000 | D4000000 |

## ISA10-004: Alignment Boundary

**Result: PASS.** All words are valid instructions. Only the address decides.

| Offset | LH | LW | SW |
|---|---|---|---|
| 0 | Accepted | Accepted | Accepted |
| 1 | Misaligned | Misaligned | Misaligned |
| 2 | Accepted | Misaligned | Misaligned |
| 3 | Misaligned | Misaligned | Misaligned |

## ISA10-005: Load to x0 Still Reads Memory

**Result: PASS.** lw x0, 0(x5), word 0002A003: the read request is 1 and the memory gives A1B2C3D4, but x0 stays 0. A real device may react to a read, so the read may not disappear.
