# CH17 issue log of inventory, matrix and top level

| No | Found in | Issue | Decision | Status |
|---|---|---|---|---|
| 1 | Inventory, first revision | The Chapter 16 core reads the memory in MEM and writes it in WB. The memory has two ports and the core needs a path from a waiting store to a load. Table 17.11 of the book has one data port. | The store writes in MEM. One port. The path is removed. ADR-CH17-001 | Closed |
| 2 | Inventory, first revision | "May a new instruction be fetched?" had no owner. In Chapter 16 the testbench decided it. | The core always fetches. A program ends at the first word that is not a supported instruction. ADR-CH17-002 | Closed |
| 3 | Priority table | The book has reset, redirect, stall, normal. The stop of an unhandled instruction is missing. | Stop comes directly after reset, because its owner in MEM is older than the redirect owner in EX (ADR-CH16-002) | Closed |
| 4 | Matrix, first revision (40 rows) | rs1, rs2 and their use bits have no place in the ID/EX bundle type of Chapter 14. | They are stored in the same register u_id_ex next to the bundle (rows C07, C08) | Closed |
| 5 | Matrix, first revision (40 rows) | The select "ID takes the value of WB" and the observation outputs had no row. | Rows C41 and C42 added | Closed |
| 6 | Top level, first revision | Small gates (store and load qualification) were written in the top level. | Moved into u_hazard and u_commit. The top level has no logic cell; connect_check.py proves it | Closed |
| 7 | Elaboration | Yosys does not read the SystemVerilog assignment pattern that builds the IF/ID bundle. | Two normal assignments | Closed |
| 8 | Boundary | Clock source and reset of a real board have no owner. | Outside this chapter, Chapter 18 | Open, passed on |
| 9 | Review | The book asks for a review by another person. | - | OPEN |
