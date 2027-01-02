# HDS-DH-026 The youngest legal older producer supplies the operand, or the reader waits

Golden case: add x5, x2, x3 followed by sub x6, x5, x4, with x2 = 10, x3 = 7, x4 = 3 and old x5 = 100 (decimal).

## Architecture view

![HDS-DH-026](../../evidence/CH15/captures/hds_dh_026.png)

| Owner | Responsibility | Parts |
|---|---|---|
| Reader | Which registers are really read? | edurv32_source_use; rs1, rs2 and use bits in ID/EX |
| Producer identity | Which older instruction owns the value? | edurv32_hazard_compare |
| Availability | Does the value exist yet? | is_load in EX/MEM and ID/EX |
| Selection | Youngest first | edurv32_forward_select |
| Value | Bring the value to EX | edurv32_operand_mux, WB to ID path |
| Time | Wait when the value does not exist yet | edurv32_stall_control; PC, IF/ID, ID/EX |

## Signals and state

| Cycle | add x5, x2, x3 | sub x6, x5, x4 | Important values |
|---|---|---|---|
| 1 | IF | - | PC = 0 |
| 2 | ID | IF | x2 = 10, x3 = 7 |
| 3 | EX | ID | 10 + 7 = 17; the register file still gives x5 = 100 to sub |
| 4 | MEM | EX | EX/MEM: rd = 5, result = 17, ready. rs1 = 5 matches, select = 10, 17 - 3 = 14 |
| 5 | WB | MEM | x5 = 17 is written at the end of the cycle |
| 6 | - | WB | x6 = 14 is written |

## Priority and availability

| Case | EX/MEM | MEM/WB | Selected |
|---|---|---|---|
| addi x5,x0,1; addi x5,x0,2; add x6,x5,x0 | x5 = 2 | x5 = 1 | EX/MEM, x6 = 2 |
| lw x5,0(x10); addi x6,x5,1 | load, not ready | - | one stall, then MEM/WB |
| addi x0,x20,5; add x6,x0,x5 | rd = 0 | - | register file, 0 |

## Model, RTL and check

| Responsibility | Independent model | RTL | Check |
|---|---|---|---|
| Result | CH11/model/step_model.py | forwarding muxes, ALU | Commit comparison |
| Producer, source, stall | CH15/model/availability.py | compare, select, stall control | Source checker |
| Operand value | rs1 and rs2 of the step model | ex_rs1_value, ex_rs2_value | Bundle checker |
| Hold and empty slot | availability.py | pc_en, if_id_en, id_ex_valid | Schedule checker, a_stall_* |

## Defects and repair

```diff
-    if (1'b0)       sel_a_o = ex_mem_ready_i ? 2'b10 : 2'b00;
+    if (a_young)    sel_a_o = ex_mem_ready_i ? 2'b10 : 2'b00;
```

| Defect | Predicted first difference | Predicted wrong result |
|---|---|---|
| EX/MEM forwarding of rs1 is missing | golden, cycle 4, EX, select: expected 2, actual 0 | x6 = 97 instead of 14 |
| MEM/WB has priority over EX/MEM | priority, cycle 5, EX, select: expected 2, actual 1 | x6 = 1 instead of 2 |

The ALU is correct in both cases. The first error is the choice of the operand. The observed result is in evidence/CH15/hds_dh_026.csv.

## Tool and revision record

| Item | Value |
|---|---|
| Tools | Icarus Verilog 14.0 devel, Verilator 5.054, Python 3.12.3 |
| Container | hpretl/iic-osic-tools:2026.12 |
| Command | python3 common/scripts/run.py CH15 |
| Log | evidence/CH15/regression.log, parts HDS15-001 |
| First run | 2 January 2027, after commit b8e7bb0 (contracts, predictions, RTL, tests) |
| Results | 46 of 46 clean checks PASS; 58 of 58 defects detected and repaired; 11 of 11 first differences as predicted |

## Limits

This shows functional correctness in simulation with zero-wait memory. It does not show control hazards, clock speed, area, power, test structures, physical sign-off or silicon behavior.
