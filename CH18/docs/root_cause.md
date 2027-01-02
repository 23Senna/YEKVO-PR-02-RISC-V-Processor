# FAIL18-001 root-cause note

| Field | Content |
|---|---|
| Symptom | No character on the TX line |
| First difference | Program one_char, cycle 5, sel_ram expected 0, actual 1 |
| Still right | The store, its address 20000000, byte enable 0001 and data 00000055 |
| First wrong | Ownership: the decoder selects the RAM |
| Follow-on effects | The UART accepts nothing; RAM word 0 gets the byte; STATUS reads 0; TX stays 1 |
| Responsible block | edurv32_addr_decode. Not the core and not the UART |
| Requirement | HDS-SOC-005, HDS-SOC-019 |
| Repair | The two comparison lines of the decoder are restored |
| Check after repair | Same program PASS, then all programs: RAM, UART, addresses without owner, Chapter 17 programs |
