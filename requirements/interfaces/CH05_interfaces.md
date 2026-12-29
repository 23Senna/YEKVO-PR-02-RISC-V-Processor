# CH05 interface tables

## edurv32_regfile (frozen, revision 1.0)

| Port | Direction | Width | Meaning |
|---|---|---|---|
| clk_i | in | 1 | Rising edge writes |
| raddr1_i, raddr2_i | in | 5 | Read addresses |
| rdata1_o, rdata2_o | out | 32 | Read data, combinational |
| we_i | in | 1 | Write enable |
| waddr_i | in | 5 | Write address |
| wdata_i | in | 32 | Write data |

## edurv32_rf_alu_slice

| Port | Direction | Width | Meaning |
|---|---|---|---|
| clk_i | in | 1 | Clock of the register file |
| rs1_addr_i, rs2_addr_i | in | 5 | Source registers |
| rf_we_i, rf_waddr_i, rf_wdata_i | in | 1, 5, 32 | Temporary external write port |
| operation_i | in | 4 | ALU code from CH04 |
| rs1_data_o, rs2_data_o | out | 32 | Operands |
| result_o and status outputs | out | 32, 1 each | From the unchanged CH04 ALU |

## Exercise blocks

| Module | Use |
|---|---|
| edurv32_bank_1r1w | RTL5-001: 32 x 32 storage, one read, one write, no x0 rule |
| edurv32_bank_2r1w | RTL5-002: same with two read ports |
