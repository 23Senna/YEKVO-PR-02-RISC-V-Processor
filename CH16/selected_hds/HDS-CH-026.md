# HDS-CH-026 A younger instruction removed by an older redirect has no effect

Golden case: beq x0, x0, +12; addi x6, x0, 99; addi x8, x0, 88; addi x7, x0, 7.

## Meaning in plain words

beq decides that the two following instructions do not belong to the program. They were already fetched. They may be calculated, but they may not change a register, the memory or the PC.

## Architecture view

![HDS-CH-026](../../evidence/CH16/captures/hds_ch_026.png)

| Object | Owner | Question |
|---|---|---|
| Decision | Instruction in EX | Is it a valid, permitted branch or jump with a true condition? |
| Target | The same instruction | Where does the program continue? |
| Age | Stage order | Which instructions are younger than the owner? |
| Authority | Valid bit in each pipeline register | May this instruction have an effect? |
| Effect | Register write, store, redirect | Is the valid bit checked at each of them? |

## Flow

| Cycle | beq | addi x6 | addi x8 | addi x7 |
|---|---|---|---|---|
| 1 | IF | | | |
| 2 | ID | IF | | |
| 3 | EX, redirect | ID, removed | IF, removed | |
| 4 | MEM | old bits in EX, valid = 0 | - | IF |
| 5 | WB | old bits in MEM, valid = 0 | - | ID |
| 6 | - | old bits in WB, valid = 0, no write | - | EX |
| 8 | - | - | - | WB, x7 = 7 |

## Failure signatures (predicted before the run)

| No | Failure | First sign |
|---|---|---|
| 1 | The instruction in ID is not removed | cycle 3: kill expected 011, actual 001; cycle 4: EX is valid; x6 = 99 in cycle 6. The PC is still right. |
| 2 | The write is not checked by the valid bit | cycle 6: register write in an empty slot, x6 = 99 |
| 3 | Wrong target | cycle 3: target; cycle 4: fetch address |

## Model, RTL and check

| Responsibility | Independent model | RTL | Check |
|---|---|---|---|
| Accepted path | CH11/model/step_model.py | - | Commit comparison |
| Owner, age, removal | CH16/model/authority.py | edurv32_redirect_qualify, edurv32_kill_gen | Control checker |
| Empty slots | authority.py | edurv32_flow_next, valid bits | Schedule checker, a_kill_if_id |
| No effect | Shadow ledger | edurv32_pipe_commit_gate | Invariant checker, a_rejected_* |

## Defect and repair

```diff
-  assign kill_id_o = stop_i;
+  assign kill_id_o = redirect_i || stop_i;
```

The observed result is in evidence/CH16/hds_ch_026.csv.

## Comparison with the chapter

| Point | This file | Figure 16.2 and 16.3 of the chapter |
|---|---|---|
| Owners | Decision, target, age, authority, effect | Redirect owner, younger work, authority control, effect owners. Same parts, other names |
| Removal | Valid bit in the pipeline registers, checked again at each effect | Valid bits, acceptance or effect enables are all allowed |
| Failures | Missing removal, write without the valid bit, wrong target | Also names false removal: an instruction is removed without a redirect |
| Result of the comparison | False removal was not in the three predictions. It is tested in ISA16-002 and in the defect list | - |

## Limits

Functional simulation with zero-wait memory. No claim about prediction, traps, interrupts, clock speed, area, test structures, physical sign-off or silicon.
