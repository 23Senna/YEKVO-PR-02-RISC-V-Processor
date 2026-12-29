# CH03 predictions (written and committed before any CH03 run)

| Question | Prediction |
|---|---|
| Data changes only between rising edges | Stored value does not change |
| Enable = 0 at a rising edge | Old value is held |
| Four-bit counter at 15 with enable = 1 | 0 on the next edge |
| Decrement at 0 | Maximum value on the next edge |
| Reset and enable both 1 | Reset wins, value 0 |
| Illegal state forced | Outputs 0, IDLE after one edge |
| Synchronizer latency | An input sampled at edge n appears after edge n+1 (two flip-flops) |
| Synchronizer with blocking assignments | Appears one edge too early |
| Timing budget 120 ps + 1.8 ns + 90 ps + 150 ps | 2.16 ns, about 463 MHz |
| Synchronizer: clock x2 or event rate x2 | Failure rate x2 each, at the same resolution time |
