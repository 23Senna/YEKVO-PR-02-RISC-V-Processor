# IP16-001 L4 IP: Redirect and Wrong-Path Authority Control

Written from HDS-CH-011 to 039 without RTL names (Appendix E method). The RTL map is in rtl_dossier.md.

## Purpose

Decide when the PC leaves the sequential path and take away the permission of every younger instruction on the rejected path. Selected requirement: HDS-CH-026.

## Boundary

![Boundary](../../evidence/CH16/captures/ip_boundary.png)

| Inside | Outside |
|---|---|
| Check that the decision is allowed | Branch comparison and target calculation (Chapter 7) |
| Find the younger instructions | Operand forwarding and load-use stall (Chapter 15) |
| Choose the next PC | PC register and pipeline registers (Chapter 14) |
| Next valid bits of the front stages | Register file, memory, commit gate |
| Trace of the decision | Prediction, traps, interrupts |

## Interfaces

| Interface | From | Fields | Valid when |
|---|---|---|---|
| Decision | EX | valid, permitted, condition or jump, PC, target | In the cycle in which the instruction is in EX, all from one instruction |
| Stop | MEM | valid, unhandled, PC | In the cycle in which the instruction is in MEM |
| Stall | Chapter 15 | wait | Same cycle |
| Front state | IF, ID, EX | valid bits, PC | Same cycle |
| Next state | to the registers | next PC, next valid bits, write enable | Before the clock edge |
| Trace | to the test | redirect, owner PC, target, stop, removal | Same cycle |

## Internal responsibilities

| Part | Responsibility | HDS-CH |
|---|---|---|
| Redirect qualifier | Only a valid, permitted, accepted owner redirects; decision, owner and target stay together | 002, 003, 011, 012, 016, 037 |
| Younger authority resolver | Younger = a stage nearer to IF than the owner | 018, 019, 021, 022 |
| Next-PC selector | Stop, redirect, stall, sequential | 005, 006, 015, 033 |
| Removal and acceptance generator | Next valid bits, also during a stall | 017, 023, 032, 034, 035 |
| Observation binder | Owner PC, target and removal in the same cycle | 020 |

## State ownership

The IP holds no state. The PC belongs to the PC register, the valid bits belong to the pipeline registers. The IP only tells them the next value.

## Timing, reset and status

| Topic | Rule |
|---|---|
| Decision | In the cycle in which the owner is in EX; not earlier, also not during a wait |
| Effect | At the next clock edge: two empty stages behind the owner |
| Target fetch | In the cycle after the decision |
| Reset | All stages are empty, so there is no redirect and no removal |
| Unhandled owner | Does not redirect; it stops from MEM |

## Failure signatures

| Failure | First sign |
|---|---|
| Wrong decision | redirect differs |
| Wrong target | target or fetch address differs, removal is right |
| Missing removal | valid bit differs one cycle later, PC is right |
| Removal of the owner or an older instruction | commit is missing |
| Stall wins over removal | a removed instruction is still in ID |
| Missing permission check | write or store in an empty slot |

## Trace matrix

| HDS-CH | Part | Check |
|---|---|---|
| 011 to 016 | Qualifier, next-PC selector | RTL16-001, a_redirect_owner |
| 017 to 023 | Resolver, removal | RTL16-002, a_kill_if_id, a_owner_survives, a_older_survive |
| 024 to 030 | Removal, commit gate of Chapter 14 | RTL16-004, a_rejected_* |
| 031 to 037 | Next state, reset | RTL16-003, RTL16-005 Reset |

## IP architecture gate (Appendix E)

| Question | Answer | Status |
|---|---|---|
| Is the purpose one responsibility? | Yes: permission of the path | PASS |
| Is the boundary complete? | Inside and outside table | PASS |
| Does every interface have meaning and time? | Interface table | PASS |
| Does every state have one owner? | No state inside | PASS |
| Are reset and unhandled status defined? | Timing table | PASS |
| Are failures observable? | Failure table and trace interface | PASS |
| Is every requirement linked to a check? | Trace matrix | PASS |
| Review by a second person | | OPEN |
