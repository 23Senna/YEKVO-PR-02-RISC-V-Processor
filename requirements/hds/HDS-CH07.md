# HDS CH07 Program counter and control flow

| ID | Requirement (summary of the book's table) | Test | Assertion |
|---|---|---|---|
| HDS-PC-001 | 32-bit PC state | RTL7-001 | - |
| HDS-PC-002 | Reset value 0 | RTL7-001 | a_reset_zero |
| HDS-PC-002A | Asynchronous active-low reset; reset release is outside this chapter | RTL7-001 | a_reset_zero |
| HDS-PC-003 | Without a redirect, next PC = PC + 4 | RTL7-003, RTL7-005 | a_default |
| HDS-CF-001 | BEQ and BNE compare for equality | RTL7-002 | - |
| HDS-CF-002 | BLT and BGE compare signed | RTL7-002 | - |
| HDS-CF-003 | BLTU and BGEU compare unsigned | RTL7-002 | - |
| HDS-CF-004 | Taken branch target = PC + B immediate | RTL7-003, RTL7-005 | - |
| HDS-CF-005 | JAL target = PC + J immediate | RTL7-003, RTL7-005 | - |
| HDS-CF-006 | JALR target = (rs1 + I immediate) with bit 0 cleared | RTL7-003, RTL7-005 | a_jalr_bit0 |
| HDS-CF-007 | Link = PC + 4 | RTL7-003, RTL7-005 | a_link |
| HDS-CF-008 | A branch that is not taken selects PC + 4 | RTL7-003, RTL7-005 | a_default |
| HDS-CF-009 | The redirect target is checked for a multiple of 4 | RTL7-003 | a_misaligned |
| HDS-CF-010 | Misalignment is reported, not handled as a trap | RTL7-005 | a_hold |
| HDS-CF-011 | Unsupported function field gives illegal | RTL7-002, RTL7-003 | a_illegal |
| HDS-CF-012 | More than one class gives illegal | RTL7-003 | a_overlap |
| HDS-CF-013 | Chapters 4 to 6 do not change | RTL7-004 uses the original files | - |

## Project choices where the book leaves room

- When illegal_o is 1, branch_taken_o is 0. The book's Python sketch and its RTL listing differ for overlapping classes; the Python behaviour is used here.
- In the integration slice the PC keeps its value for an illegal or misaligned transition. This is a test-harness rule, not a trap. See ADR-CH07-001.
