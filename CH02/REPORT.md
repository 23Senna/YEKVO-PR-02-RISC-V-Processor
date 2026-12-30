# Chapter 2: Combinational Logic: Building Paths Without Memory (PR-D1.02)

## 2.1 From Primitive Gates to Processor Paths

### 2.1.1 Notice and Predict: Which Input Reaches the Output?

Predicted and committed before the run. 

| Register | Immediate | Selection | Predicted output |
|---|---|---|---|
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 1 |
| Same value | Same value | Any | The shared value; the selection cannot be seen |
| Different | Different | Changes | Moves to the other value after the delay and may glitch |

## 2.5 Combinational Block HDS: What Must Be Explicit

The full HDS is in requirements/hds/HDS-CH02.md. Behaviour for illegal or empty input:

| Block | Rule |
|---|---|
| Mux | A selector without a source gives 0 and a flag; bad parameters stop elaboration |
| Decoder | Disabled gives all zero |
| Priority encoder | Request 7 is highest; no request gives valid = 0 |
| Field router | Selector 11 gives field 0, no decode line and illegal = 1 |

## 2.6 Notebook Exercise Track

#### NB02-001: Multiplexer and Decoder Explorer

**Result: PASS.** Selectors 0, 1, 2, 3 return sources 0, 1, 2, 3 as predicted.

| Check | Result |
|---|---|
| Enabled decoder is one-hot, N = 1 to 5 | Holds |
| Disabled decoder is zero, N = 1 to 5 | Holds |
| Defect: off-by-one shift | First failure at index 0; all 32 indices fail |
| Vectors exported for RTL | 384 router and 345 comparator vectors, seed 20261229 |

#### NB02-002: Boolean Simplification Checker

**Result: PASS.**

| Comparison with the canonical form | Result |
|---|---|
| ab + c | Equivalent for all 8 inputs |
| a + c (deliberately wrong) | Counterexample a=1, b=0, c=0: canonical 0, wrong form 1 |

#### NB02-003: Critical-Path Estimator

**Result: PASS.** The delays are unit values for teaching, not real gate data.

| Network | Total delay | Critical path |
|---|---|---|
| Serial four-input AND | 3 | a, g1, g2, g3 |
| Balanced tree | 2 | a, g1, g3 |
| Field router (illustrative) | 7 | sel, compare, and-or, decode |

### 2.6.1 RTL Exercise Track

Command: `python3 common/scripts/run.py CH02`. Seed: 20261229.

![Chapter 2 regression](evidence/CH02/captures/regression.png)

#### RTL02-001: Parameterized Multiplexer

**Result: PASS.** 2,460 checks with 2, 3 and 4 sources. Unsupported settings (1 or 17 sources, width 0) stop at elaboration.

Deliberate defects, then repair:

{{csv evidence/CH02/defects.csv|defect,before,with_defect,repaired|exercise=RTL02-001}}

![Selector mapping reversed](evidence/CH02/waves/RTL02-001_defect1.png)

#### RTL02-002: Register-Select Decoder

**Result: PASS.** 2,368 checks: all 32 indices, enabled and disabled. Two assertions check zero when disabled and one-hot when enabled.

Deliberate defects, then repair:

{{csv evidence/CH02/defects.csv|defect,before,with_defect,repaired|exercise=RTL02-002}}

![Decoder alias: index 31 drives line 30](evidence/CH02/waves/RTL02-002_defect1.png)

#### RTL02-003: Eight-Input Priority Encoder

**Result: PASS.** All 256 request patterns checked. Bit 7 has the highest priority.

Deliberate defects, then repair:

{{csv evidence/CH02/defects.csv|defect,before,with_defect,repaired|exercise=RTL02-003}}

![Reversed priority: request 00000011 gives index 0 instead of 1](evidence/CH02/waves/RTL02-003_defect1.png)

#### RTL02-004: Signed and Unsigned Comparator

**Result: PASS.** 345 pairs: all combinations of 00000000, 00000001, 7FFFFFFF, 80000000 and FFFFFFFF, and seeded random pairs.

Deliberate defects, then repair:

{{csv evidence/CH02/defects.csv|defect,before,with_defect,repaired|exercise=RTL02-004}}

![Signed compare missing: first failure at a = 00000000, b = 80000000](evidence/CH02/waves/RTL02-004_defect1.png)

### 2.6.2 ISA Exercise Track: Bits Become Routed Fields

#### ISA02-001: Opcode Pattern Preview

**Result: PASS.**

| Word | Bits [6:0] | One-hot category |
|---|---|---|
| 0x003100B3 | 0110011 | 0001 |
| 0x00012083 | 0000011 | 1000 |
| 0x00112223 | 0100011 | 0010 |
| 0x00000013 | 0010011 | 0100 |

All four patterns are different, none is equal. A decoder compares the seven bits with each known pattern and raises one line per category.

#### ISA02-002: Register-Field Routing

**Result: PASS.** The selector copies one field to the output. The word stays the same for every selection.

| Word | [19:15] | [24:20] | [11:7] | Word unchanged |
|---|---|---|---|---|
| 0x003100B3 | 2 | 3 | 1 | Yes |
| 0x00012083 | 2 | 0 | 1 | Yes |
| 0x00112223 | 2 | 1 | 4 | Yes |
| 0x00000013 | 0 | 0 | 0 | Yes |

#### ISA02-003: Immediate Source Selection Preview

**Result: PASS.**

| Selection | Reading of FFD (12 bits) | 32-bit value |
|---|---|---|
| 0 | Zero-extended | 00000FFD |
| 1 | Sign-extended | FFFFFFFD |

The 12 stored bits are the same for both. The kind of instruction decides which one is needed, so control logic must drive the selection.

## 2.7 Integrated Mini Project: Instruction Field Router

**Result: PASS.**

| Component | Result |
|---|---|
| Notebook | Fields, selector output, one-hot output and illegal selector modelled; vectors exported |
| RTL | Three 5-bit fields, 2-bit selector, selected field, 32-bit one-hot output, illegal flag |
| ISA | rs1, rs2 and rd positions of sample words connected to the router |
| Verification | 384 notebook and RTL pairs, all selectors, all 32 indices, 0 mismatches (evidence/CH02/router_crosscheck.csv) |

![Logic diagram of the field router](evidence/CH02/captures/field_router.png)

![Correct field router: selectors 0, 1 and 2 give rs1, rs2 and rd; selector 3 is illegal](evidence/CH02/waves/Field Router_clean.png)

Deliberate defects, then repair:

{{csv evidence/CH02/defects.csv|defect,before,with_defect,repaired|exercise=Field Router}}

![Swapped rs1 and rs2 in the field router](evidence/CH02/waves/Field Router_defect1.png)

**Engineering decision ADR-CH02-001:** an illegal selector forces zero and raises an error flag. Status: proposed.

### 2.7.1 Reusable-IP Package for the Chapter

CH02/ip_manifest.md lists the revision, parameters, hashes, tests, assertions, defects, synthesis status and limits of all five blocks.

## 2.8 Engineering Decision: Safe Default or Error Visibility?

Both are used: safe output plus an explicit error flag. Zero alone is not enough, because index 0 is a legal register. The cost is one extra output.

### 2.8.2 EduRV-32 Processor Progress

| Inherited | New | Still missing |
|---|---|---|
| Gates and bit fields | Mux, decoder, priority encoder, comparator, field router | Storage, arithmetic |

## 2.9 Engineering Confidence Check

OPEN. Answered by the participant: 3 of 22 Yes, 19 Not yet (CH02/confidence_check.md). The delay numbers are teaching values, no timing tool was run, and the router does not execute instructions.
