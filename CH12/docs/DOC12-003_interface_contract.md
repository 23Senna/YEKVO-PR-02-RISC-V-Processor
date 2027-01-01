# DOC12-003 Data-memory port of the Chapter 11 core

| Property | Value | Kind | Source | Anchor |
|---|---|---|---|---|
| mem_addr_o | Core to memory, 32 bits | fact | requirements/interfaces/CH11_interfaces.md | mem_addr_o, mem_read_o, mem_write_o, mem_wdata_o, mem_wstrb_o \| out \| 32, 1, 1, 32, 4 |
| mem_read_o | Core to memory, 1 bit | fact | CH11/rtl/edurv32_singlecycle_core.sv | output logic        mem_read_o |
| mem_write_o | Core to memory, 1 bit | fact | CH11/rtl/edurv32_singlecycle_core.sv | output logic        mem_write_o |
| mem_wdata_o | Core to memory, 32 bits | fact | CH11/rtl/edurv32_singlecycle_core.sv | output logic [31:0] mem_wdata_o |
| mem_wstrb_o | Core to memory, 4 bits, one for each byte | fact | CH11/rtl/edurv32_singlecycle_core.sv | output logic [3:0]  mem_wstrb_o |
| mem_rdata_i | Memory to core, 32 bits | fact | CH11/rtl/edurv32_singlecycle_core.sv | input  logic [31:0] mem_rdata_i |
| Address | Word address, lowest two bits 0 | fact | CH10/rtl/edurv32_mem_path.sv | effective_addr_i[31:2], 2'b00 |
| Read time | Same cycle | fact | requirements/adr/ADR-CH11-001.md | Instruction and data memory answer in the same cycle. |
| Write time | Rising clock edge | fact | CH11/tb/edurv32_dmem_model.sv | always_ff @(posedge clk_i) if (write_i) |
| Byte order | Strobe 0 is the lowest byte | fact | CH11/tb/edurv32_dmem_model.sv | if (wstrb_i[0]) words[index][7:0] |
| During reset | No request | fact | requirements/adr/ADR-CH11-002.md | The accept signal is 0 while rst_ni is 0. |
| Legal access | Not for any unhandled status | fact | requirements/hds/HDS-CH11.md | Any other status blocks the memory write |
| Bad address | Reported by the core, not by the memory | fact | requirements/hds/HDS-CH11.md | Data misalignment is reported separately |
| Observed | One store: address 40, strobes 1111, data 11223344 | fact | evidence/CH11/trace_directed_rtl.csv | 1,00000040,1111,11223344 |
| Wait or ready signal | Not defined | gap | - | |
| Error answer of the memory | Not defined | gap | - | |
| Address outside the memory | Not defined | gap | - | |

Conflict: the port list printed in book section 11.4.2 gives other widths for mem_write_o (32), mem_wdata_o (4), mem_wstrb_o (32) and mem_rdata_i (1). The listing in 11.5.3, the project table and the RTL agree with each other. Recommended: the book list should be corrected by its owner. The project files stay as they are.
