# CH17 state ownership and priority

| State | Owner | Next value from |
|---|---|---|
| PC | u_pc | u_state_next |
| IF/ID | u_if_id | fetch; write enable and valid bit from u_state_next |
| ID/EX | u_id_ex | u_decode; valid bit from u_state_next |
| EX/MEM | u_ex_mem | u_execute; valid bit from u_state_next |
| MEM/WB | u_mem_wb | u_memory; valid bit from EX/MEM |
| Registers | u_regfile | u_commit |

| Priority | Condition | PC | IF/ID | ID/EX | EX/MEM | MEM/WB |
|---|---|---|---|---|---|---|
| 1 | Reset | 0 | empty | empty | empty | empty |
| 2 | Stop (owner in MEM) | PC of the owner | empty | empty | empty | owner |
| 3 | Redirect (owner in EX) | target | empty | empty | owner | from MEM |
| 4 | Load-use stall | hold | hold | empty | load | from MEM |
| 5 | Normal | PC + 4 | new instruction | from ID | from EX | from MEM |

u_hazard and u_redirect give requests. They own no state. Only u_state_next decides.
