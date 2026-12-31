# HDS CH08 Single-cycle datapath

| ID | Requirement (summary of the book's table) | Test | Assertion |
|---|---|---|---|
| HDS-DP-001 | Sources come from the Chapter 5 read ports | RTL8-004 | - |
| HDS-DP-002 | ALU-A code 0 = rs1, code 1 = PC | RTL8-001 | a_a_rs1, a_a_pc |
| HDS-DP-003 | ALU-A codes 2 and 3: illegal, operand 0 | RTL8-001 | a_a_bad |
| HDS-DP-004 | ALU-B code 0 = rs2, code 1 = immediate | RTL8-002 | a_b_rs2, a_b_imm |
| HDS-DP-005 | The Chapter 4 ALU is used unchanged | RTL8-004 uses the original file | - |
| HDS-DP-006 | wb_sel 0 = ALU result | RTL8-003 | a_wb_alu |
| HDS-DP-007 | wb_sel 1 = PC + 4 | RTL8-003 | a_wb_link |
| HDS-DP-008 | wb_sel 2 = immediate | RTL8-003 | a_wb_imm |
| HDS-DP-009 | wb_sel 3: illegal, data 0 | RTL8-003 | a_wb_bad |
| HDS-DP-010 | The selected value is written at the clock edge | RTL8-004 | - |
| HDS-DP-011 | x0 is protected by Chapter 5 only | RTL8-004, RTL8-005 | - |
| HDS-DP-012 | rd = rs1 or rs2: old source, new destination | RTL8-004, RTL8-005 | - |
| HDS-DP-013 | PC + 4 agrees with the Chapter 7 link | RTL8-005 | a_link_same |
| HDS-DP-014 | Every selector code has a known output | RTL8-001 to RTL8-003 | - |
| HDS-DP-015 | No load or store result is claimed | No memory port exists | - |
| HDS-DP-016 | Selectors are explicit inputs | Interface table | - |
| HDS-DP-017 | Chapters 4 to 7 do not change | Original files are used | - |

Illegal control never writes a register: ADR-CH08-001, assertion a_no_commit.
