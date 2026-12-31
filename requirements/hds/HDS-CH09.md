# HDS CH09 Control unit

| ID | Requirement (summary of the book's table) | Test | Assertion |
|---|---|---|---|
| HDS-CTL-001 | The class comes from Chapter 6 fields; arithmetic decode is reused | RTL9-001 | - |
| HDS-CTL-002 | Chapter 4 ALU codes are kept | RTL9-001, RTL9-003 | - |
| HDS-CTL-003 | Chapter 8 selector codes are kept | RTL9-001 | a_codes |
| HDS-CTL-004 | OP: rs1, rs2, ALU result, write | RTL9-001, RTL9-003 | - |
| HDS-CTL-005 | OP-IMM: rs1, I immediate, ALU result, write | RTL9-001, RTL9-003 | a_opimm |
| HDS-CTL-006 | LUI: U immediate, write | RTL9-001, RTL9-003 | - |
| HDS-CTL-007 | AUIPC: PC, U immediate, ADD, write | RTL9-001, RTL9-003 | - |
| HDS-CTL-008 | JAL: J immediate, PC + 4, write | RTL9-001, RTL9-004 | a_link |
| HDS-CTL-009 | JALR: I immediate, PC + 4, write | RTL9-001, RTL9-004 | a_link |
| HDS-CTL-010 | BRANCH: B immediate, no write | RTL9-001, RTL9-004 | a_branch |
| HDS-CTL-011 | LOAD is deferred and writes nothing | RTL9-001, RTL9-005 | a_deferred |
| HDS-CTL-012 | STORE is deferred and changes nothing | RTL9-001 | a_deferred |
| HDS-CTL-013 | MISC-MEM and SYSTEM are deferred, not illegal | RTL9-001 | a_deferred |
| HDS-CTL-014 | Illegal arithmetic gives illegal | RTL9-001, RTL9-002 | a_arith |
| HDS-CTL-015 | JALR accepts only funct3 000 | RTL9-001, RTL9-004 | a_jalr |
| HDS-CTL-016 | BRANCH accepts only the six relations | RTL9-001, RTL9-004 | a_branch_f3 |
| HDS-CTL-017 | Illegal and deferred never write rd | RTL9-002, RTL9-005 | a_safe |
| HDS-CTL-018 | Exactly one status | RTL9-002 | a_one_status |
| HDS-CTL-019 | Every input has a known output | RTL9-001, all 65,536 inputs | - |
| HDS-CTL-020 | No memory, trap or CSR result is claimed | Interface table | - |

In the core, a deferred or illegal instruction also keeps the PC: ADR-CH09-001.
