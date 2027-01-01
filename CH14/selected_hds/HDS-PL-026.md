# HDS-PL-026 Register write destination and data belong to the same committed instruction

Golden case: addi x5, x2, 7 at PC 1000, x2 = 10, followed by xor x9, x6, x7 and ori x12, x10, 3.

## Architecture view

![HDS-PL-026](../../evidence/CH14/captures/hds_pl_026.png)

| Owner | Responsibility | Parts |
|---|---|---|
| Identity | Keep the number 5 | Decoder; rd in ID/EX, EX/MEM, MEM/WB |
| Value | Make and keep the value 17 | ALU, value selector; result in EX/MEM, data in MEM/WB |
| Authority | Allow the write | valid and status in MEM/WB, commit gate |
| State | Change x5 once | Register file |

## Signals and state for the first instruction

| Cycle | Stage | Important values | State that changes at the end of the cycle |
|---|---|---|---|
| 1 | IF | PC = 1000, word 00710293 | IF/ID |
| 2 | ID | rd = 5, x2 = 10, immediate = 7, write wanted | ID/EX |
| 3 | EX | 10 + 7 = 17, rd = 5 | EX/MEM |
| 4 | MEM | data = 17, rd = 5, status supported | MEM/WB |
| 5 | WB | valid = 1, rd = 5, data = 17, gate = 1 | x5 |

PC and instruction words are hexadecimal. 10, 7 and 17 are decimal (17 = hexadecimal 11).

## Expected record

| Field | Value |
|---|---|
| PC, word | 1000, 00710293 |
| Status | supported |
| rd, data | x5, 00000011 (17) |
| Commit cycle | 5 (schedule model) |
| Other registers | no change in cycle 5 |
| Next commits | x9 = FF00FF00 in cycle 6, x12 = 00000083 in cycle 7 (hexadecimal) |

## Model, RTL and check

| Responsibility | Independent model | RTL | Check |
|---|---|---|---|
| rd and value | CH11/model/step_model.py | instruction fields, ALU | Commit comparison |
| Identity in each stage | CH14/model/pipe_schedule.py | id_ex_q.rd, ex_mem_q.rd, mem_wb_q.rd | Bundle checker, a_rd_owner |
| Authority | gate table in gen_vectors.py | edurv32_pipe_commit_gate | RTL14-004 |
| Commit cycle | pipe_schedule.py | valid bits | Schedule checker |

## Defect and repair

The value path is not changed. Only rd of MEM/WB comes from a younger instruction.

```diff
-  assign mem_wb_d.rd                = id_ex_q.rd;
+  assign mem_wb_d.rd                = ex_mem_q.rd;
```

When the first instruction goes from MEM to WB, the ID/EX register holds the second instruction and the decoder works on the third. So there are two forms of this defect:

| Source of the wrong rd | Predicted first difference |
|---|---|
| ID/EX register | Cycle 5, WB, rd: expected 5, actual 9 |
| Decoder output | Cycle 5, WB, rd: expected 5, actual C |

The book gives x12 in Chapter 14 and x9 in Appendix D. Both are tested. In both cases the value 17 and the cycle are still correct.

The observed result is in evidence/CH14/hds_pl_026.csv.

## Tool and revision record

| Item | Value |
|---|---|
| Tools | Icarus Verilog 14.0 devel, Verilator 5.054, Python 3.12.3 |
| Container | hpretl/iic-osic-tools:2026.12 |
| Revision of the recorded run | 9b13bdc |
| Revision repeated from a clean copy | 97527ed, evidence/DAY3/clean_reproduction.log |
| Command | python3 common/scripts/run.py CH14 |
| Log | evidence/CH14/regression.log, parts HDS14-001: PASS, defect FAIL, repaired PASS |

## Limits

This shows functional correctness in simulation, inside the hazard-free profile. It does not show clock speed, area, power, test structures, physical sign-off or silicon behavior.
