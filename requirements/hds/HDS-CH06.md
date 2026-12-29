# HDS CH06 Instruction decode

| ID | Requirement (summary of the book's HDS-DEC table) | Test | Assertion |
|---|---|---|---|
| HDS-DEC-001 | 32-bit instruction input | Interface review | - |
| HDS-DEC-002 to 007 | opcode, rd, funct3, rs1, rs2, funct7 slices | RTL6-001 | a_opcode, a_rd, a_funct3, a_rs1, a_rs2, a_funct7 |
| HDS-DEC-008 | I, S, B, U, J immediates | RTL6-002 | - |
| HDS-DEC-009 | Sign comes from instruction bit 31 | RTL6-002 | a_sign |
| HDS-DEC-010 | B and J immediates have bit 0 = 0 | RTL6-002 | a_aligned |
| HDS-DEC-011 | Legal OP combinations give frozen ALU codes | RTL6-003, all 1,024 | - |
| HDS-DEC-012 | Legal OP-IMM combinations give frozen ALU codes | RTL6-004, all 1,024 | a_no_subi |
| HDS-DEC-013 | Other opcodes are neither valid nor illegal | RTL6-003, all 126 | a_other |
| HDS-DEC-014 | Malformed OP and OP-IMM give illegal | RTL6-003, RTL6-004 | a_exclusive |
| HDS-DEC-015 | CH04 and CH05 interfaces do not change | RTL6-005 uses the original files | - |
