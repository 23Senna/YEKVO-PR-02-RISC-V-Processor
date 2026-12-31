# HDS CH10 Loads, stores and memory interface

| ID | Requirement (summary of the book's table) | Test | Assertion |
|---|---|---|---|
| HDS-MEM-001 | Effective address = rs1 + sign-extended 12-bit immediate, modulo 32 bits | RTL10-005 | a_address |
| HDS-MEM-002 | Addresses count bytes | RTL10-005 | - |
| HDS-MEM-003 | Little-endian memory | RTL10-002, RTL10-003 | - |
| HDS-MEM-004 | LB, LH, LW, LBU and LHU are accepted | RTL10-001 | - |
| HDS-MEM-005 | SB, SH and SW are accepted | RTL10-001 | - |
| HDS-MEM-006 | Other load and store funct3 values are illegal | RTL10-001 | a_decode |
| HDS-MEM-007 | Port address = effective address with bits [1:0] = 0 | RTL10-004 | a_port_aligned |
| HDS-MEM-008 | Bits [1:0] select the byte lane | RTL10-002, RTL10-003 | - |
| HDS-MEM-009 | LB: selected byte, sign-extended | RTL10-002 | a_signed |
| HDS-MEM-010 | LBU: selected byte, zero-extended | RTL10-002 | a_unsigned |
| HDS-MEM-011 | LH: selected halfword, sign-extended | RTL10-002 | a_signed |
| HDS-MEM-012 | LHU: selected halfword, zero-extended | RTL10-002 | a_unsigned |
| HDS-MEM-013 | LW: complete word | RTL10-002 | - |
| HDS-MEM-014 | SB: one byte lane, one strobe | RTL10-003 | a_byte |
| HDS-MEM-015 | SH: two lanes, two strobes | RTL10-003 | a_half |
| HDS-MEM-016 | SW: four strobes | RTL10-003 | a_word |
| HDS-MEM-017 | A byte access is always aligned | RTL10-004 | - |
| HDS-MEM-018 | A halfword needs address bit 0 = 0 | RTL10-004 | a_half_aligned |
| HDS-MEM-019 | A word needs address bits [1:0] = 0 | RTL10-004 | a_word_aligned |
| HDS-MEM-020 | A rejected access asserts access_misaligned_o | RTL10-004 | a_report |
| HDS-MEM-021 | A rejected access makes no request and no load commit | RTL10-004, RTL10-005 | a_blocked |
| HDS-MEM-022 | A load to x0 still reads memory | RTL10-005 | a_x0_read |
| HDS-MEM-023 | A store never writes a register | RTL10-005 | a_store_no_rd |
| HDS-MEM-024 | A load sends the extended value to rd | RTL10-005 | - |
| HDS-MEM-025 | wb_sel code 3 stays reserved | RTL10-005 | a_code3 |
| HDS-MEM-026 | Chapter 9 outputs are not changed | RTL10-005 | a_ch9 |
| HDS-MEM-027 | Final status: supported, deferred, illegal or misaligned | RTL10-005 | a_status |
| HDS-MEM-028 | Every input has a known output | RTL10-001 to RTL10-004 | - |
| HDS-MEM-029 | Read data returns in the same cycle | Teaching memory | - |
| HDS-MEM-030 | No FENCE, cache, bus, trap or timing result is claimed | Interface table | - |
