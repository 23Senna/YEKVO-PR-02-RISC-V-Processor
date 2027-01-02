# Demonstration

All commands run in PR-02 inside the container hpretl/iic-osic-tools:2026.12.

| Step | Command | What to see |
|---|---|---|
| 1 | cd CH17/notebook && python3 ISA17-001.py | Golden program: every stage in every cycle, x5 = 17, memory[0] = 12 |
| 2 | python3 DBG17-001.py | One wrong wire: first difference in cycle 5, then the repair |
| 3 | cd ../../CH18/notebook && python3 FAIL18-001.py | Wrong UART address: first difference at the ownership |
| 4 | cd ../.. && bash CH18/fpga/build.sh | Synthesis, place and route, timing, bitstream, two equal builds |
| 5 | bash CH18/fpga/gate.sh | The synthesized netlists send EduRV-32 OK (about 5 minutes) |
| 6 | bash CH18/fpga/arty.sh, arty_gate.sh, then python CH18/fpga/arty_report.py (Windows, Git Bash, Vivado) | Arty A7-100T: timing met, bitstream, the routed netlist sends EduRV-32 OK (about 6 minutes) |
| 7 | Load the bitstream, open a terminal with 115200 baud | NOT RUN: no board |

Demonstration by the participant: OPEN.
