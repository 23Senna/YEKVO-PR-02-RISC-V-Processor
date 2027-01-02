# CH15 interface tables

| Module | Port | Direction | Width | Meaning |
|---|---|---|---|---|
| edurv32_source_use | opcode_i, supported_i | in | 7, 1 | Instruction class; an unhandled instruction reads nothing |
| edurv32_source_use | use_rs1_o, use_rs2_o | out | 1 | The field is really read |
| edurv32_hazard_compare | use_i, rs_i | in | 1, 5 | Reader |
| edurv32_hazard_compare | valid_i, permitted_i, write_i, rd_i | in | 1, 1, 1, 5 | Older instruction |
| edurv32_hazard_compare | match_o | out | 1 | The older instruction is a legal producer of this source |
| edurv32_forward_select | use_rs1_i, use_rs2_i, rs1_i, rs2_i | in | 1, 1, 5, 5 | Reader in EX |
| edurv32_forward_select | ex_mem_*_i | in | 1, 1, 1, 1, 5 | Valid, permitted, write, ready, rd of the instruction in MEM |
| edurv32_forward_select | mem_wb_*_i | in | 1, 1, 1, 5 | Valid, permitted, write, rd of the instruction in WB |
| edurv32_forward_select | sel_a_o, sel_b_o | out | 2 | 10 = EX/MEM, 01 = MEM/WB, 00 = ID/EX |
| edurv32_operand_mux | sel_i, id_ex_i, mem_wb_i, ex_mem_i, value_o | in, out | 2, 32 | Operand for EX |
| edurv32_stall_control | if_id_valid_i, use_*_i, rs1_i, rs2_i | in | 1, 1, 5 | Reader in ID |
| edurv32_stall_control | id_ex_valid_i, id_ex_load_i, id_ex_rd_i | in | 1, 1, 5 | Instruction in EX |
| edurv32_stall_control | stall_o, pc_en_o, if_id_en_o, id_ex_valid_o | out | 1 | Wait; PC and IF/ID may change; valid bit for ID/EX |
| edurv32_store_forward | read_i, raddr_i, rdata_i | in | 1, 30, 32 | Load in MEM, word address, word from memory |
| edurv32_store_forward | write_i, waddr_i, wdata_i, wstrb_i | in | 1, 30, 32, 4 | Store in WB |
| edurv32_store_forward | hit_o, rdata_o | out | 1, 32 | Same word; word for the load |

## edurv32_hazard_core

All ports of edurv32_pipeline_core (Chapter 14) with the same meaning, and:

| Port | Direction | Width | Meaning |
|---|---|---|---|
| stall_o | out | 1 | The instruction in ID waits. The input fetch_valid_i is not taken in this cycle |
| fwd_a_o, fwd_b_o | out | 2 | Operand source in EX, for trace only |
| store_fwd_o | out | 1 | A load takes bytes from the store in WB, for trace only |

## When is a value ready?

| Producer | Ready from | Distance 1 | Distance 2 | Distance 3 | Distance 4 and more |
|---|---|---|---|---|---|
| ALU, immediate, LUI, AUIPC, link of JAL and JALR | EX/MEM | EX/MEM | MEM/WB | WB to ID | Register file |
| Load | MEM/WB | one cycle stall, then MEM/WB | MEM/WB | WB to ID | Register file |
| x0, suppressed or empty | never | - | - | - | - |

## Which operand is used where?

| Reader | rs1 | rs2 |
|---|---|---|
| Register-register | ALU A | ALU B |
| Immediate, load | ALU A | not read |
| Store | Address | Store data |
| Branch | Comparison | Comparison |
| JALR | Target | not read |
| LUI, AUIPC, JAL, unhandled | not read | not read |

Review by a second person: OPEN.
