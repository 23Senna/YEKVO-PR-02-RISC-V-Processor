# Chapter 5 - Register File (PR-D1.05)

**Goal.** Build the 32 registers of RV32I with a fixed zero register, and connect them to the unchanged Chapter 4 ALU.

## 5.1 Work completed

| Exercise | Work | Result |
|---|---|---|
| NB5-001 | Register-state model, 35 unit tests | PASS |
| NB5-002 | Collision timeline | PASS |
| NB5-003 | Random scoreboard, 1,000 cycles | PASS |
| NB5-004 | Smallest sequences that expose two defects | PASS |
| RTL5-001 | One-write, one-read bank | PASS |
| RTL5-002 | Two read ports, all 1,024 address pairs | PASS |
| RTL5-003 | x0 protection | PASS |
| RTL5-004 | Complete register file, 43 directed and 1,000 random cycles | PASS |
| RTL5-005 | Register file with ALU, 661 cycles | PASS |
| ISA5-001 to 004 | Register selection, x0, trace, bridge | PASS |
| Mini-project | Verified Register-ALU Slice | PASS |

## 5.2 Contract and logic diagram

| Rule | Value |
|---|---|
| Registers | 32 registers of 32 bits, two read ports, one write port |
| x0 | Always reads 0; writes are ignored |
| Write | Rising edge, only when we = 1 |
| Read | Combinational |
| Same address read and write | Old value before the edge, new value after |
| Reset | None; x1 to x31 are unknown until written |

![Logic diagram: register file connected to the ALU](evidence/CH05/captures/logic_diagram.png)

## 5.3 x0 test and collision

| Test | Predicted | Observed |
|---|---|---|
| Write DEADBEEF to x0, read both ports | 0 and 0 | Same |
| x5 = 7, write 9 while reading | 7 before, 9 after | Same |
| Write disabled | Value kept | Same |
| Unknown read address | Unknown data, not zero | Same (four-state simulator) |

## 5.4 Read and write trace

![GTKWave capture: write, disabled write, write to x0 and same-address collision](evidence/CH05/captures/gtkwave_regfile.png)

The first 60 cycles are listed in evidence/CH05/regfile_trace.csv.

## 5.5 Integration with the ALU

| Operation | rs1 | rs2 | Result |
|---|---|---|---|
| ADD x5, x12 | 7 | 11 | 00000012 (18) |
| SUB x1, x2 | 5 | 3 | 00000002 |
| SUB x2, x1 | 3 | 5 | FFFFFFFE |
| AND, OR, XOR x1, x2 | 5 | 3 | 1, 7, 6 |
| SLL x1, x11 | 5 | 4 | 00000050 |
| SRL x4, x11 | 80000000 | 4 | 08000000 |
| SRA x4, x11 | 80000000 | 4 | F8000000 |
| SLT x3, x1 | FFFFFFFF | 5 | 1 |
| SLTU x3, x1 | FFFFFFFF | 5 | 0 |
| ADD x0, x1 | 0 | 5 | 5 |
| Illegal code A | 5 | 3 | 0, illegal = 1 |

x10 holds 20 hexadecimal (32), so shifting by x10 gives a shift of 0, because only five bits are used.

## 5.6 Coverage

{{csv evidence/CH05/regfile_coverage.csv}}

## 5.7 Regression

Command: `python3 common/scripts/run.py CH05`. Seed: 20261229.

![Chapter 5 regression](evidence/CH05/captures/regression.png)

## 5.8 PASS-FAIL-PASS

{{csv evidence/CH05/defects.csv|exercise,defect,before,with_defect,repaired}}

![Wrong collision behaviour: the new value appears before the edge](evidence/CH05/waves/RTL5-004_defect1.png)

![Port 2 uses the port 1 address in the slice](evidence/CH05/waves/RTL5-005 Slice_defect1.png)

## 5.9 Decisions and limits

- ADR-CH05-001: no reset for x1 to x31.
- ADR-CH05-002: no bypass inside the register file. A later pipeline must handle this case.
- Unknown-value checks need a four-state simulator, so they run in Icarus only.
- No timing, FPGA or memory-macro result is claimed.
