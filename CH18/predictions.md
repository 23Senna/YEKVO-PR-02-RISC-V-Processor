# CH18 predictions (written and committed before any CH18 RTL run)

## FAIL18-001: addi x5,x0,0x55; sb x5,0(x26); lw x6,0(x10); lw x7,4(x26) with x26 = 20000000, x10 = 10000080, 4 clock cycles for one bit

| Checkpoint | Correct | Decoder sends the UART address to the RAM |
|---|---|---|
| Commit/request origin | sb in MEM in cycle 5, PC 4 | same |
| Data transaction | address 20000000, byte enable 0001, data 00000055 | same |
| Ownership | RAM 0, UART 1, none 0 | RAM 1, UART 0: first difference, cycle 5 |
| Target state | UART accepts 55, RAM does not change | nothing accepted, RAM word 0 gets byte 55 |
| External effect | TX from cycle 6: 0 1 0 1 0 1 0 1 0 1, 4 cycles each, idle from cycle 46 | TX stays 1 |

lw x7 reads STATUS in cycle 7: 1 (busy). With the defect it reads 0.

## RTL18-001: RAM word 80FF7F01, x12 = 11223344

| Store | Byte enable | Data on the port | Word after |
|---|---|---|---|
| sb x12,0(x10) | 0001 | 00000044 | 80FF7F44 |
| sb x12,1(x10) | 0010 | 00004400 | 80FF4401 |
| sb x12,2(x10) | 0100 | 00440000 | 80447F01 |
| sb x12,3(x10) | 1000 | 44000000 | 44FF7F01 |
| sh x12,0(x10) | 0011 | 00003344 | 80FF3344 |
| sh x12,2(x10) | 1100 | 33440000 | 33447F01 |
| sw x12,0(x10) | 1111 | 11223344 | 11223344 |

## MODEL18-001

| Address | Owner of data |
|---|---|
| 00000000, 000003FC, 0FFFFFFF | none |
| 10000000, 100003FF | RAM |
| 10000400, 1FFFFFFF | none |
| 20000000, 2000000F | UART |
| 20000010, 90000000, A0000000, FFFFFFFC | none |

## Boot program

Text on the serial line: EduRV-32 OK and a new line, 12 bytes. First fetch 00000000. Stopped LED 0, no-owner LED 0.

## FPGA (before synthesis)

| Question | Prediction |
|---|---|
| Latches | 0 |
| Flip-flops of the SoC | 1694 to 1726: registers 992 (1024 with x0), pipeline 642, valid bits 4, PC 32, UART 22, flags 2, if the register file uses flip-flops |
| ROM and RAM | LUTs, no block RAM |
| 25 MHz on the ECP5 | reached, longest path: forwarding, adder or branch decision, next PC, or a load from the RAM |

## All defects

First differences: CH18/expected/mutations.csv.
