# SYS12-005 Unfamiliar package: SRAM macros of the open IHP SG13G2 process

Package: 244 files, public, Apache License 2.0. Read in the tool container, not copied. Macro studied: 1024 words x 32 bits, one port.

## Facts from the package

| Topic | Fact | Kind | Source | Anchor |
|---|---|---|---|---|
| Size | 1024 words x 32 bits, the size of a 4 KB data memory | fact | PDK:doc/RM_IHPSG13_1P_1024x32_c2_bm_bist.txt | 1024 words x 32 bits |
| Read time | One clock cycle | fact | PDK:doc/RM_IHPSG13_1P_1024x32_c2_bm_bist.txt | This 1-port macro has a one-cycle data-access. |
| Write mask | One mask bit for each data bit | fact | PDK:doc/RM_IHPSG13_1P_1024x32_c2_bm_bist.txt | 32 bit mask bits |
| Fixed pin | A_DLY must be 1 | fact | PDK:doc/RM_IHPSG13_1P_1024x32_c2_bm_bist.txt | Input port *_DLY must always be tied to '1'. |
| Slow corner | Clock to data 7.32 ns | fact | PDK:doc/RM_IHPSG13_1P_1024x32_c2_bm_bist.txt | Clock to Data Out \| Delay \| Rising \| 7.32e+00 |
| Behaviour | Data change only after the clock edge, seen in simulation | fact | evidence/CH12/sram_behaviour.csv | read word 5,xxxxxxxx,xxxxxxxx,11223344,11223344 |
| Agreement | Widths, area and delay agree in all views that state them | fact | evidence/CH12/sram_views.csv | width of A_DOUT,32,32,32,32,32,32,yes |
| Our core | It needs the data in the same cycle | fact | requirements/adr/ADR-CH11-001.md | Instruction and data memory answer in the same cycle. |

## Contradiction and gaps

| Topic | Finding | Kind | Source | Anchor |
|---|---|---|---|---|
| Stale comment | The behaviour model calls the output 24 bits wide, but the width is a parameter and the macro sets 32 | fact | PDK:verilog/RM_IHPSG13_1P_core_behavioral_bm_bist.v | // 24 Data outputs |
| Main conflict | The macro answers one cycle later than the Chapter 11 core expects. The two cannot be connected directly | inference | evidence/CH12/sram_behaviour.csv | |
| Content after power-up | Not stated | gap | - | |
| Silicon measurement | Not in the package | gap | - | |
| Instruction memory | A one-port macro cannot fetch and load in the same cycle. The package does not say how to share it | gap | - | |

## Questions for the next design step

| Level | Question | Kind | Source | Anchor |
|---|---|---|---|---|
| Architecture | Which part of the core waits for the data? | recommendation | requirements/adr/ADR-CH11-001.md | |
| HDS | In which cycle is the request made, and in which cycle is the load value written to rd? | recommendation | requirements/hds/HDS-CH11.md | |
| HDS | How are four byte strobes changed into 32 mask bits? | recommendation | CH10/rtl/edurv32_store_unit.sv | |
| Verification | Does the result of every program stay the same when the memory answers later? | recommendation | CH11/model/step_model.py | |

## Proposed work, in this order

| No | Action | Evidence that closes it | Kind | Source | Anchor |
|---|---|---|---|---|---|
| 1 | Design the multi-cycle core with states for request and answer (Chapter 13) | Same architectural trace as Chapter 11 | recommendation | requirements/adr/ADR-CH11-001.md | |
| 2 | Memory model with one cycle of delay | Unit test against the behaviour table | recommendation | evidence/CH12/sram_behaviour.csv | |
| 3 | Mask adapter from 4 strobes to 32 bits | All strobe patterns | recommendation | evidence/CH12/sram_views.csv | |
| 4 | Timing analysis with the slow corner | Timing report with this library | recommendation | evidence/CH12/sram_views.csv | |

Not claimed: that this macro is the right choice, that it fits the area, or that the core will reach a clock speed.
