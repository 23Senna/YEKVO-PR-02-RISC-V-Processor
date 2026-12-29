# CH05 written answers

## ISA5-001 source-register selection

| rs1 | rs2 | rs1 code | rs2 code |
|---|---|---|---|
| x1 | x2 | 00001 | 00010 |
| x5 | x12 | 00101 | 01100 |
| x0 | x31 | 00000 | 11111 |
| x10 | x10 | 01010 | 01010 |

## ISA5-002 x0 as source and destination

As a source, the register file already returns 0, so the ALU receives an ordinary operand and needs no special case. As a destination, the ISA defines x0 as always zero. The register file suppresses the write, so a later write-back to rd = x0 changes nothing visible.

## ISA5-003 manual pre-decode trace

| Step | Operation | rs1 (value) | rs2 (value) | rd | ALU code | Result |
|---|---|---|---|---|---|---|
| 1 | ADD | x5 (7) | x12 (11) | x7 | 0 | 18 |
| 2 | SUB | x7 (18) | x5 (7) | x8 | 1 | 11 |
| 3 | XOR | x8 (11) | x8 (11) | x9 | 4 | 0 |
| 4 | ADD | x5 (7) | x12 (11) | x0 | 0 | 18, x0 stays 0 |
| 5 | ADD | x0 (0) | x7 (18) | x6 | 0 | 18 |

## ISA5-004 bridge observation

| Needed from the opaque word | Drives |
|---|---|
| rs1, 5 bits | Read address 1 |
| rs2, 5 bits | Read address 2 |
| rd, 5 bits | Future write address |
| Operation intent | 4-bit ALU code |

## Root-cause record: writable x0

| Field | Content |
|---|---|
| Observed | x0 returned DEADBEEF |
| Expected | x0 returns 0 |
| Trigger | Write to address 0 |
| Violated requirements | HDS-RF-003 and HDS-RF-004 |
| Root cause | x0 treated as ordinary storage |
| Repair | Suppress writes to address 0 and force zero on reads |
| Regression | Directed, random, assertion, defect and ALU integration runs, all PASS |

## Timing path

Read address, register-file selection and ALU now form one combinational path, so their delays add. No timing tool was run.
