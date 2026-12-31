# CH08 written answers

## 8.6.1 Root Cause Should Name the Broken Route

| Field | Wrong value from LUI |
|---|---|
| Observed | x10 gets rs2 data |
| Expected | 0x12345000 |
| Trigger | lui x10, 0x12345 |
| Root cause | Write-back code 2 was connected to rs2 data |
| Repair | Connect code 2 to the immediate |
| Regression | PASS |

## ISA8-001: ADD vs ADDI

**Result: PASS.** x5 = 7, x12 = 11. Only the ALU-B source is different.

| Instruction | Word | ALU input B | x7 |
|---|---|---|---|
| add x7, x5, x12 | 00C283B3 | rs2 data, 11 | 18 |
| addi x7, x5, 12 | 00C28393 | Immediate, 12 | 19 |

## ISA8-002: LUI vs AUIPC

**Result: PASS.** PC = 0x100. Both use the U immediate 0x12345000.

| Instruction | Word | Route | x10 |
|---|---|---|---|
| lui x10, 0x12345 | 12345537 | Immediate straight to rd | 12345000 |
| auipc x10, 0x12345 | 12345517 | PC + immediate through the ALU | 12345100 |

## ISA8-003: JAL Link vs Target

**Result: PASS.** jal x1, +32 at PC 0x200: x1 = 0x204 and next PC = 0x220. Two different values in one cycle, so they need two paths.

## ISA8-004: Branch Has No rd Writeback

**Result: PASS.** beq x5, x12, +16, word 00C28863. Bits [11:7] hold 16, but they belong to the immediate. No register changes, taken or not.

## ISA8-005: Load/Store Boundary

**Result: PASS.** lw x10, 12(x5) and sw x12, 16(x5) need the address x5 + immediate, which this ALU can calculate. Chapter 8 cannot finish them. Missing: memory request, access size, byte enables, extension, alignment rule and a write-back source for memory data.
