# CH18 interface tables

## Memory map (source: CH18/config/memory_map.csv)

| Region | First | Last | Fetch | Load | Store |
|---|---|---|---|---|---|
| Boot ROM | 00000000 | 000003FF | yes | no owner, reads 0 | no owner, no effect |
| RAM | 10000000 | 100003FF | no | yes | yes, byte enable |
| UART | 20000000 | 2000000F | no | yes | yes, byte enable 0 only |
| all other | - | - | word 0, the program stops | no owner, reads 0 | no owner, no effect |

## UART registers

| Offset | Name | Write | Read |
|---|---|---|---|
| 0 | TXDATA | Bits 7:0 are sent if the UART is free, else ignored | 0 |
| 4 | STATUS | No effect | Bit 0: busy. Other bits 0 |
| 8, C | - | No effect | 0 |

Frame: start bit 0, data bit 0 to bit 7, stop bit 1. 115200 baud, 217 clock cycles of 25 MHz for one bit (error 0.006 %).

## edurv32_soc

| Port | Direction | Width | Meaning | Reset value |
|---|---|---|---|---|
| clk_i | in | 1 | Clock, 25 MHz on the board | - |
| rst_ni | in | 1 | Reset, active low, acts at once, released by the clock | - |
| uart_tx_o | out | 1 | Serial line, 1 = idle | 1 |
| stopped_o | out | 1 | Stays 1 after an unsupported instruction | 0 |
| unmapped_o | out | 1 | Stays 1 after a data request without owner | 0 |

## Blocks

| Block | In | Out | Time |
|---|---|---|---|
| edurv32_boot_rom | Fetch address | Instruction | Same cycle |
| edurv32_addr_decode | Request, address | Select RAM, select UART, no owner | Same cycle |
| edurv32_ram_be | Select, write, word index, 4 byte enables, data | Word | Read in the same cycle, write at the clock edge |
| edurv32_uart_tx | Select, write, offset, byte enable 0, byte | Register value, accepted, busy, TX | TX changes one cycle after the accepted store |
| edurv32_reset_sync | Board reset | Reset of the SoC | Starts at once, ends after two clock edges |
