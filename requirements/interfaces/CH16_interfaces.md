# CH16 interface tables

| Module | Port | Direction | Width | Meaning |
|---|---|---|---|---|
| edurv32_redirect_qualify | valid_i, permitted_i | in | 1 | EX holds a supported instruction with a legal target |
| edurv32_redirect_qualify | older_stop_i | in | 1 | An older unhandled instruction removes the instruction in EX |
| edurv32_redirect_qualify | candidate_i | in | 1 | Jump, or branch with a true condition |
| edurv32_redirect_qualify | pc_i, target_i | in | 32 | From the same instruction |
| edurv32_redirect_qualify | redirect_o, owner_pc_o, target_o | out | 1, 32, 32 | Qualified redirect with its owner |
| edurv32_kill_gen | redirect_i, stop_i | in | 1 | Owner in EX, owner in MEM |
| edurv32_kill_gen | kill_if_o, kill_id_o, kill_ex_o | out | 1 | Remove the instruction in this stage at the next clock edge |
| edurv32_flow_next | pc_i, fetch_valid_i, if_id_valid_i, id_ex_valid_i | in | 32, 1, 1, 1 | Present state |
| edurv32_flow_next | stall_i, redirect_i, target_i, stop_i, stop_pc_i, kill_*_i | in | 1, 32 | Requests |
| edurv32_flow_next | next_pc_o | out | 32 | Stop, redirect, stall, fetch: first one wins |
| edurv32_flow_next | if_id_en_o, if_id_valid_o, id_ex_valid_o, ex_mem_valid_o | out | 1 | Write enable of IF/ID and next valid bits |

## edurv32_control_core

All ports of edurv32_hazard_core (Chapter 15) with the same meaning. The environment no longer gives empty slots after a PC change. New, for trace only:

| Port | Direction | Width | Meaning |
|---|---|---|---|
| redirect_o | out | 1 | The branch or jump in EX changes the PC |
| redirect_pc_o, redirect_target_o | out | 32 | Its own PC and the target |
| stop_o | out | 1 | The instruction in MEM is unhandled |
| kill_o | out | 3 | Removal in EX, ID, IF |

## Next state

| Condition (first one wins) | PC | IF/ID | ID/EX | EX/MEM |
|---|---|---|---|---|
| Reset | 0 | empty | empty | empty |
| Stop in MEM | PC of the stopped instruction | empty | empty | empty |
| Redirect in EX | target | empty | empty | owner |
| Load-use stall | hold | hold | empty | load |
| Fetch | PC + 4 | new instruction | instruction from ID | instruction from EX |
| No fetch | hold | empty | instruction from ID | instruction from EX |

MEM/WB always takes the instruction from MEM.

Review by a second person: OPEN.
