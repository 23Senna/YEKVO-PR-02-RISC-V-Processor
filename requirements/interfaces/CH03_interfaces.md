# CH03 interface tables

All modules use the rising edge of clk_i. reset_i is synchronous and active high.

| Module | Port | Direction | Width | Meaning |
|---|---|---|---|---|
| edurv32_dff | d_i / q_o | in / out | 1 | Data in, stored data. No reset |
| edurv32_register | enable_i | in | 1 | 1 captures d_i, 0 holds |
| edurv32_register | d_i / q_o | in / out | WIDTH | Data in, stored data |
| edurv32_counter | enable_i | in | 1 | Count when 1 |
| edurv32_counter | count_o | out | WIDTH | Count, wraps modulo 2^WIDTH |
| edurv32_updown_counter | enable_i, up_i | in | 1 | Count when enabled; 1 up, 0 down |
| edurv32_updown_counter | count_o | out | WIDTH | Count, wraps both ways |
| edurv32_fsm3 | start_i, complete_i, ack_i | in | 1 | IDLE to WORK, WORK to DONE, DONE to IDLE |
| edurv32_fsm3 | busy_o, done_o, state_o | out | 1, 1, 2 | State 0 IDLE, 1 WORK, 2 DONE, 3 illegal |
| edurv32_sync2 | async_i / sync_o | in / out | 1 | Level input, output two edges later |
| edurv32_sequencer | start_i, load_complete_i, execute_complete_i | in | 1 | Transition conditions |
| edurv32_sequencer | load_enable_o, execute_enable_o, done_o | out | 1 | Active in LOAD, EXECUTE, DONE |
| edurv32_sequencer | state_o | out | 3 | 0 IDLE, 1 LOAD, 2 EXECUTE, 3 DONE, 4 to 7 illegal |
