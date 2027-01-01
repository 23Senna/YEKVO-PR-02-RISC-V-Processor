# DOC12-004 First contradiction and authority

## Planted contradiction in the lab pack

Order of reading: need, architecture, requirements, RTL, test.

| Step | Statement | Kind | Source | Anchor |
|---|---|---|---|---|
| 1 | The need gives no address | fact | CH12/lab_pack/D01.txt | After power-up the unit shall start in a known way. |
| 2 | Architecture 1.2, approved: 0 | fact | CH12/lab_pack/D02.txt | Reset start address: 0x00000000. |
| 3 | Requirements 1.1, released: 0 | fact | CH12/lab_pack/D04.txt | reset start address 32'h0000_0000 |
| 4 | First conflict. RTL: 80 | fact | CH12/lab_pack/D09.txt | pc_q <= 32'h0000_0080; |
| 5 | The test expects 80 | fact | CH12/lab_pack/D10.txt | expect_eq("first fetch address", imem_addr, 32'h0000_0080); |
| 6 | The drawing shows 80 | fact | CH12/lab_pack/D06.txt | reset start address 0x00000080 |
| 7 | Requirements 1.0: 80, replaced by 1.1 | fact | CH12/lab_pack/D04.txt | Replaces: Sampler core requirements 1.0 |
| 8 | Change request CR-07, approved: 80 becomes 0 | fact | CH12/lab_pack/D15.txt | the reset start address changes from 0x00000080 to 0x00000000 |

Authority: requirements 1.1 and architecture 1.2 are project decisions with a later revision and an approved change request. The RTL and the test are lower layers.

Danger: RTL and test agree with each other. The old test gives PASS, but both are wrong.

| Artifact | Action | Kind | Source | Anchor |
|---|---|---|---|---|
| Architecture 1.2, requirements 1.1 | No change | recommendation | CH12/lab_pack/D15.txt | |
| RTL D09 | Reset value becomes 0 | recommendation | CH12/lab_pack/D09.txt | |
| Test D10 | Expected first fetch becomes 0; it must fail on the old RTL | recommendation | CH12/lab_pack/D10.txt | |
| Drawing D06 | Redraw or mark as old | recommendation | CH12/lab_pack/D06.txt | |
| Requirements 1.0, D03 | Change its status to superseded | recommendation | CH12/lab_pack/D03.txt | |

## Real contradiction in the project sources

| Statement | Kind | Source | Anchor |
|---|---|---|---|
| The port list in book section 11.4.2 gives mem_write_o 32 bits | fact | CH12/sources/book_11_4_2_ports.csv | mem_write_o,out,32 |
| The project table uses 1 bit and names the conflict | fact | requirements/interfaces/CH11_interfaces.md | The port list in book section 11.4.2 prints some memory widths in the wrong order |
| The RTL uses 1 bit | fact | CH11/rtl/edurv32_singlecycle_core.sv | output logic        mem_write_o |
| The listing in book section 11.5.3 governs, because a one-bit request and four strobes match the Chapter 10 port | inference | requirements/interfaces/CH10_interfaces.md | |
| The book has no published correction that we know of | gap | - | |
