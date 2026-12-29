# CH02 interface tables

| Module | Port | Direction | Width | Meaning |
|---|---|---|---|---|
| edurv32_mux | data_i | in | NUM x WIDTH | Sources, source 0 in the lowest bits |
| edurv32_mux | sel_i | in | clog2(NUM) | Source number |
| edurv32_mux | y_o | out | WIDTH | Selected source, 0 when the selector is illegal |
| edurv32_mux | sel_illegal_o | out | 1 | 1 when sel_i >= NUM |
| edurv32_decoder | index_i | in | N (5) | Binary index |
| edurv32_decoder | enable_i | in | 1 | 0 forces all outputs to 0 |
| edurv32_decoder | onehot_o | out | 2^N (32) | One active bit |
| edurv32_priority8 | request_i | in | 8 | Requests, bit 7 has highest priority |
| edurv32_priority8 | index_o | out | 3 | Highest active request, 0 when none |
| edurv32_priority8 | valid_o | out | 1 | 1 when any request is active |
| edurv32_compare | a_i, b_i | in | 32 | Operands |
| edurv32_compare | eq_o, ltu_o, lt_o | out | 1 | Equal, unsigned less-than, signed less-than |
| edurv32_field_router | rs1_i, rs2_i, rd_i | in | 5 | Fields [19:15], [24:20], [11:7] |
| edurv32_field_router | sel_i | in | 2 | 00 rs1, 01 rs2, 10 rd, 11 illegal |
| edurv32_field_router | field_o | out | 5 | Selected field, 0 when illegal |
| edurv32_field_router | onehot_o | out | 32 | Decoded field, all 0 when illegal |
| edurv32_field_router | illegal_o | out | 1 | 1 when sel_i = 11 |
