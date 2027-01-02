# HDS CH18 Minimum FPGA SoC (HDS-SOC)

Chapter 18 of the book has no numbered requirement table. These numbers are our own. Each one comes from the section in column 3.

| ID | Requirement | Section | Test | Assertion |
|---|---|---|---|---|
| HDS-SOC-001 | The core of Chapter 17 is used without a change | 18.2 | Lint, hash of CH17/rtl | - |
| HDS-SOC-002 | Every fetch and every data request has one answer | 18.3 | RTL18-001 SoC suites | a_one_owner |
| HDS-SOC-003 | One file defines all addresses; RTL and software are generated from it | 18.4 | MODEL18-001 | - |
| HDS-SOC-004 | Regions do not overlap; gaps are listed | 18.4 | MODEL18-001 | - |
| HDS-SOC-005 | A request selects exactly one of RAM, UART, no owner | 18.4 | MODEL18-001 Decoder | a_one_owner, a_ram_range, a_uart_range |
| HDS-SOC-006 | Without a request nothing is selected | 18.4 | MODEL18-001 Decoder | a_no_request |
| HDS-SOC-007 | A request without owner changes no state, reads 0 and sets a flag | 18.4 | FAIL18-001 Address regions | a_unmapped_zero, a_flag |
| HDS-SOC-008 | The first fetch after reset is address 0 in the boot ROM | 18.5 | FPGA18-001 Boot program | - |
| HDS-SOC-009 | A fetch outside the boot ROM gives an unsupported word and stops the program | 18.5 | FAIL18-001 Address regions | a_fetch_out |
| HDS-SOC-010 | Reset acts at once and ends with the clock | 18.5, 18.8 | FPGA18-001 tops | - |
| HDS-SOC-011 | Only the selected bytes of the selected RAM word change | 18.6 | RTL18-001 | a_lanes |
| HDS-SOC-012 | The RAM does not change for a request of another owner | 18.6 | RTL18-001 SoC suites | a_lanes |
| HDS-SOC-013 | A byte to TXDATA is accepted once, only if the UART is free | 18.7 | FAIL18-001 UART | a_accept |
| HDS-SOC-014 | The frame is start bit, 8 bits with bit 0 first, stop bit | 18.7 | FAIL18-001 UART | a_start_bit, a_idle_line |
| HDS-SOC-015 | STATUS bit 0 is 1 exactly while a frame is sent | 18.7 | FAIL18-001 UART programs | a_start_bit |
| HDS-SOC-016 | The bit time follows clock and baud rate of the configuration | 18.7, 18.8 | FPGA18-001 tops | - |
| HDS-SOC-017 | Pins, clock and board reset are only in the board top and the constraint file | 18.8 | FPGA18-001 | - |
| HDS-SOC-018 | Each claim names its evidence class and the next open claim | 18.9 | FPGA18-001 | - |
| HDS-SOC-019 | A wrong decoder is found at ownership, before the missing character | 18.10 | FAIL18-001 | a_one_owner, a_ram_range |
| HDS-SOC-020 | A missing board observation keeps P1 OPEN | 18.11 | P1 gate | - |
