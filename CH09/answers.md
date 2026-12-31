# CH09 written answers

## 9.6.3 Root Cause Should Name the Decision That Was Wrong

| Field | ADDI gives a wrong result |
|---|---|
| Observed | ALU input B is rs2 data |
| Expected | ALU input B is the I immediate |
| Trigger | addi x1, x0, 1 |
| Root cause | The ALU-B selector stayed 0 for OP-IMM. The ALU itself was correct. |
| Violated requirement | HDS-CTL-005 |
| Repair | Set the selector to 1 for OP-IMM |
| Regression | PASS |

## ISA9-001: ADD vs ADDI

**Result: PASS.** add x7, x5, x12 and addi x7, x5, 12 differ in one control: the ALU-B selector is 0 for ADD and 1 for ADDI. With x5 = 7 and x12 = 11 the results are 18 and 19.

## ISA9-002: LUI vs AUIPC

**Result: PASS.** PC = 0x100, immediate 0x12345000. LUI writes 0x12345000 (WB = 2). AUIPC writes 0x12345100 (A = 1, B = 1, WB = 0).

## ISA9-003: JAL vs JALR

**Result: PASS.**

| Instruction at PC 0x100 | Word | Immediate | Base | Next PC | Link |
|---|---|---|---|---|---|
| jal x1, +32 | 020000EF | J | PC | 0x120 | 0x104 |
| jalr x1, 8(x5), x5 = 0x1001 | 008280E7 | I | rs1 | 0x1008 | 0x104 |

## ISA9-004: Branch Has Bits in rd Position but No rd

**Result: PASS.** beq x5, x12, +16, word 00C28863: bits [11:7] = 16, but x16 is not written, because the write enable is 0 for BRANCH.

## ISA9-005: LOAD Is Valid but Deferred

**Result: PASS.** lw x10, 12(x5), word 00C2A503, is valid RV32I. Status is deferred and nothing changes. Chapter 10 must add the memory request, access size, extension, alignment rule and write-back path.
