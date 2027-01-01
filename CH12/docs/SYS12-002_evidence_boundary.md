# SYS12-002 What each artifact shows and does not show

| Artifact | Claim | Kind | Source | Anchor |
|---|---|---|---|---|
| Regression log | Supported: 27 clean checks and 34 defects ended as expected at the named revision | fact | evidence/CH11/regression.log | clean checks: 27, defects: 34, unexpected results: 0 |
| Regression log | Not supported: the core has no error for programs that were not run | gap | - | |
| Coverage table | Supported: each of the 37 instructions was executed | fact | evidence/CH11/core_coverage.csv | 37 instructions of the profile,37,37 |
| Coverage table | Not supported: the coverage points are the right ones | gap | - | |
| Synthesis statistic | Supported: this tool found no latch and made 6284 generic cells | fact | evidence/CH11/results.csv | 0 latches, 6284 cells |
| Synthesis statistic | Not supported: a clock speed or a chip area | gap | - | |
| Trace of the RTL | Supported: in this run the misaligned store did not write | fact | evidence/CH11/trace_stops_rtl.csv | access_misaligned,00000004,0,0,00000000,0,0,00000000,0000,00000000 |
| Trace of the RTL | Not supported: no store can ever write by mistake. That needs a proof | gap | - | |
| Assembler and Spike log | Supported: 60 random programs agree with Spike | fact | evidence/CH11/regression.log | random programs on Spike: 60 programs |
| Assembler and Spike log | Not supported: stops and resets behave as in Spike. This project has its own stop policy | gap | - | |
| Logic diagram | Supported: how the blocks are meant to be connected | fact | CH11/logic_diagram.dot | digraph |
| Logic diagram | Not supported: the RTL is connected in this way | gap | - | |
