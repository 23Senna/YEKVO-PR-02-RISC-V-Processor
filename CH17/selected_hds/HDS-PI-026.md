# HDS-PI-026 The same instruction on both sides of every connection

Every field that crosses a boundary belongs to the intended instruction and arrives in the intended cycle.

## Meaning in plain words

A register number, a value and a write enable can each be correct and still belong to three different instructions. Then every block works and the processor is wrong. So each connection is checked with the question: whose value is this, and from which cycle?

## Architecture view

![HDS-PI-026](../../evidence/CH17/captures/hds_pi_026.png)

| Object | Owner | Question |
|---|---|---|
| Identity | PC in each pipeline register | Which instruction is this? |
| Fields | The same pipeline register | Were they captured at the same clock edge? |
| Transport | Row in the connection matrix | Which stage, which cycle? |
| Permission | Valid bit and status | May this instruction have an effect? |
| Effect | Memory port, register file | Do all fields come from one instruction? |

## Where it is realized

| Boundary | Rows | Check |
|---|---|---|
| ID/EX, EX/MEM, MEM/WB | C11, C20, C33 | Bundle checker, a_id_ex_same, a_ex_mem_same, a_mem_wb_same |
| Forwarding | C15 to C19 | Bundle checker, a_operand_a, a_operand_b, a_producer_a, a_producer_b |
| Store | C30, C31 | Request checker, a_store_owner, a_store_commit |
| Commit | C34 to C37 | Architecture checker, a_commit_owner, a_commit_rf |

## Failure signatures (predicted before the run)

| No | Broken connection | First sign in the programs |
|---|---|---|
| 1 | C36: commit takes rd from EX/MEM | golden, cycle 5: rd expected 2, actual 3. The value 10 is right. |
| 6 | C31: byte enable one cycle late | golden, cycle 12: byte enable expected 1111, actual 0000. Address and data are right. |
| 7 | C33: load value with the rd of ID/EX | store_chain, cycle 9: rd in WB expected 6, actual 0 |

## Limits

Functional simulation with memories that answer in the same cycle. No claim about wait states, clock domains, traps, prediction, clock speed, test structures, physical sign-off or silicon.
