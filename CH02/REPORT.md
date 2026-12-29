# Chapter 2 - Combinational Logic (PR-D1.02)

**Goal.** Build the selection, decode, priority and comparison blocks a processor needs, without any memory.

## 2.1 Work completed

| Exercise | Work | Result |
|---|---|---|
| NB02-001 | Mux and decoder explorer, vectors exported | PASS |
| NB02-002 | Boolean equivalence checker | PASS |
| NB02-003 | Critical-path estimator | PASS |
| RTL02-001 | Parameterized mux with 2, 3 and 4 sources | PASS |
| RTL02-002 | 5-to-32 decoder, all 32 indices | PASS |
| RTL02-003 | 8-input priority encoder, all 256 patterns | PASS |
| RTL02-004 | Signed and unsigned comparator, 345 pairs | PASS |
| ISA02-001 to 003 | Opcode patterns, field routing, extension choice | PASS |
| Mini-project | Instruction Field Router, 384 notebook/RTL pairs | PASS |

## 2.2 Predictions and observations

| Prediction | Observed |
|---|---|
| Off-by-one decoder shift fails first at index 0, and at every index | Same |
| Reversed priority first fails at request 00000011 | Same |
| Missing signed compare first fails at a = 0, b = 80000000 | Same |
| Decoder alias fails only at index 31 | Same |
| Serial four-input AND needs 3 gate delays, balanced tree 2 | Same |
| Wrong simplification a + c differs from ab + c at a=1, b=0, c=0 | Same |

## 2.3 Logic diagram of the field router

```
word[19:15] rs1 --|0
word[24:20] rs2 --|1  3-input mux ---- field_o ---- 5-to-32 decoder ---- onehot_o
word[11:7]  rd  --|2       |                              |
sel_i ---------------------+---- sel = 3 ---- illegal_o --+ (disables decoder)
```

## 2.4 Contracts

| Block | Rule for illegal or empty input |
|---|---|
| Mux | Selector without a source gives 0 and a flag. Bad parameters stop elaboration. |
| Decoder | Disabled gives all zero |
| Priority encoder | Request 7 is highest. No request gives valid = 0 |
| Field router | Selector 11 gives field 0, no decode line and illegal = 1 |

## 2.5 Opcode patterns

| Word | Bits [6:0] |
|---|---|
| 0x003100B3 | 0110011 |
| 0x00012083 | 0000011 |
| 0x00112223 | 0100011 |
| 0x00000013 | 0010011 |

All four patterns are different, so a decoder can turn each one into its own control line.

## 2.6 Regression

Command: `python3 common/scripts/run.py CH02`. Seed: 20261229.

![Chapter 2 regression](evidence/CH02/captures/regression.png)

## 2.7 PASS-FAIL-PASS

{{csv evidence/CH02/defects.csv|exercise,defect,before,with_defect,repaired}}

![Reversed priority: request 00000011 gives index 0 instead of 1](evidence/CH02/waves/RTL02-003_defect1.png)

![Swapped rs1 and rs2 in the field router](evidence/CH02/waves/Field Router_defect1.png)

## 2.8 Decision and limits

ADR-CH02-001: an illegal selector forces zero and raises an error flag, because index 0 alone is a legal register.

The delay numbers are unit values for teaching. No timing tool was run, and the router does not execute any instruction.
