# L5 RTL: Younger-Token Kill Generator

From the IP dossier to RTL (Appendix F method).

## Responsibility map

| IP part | RTL | Kind |
|---|---|---|
| Redirect qualifier | edurv32_redirect_qualify | combinational |
| Younger authority resolver | edurv32_kill_gen (selected) | combinational |
| Next-PC selector, removal and acceptance | edurv32_flow_next | combinational |
| PC | edurv32_pc (Chapter 7) | register |
| Valid bits | edurv32_pipe_reg (Chapter 14) | register |
| Observation binder | trace ports of edurv32_control_core | wires |

## Selected block

| Input | Output |
|---|---|
| redirect_i: the owner is in EX | kill_if_o = redirect_i or stop_i |
| stop_i: the owner is in MEM | kill_id_o = redirect_i or stop_i |
| | kill_ex_o = stop_i |

- Remember: nothing. The valid bits are owned by the pipeline registers.
- Calculate: two OR functions.
- Choose: nothing. The order of stop and redirect is chosen in edurv32_flow_next.
- MEM and WB have no removal output, because nothing in this design is older than MEM and may remove it.
- The block does not know whether a stage is empty. Removing an empty stage changes nothing.

## RTL design gate (Appendix F)

| Question | Answer | Status |
|---|---|---|
| Is every output assigned in every case? | Three continuous assignments | PASS |
| Is there hidden state? | No latch, no register (Yosys) | PASS after RTL16-002 |
| Is the block smaller than the IP? | Yes, one responsibility | PASS |
| Is it tested alone? | 72 combinations of occupancy and owner | PASS after RTL16-002 |
| Is each output needed? | One defect for each output | PASS after RTL16-002 |
| Review by a second person | | OPEN |
