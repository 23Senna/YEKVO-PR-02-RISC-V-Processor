# DOC12-002 From one requirement to HDS

Source requirement: "After power-up the unit shall start in a known way." (lab pack, D01). It is not testable: "known" has no value, no time and no list of signals.

Need: the same program start after every power-up. Responsible part: the PC and the commit control.

| ID | Requirement or open question | Kind | Source | Anchor |
|---|---|---|---|---|
| Need | Start in a known way | fact | CH12/lab_pack/D01.txt | After power-up the unit shall start in a known way. |
| Architecture | Commit control decides every change of state | fact | CH12/lab_pack/D02.txt | Commit control owns the decision to change the PC, a register or memory. |
| HDS-RST-001 | While rst_ni = 0 the PC shall be 00000000, also without a clock edge | inference | CH12/lab_pack/D02.txt | |
| HDS-RST-002 | While rst_ni = 0, commit_valid, rd_we, mem_read, mem_write and all strobes shall be 0 | inference | requirements/adr/ADR-CH11-002.md | |
| HDS-RST-003 | The instruction at address 00000000 shall commit at the first rising edge with rst_ni = 1 | inference | requirements/adr/ADR-CH11-002.md | |
| HDS-RST-004 | If rst_ni becomes 0 before a rising edge, the instruction of that cycle shall change no register and no memory byte | inference | requirements/adr/ADR-CH11-002.md | |
| HDS-RST-005 | Registers x1 to x31 and the data memory shall keep their values during reset. Software must write a register before it reads it | fact | requirements/hds/HDS-CH05.md | No functional reset |
| Open 1 | How is the end of reset made safe relative to the clock? | gap | - | |
| Open 2 | How long must reset stay active at power-up? | gap | - | |
| Open 3 | Which value do the status outputs have during reset? | gap | - | |

Expected behaviour without RTL: `CH12/expected/predicted_waveform.csv`. It was written from these five lines only.
