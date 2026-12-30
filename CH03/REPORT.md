# Chapter 3: Sequential Logic: Giving Hardware a Memory (PR-D1.03)

## 3.1 When Present Inputs Are Not Enough

### 3.1.1 Notice and Predict: Why Did the Output Stay the Same?

**Answer.** With the input d drawn in Figure 3.1 of the book and q = 0 at the start:

| Rising edge | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| d at the edge | 1 | 1 | 0 | 1 |
| q after the edge | 1 | 1 | 0 | 1 |
| q drawn in the book | 1 | 0 | 1 | 1 |

Between edges the output keeps its value, whatever d does. The q line printed in the book does not agree with its own d line at edges 2 and 3, so it looks like a drawing error.

## 3.6 A Compact HDS for a Sequential Block

All blocks use the rising clock edge and nonblocking assignments. The full HDS is in requirements/hds/HDS-CH03.md.

| Block | Reset | Priority |
|---|---|---|
| D flip-flop | None | - |
| Register, up-counter | 0 | Reset, then enable |
| Up/down counter | 0 | Reset, then enable, then direction |
| Three-state controller, sequencer | IDLE | Reset, then transition |
| Synchronizer | 0 | Reset, then shift |

### 3.6.1 Verification: State Requires Temporal Evidence

| Block | Temporal assertions |
|---|---|
| D flip-flop | Output equals the previous input |
| Register | Reset, capture, hold |
| Up-counter | Reset, hold, wrap |
| Up/down counter | Reset, hold, underflow |
| Three-state controller | Reset, recovery, busy and done never together |
| Synchronizer | Two-edge latency |
| Sequencer | Reset, one output at most, recovery, done lasts one cycle |

Problem found and fixed: in the first run Verilator reported a reset assertion failure in two tests. The test was wrong, not the design: it injected an illegal state right after reset. The injections are now one cycle away from resets, and the assertions stay as strict as before.

### 3.6.2 Notebook Exercise Track

#### NB3-001: Edge-Sampling Model

**Result: PASS.** Edges at 5, 15, 25 and 35 capture 1, 1, 0 and 0, as predicted. An extra pulse between two edges changes nothing.

![Edge sampling model: clock, data input and sampled output](evidence/CH03/captures/nb3_001.png)

- Setup and hold: the model assumes that data is stable around every edge.
- Metastability: every sample is exactly 0 or 1, so an undecided state cannot appear.
- Changes between edges do not matter, because state is updated only at an edge.

#### NB3-002: Register enable model

**Result: PASS.** Capture and hold match the prediction. If enable is ignored, the first difference is at cycle 2.

| Cycle | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| d | 5 | 6 | 7 | 8 | 9 |
| enable | 1 | 0 | 0 | 1 | 0 |
| q | 5 | 5 | 5 | 8 | 8 |

#### NB3-003: Counter Boundary Campaign

**Result: PASS.**

| Width | Period | Maximum to next | Hold at maximum | Hold at 0 | Reset near maximum |
|---|---|---|---|---|---|
| 2 | 4 | 3 to 0 | 3 | 0 | 0 |
| 3 | 8 | 7 to 0 | 7 | 0 | 0 |
| 4 | 16 | 15 to 0 | 15 | 0 | 0 |
| 5 | 32 | 31 to 0 | 31 | 0 | 0 |
| 6 | 64 | 63 to 0 | 63 | 0 | 0 |
| 7 | 128 | 127 to 0 | 127 | 0 | 0 |
| 8 | 256 | 255 to 0 | 255 | 0 | 0 |

#### NB3-004: FSM trace

**Result: PASS.**

| Case | State sequence |
|---|---|
| Legal | IDLE, WORK, DONE, IDLE |
| Delayed complete | IDLE, WORK, WORK, WORK, DONE, IDLE |
| Repeated start | IDLE, WORK, WORK, DONE, DONE, IDLE |
| Illegal-state recovery | ILLEGAL, IDLE, WORK |

#### NB3-005: Timing Budget

**Result: PASS.** Educational timing arithmetic, not target silicon capability.

| Combinational delay | Minimum period | Frequency |
|---|---|---|
| 900 ps | 1260 ps | 794 MHz |
| 1800 ps (book values) | 2160 ps | 463 MHz |
| 3600 ps | 3960 ps | 253 MHz |

The book values: 120 + 1800 + 90 + 150 = 2160 ps. The other 360 ps is a fixed cost.

#### NB3-006: Synchronizer Intuition

**Result: PASS.** Normalized constants. Actual MTBF depends on characterized technology and approved analysis assumptions.

| Change | Relative failure rate | Relative MTBF |
|---|---|---|
| Baseline | 1 | 1 |
| Destination clock doubled | 2 | 0.5 |
| Event rate doubled | 2 | 0.5 |
| Resolution time + 1 time constant | 0.368 | 2.7 |
| Resolution time + 5 | 0.0067 | 148.4 |

## 3.7 RTL Exercise Track

Command: `python3 common/scripts/run.py CH03`. Seed: 20261229.

![Chapter 3 regression](evidence/CH03/captures/regression.png)

#### RTL3-001: One-bit D flip-flop

**Result: PASS.** 160 checks. The input also changes between edges and after the falling edge.

Deliberate defects, then repair:

{{csv evidence/CH03/defects.csv|defect,before,with_defect,repaired|exercise=RTL3-001}}

![Wrong active edge: the output changes at the falling edge](evidence/CH03/waves/RTL3-001_defect1.png)

#### RTL3-002: Parameterized register

**Result: PASS.** 618 checks with widths 1, 8 and 32: reset, capture and hold.

Deliberate defects, then repair:

{{csv evidence/CH03/defects.csv|defect,before,with_defect,repaired|exercise=RTL3-002}}

![Enable missing: the register does not hold its value](evidence/CH03/waves/RTL3-002_defect1.png)

#### RTL3-003: Up-counter with enable

**Result: PASS.** 3,360 checks with widths 2 to 8: reset, disabled hold and wraparound.

![Logic diagram of the up-counter: reset has priority over enable](evidence/CH03/captures/logic_diagram.png)

Deliberate defects, then repair:

{{csv evidence/CH03/defects.csv|defect,before,with_defect,repaired|exercise=RTL3-003}}

![Counter stops at the maximum instead of wrapping](evidence/CH03/waves/RTL3-003_defect1.png)

#### RTL3-004: Up/Down Counter

**Result: PASS.** 347 checks. Priority: reset, then enable, then direction. Tested: decrement at zero, increment at maximum, direction change on adjacent cycles, disabled cycle during a direction change, and reset with enable active.

Deliberate defects, then repair:

{{csv evidence/CH03/defects.csv|defect,before,with_defect,repaired|exercise=RTL3-004}}

![Down counter that stops at zero](evidence/CH03/waves/RTL3-004_defect1.png)

#### RTL3-005: FSM Recovery

**Result: PASS.** 336 checks. Every legal transition was tested. A forced illegal state gives inactive outputs and returns to IDLE after one edge.

Deliberate defects, then repair:

{{csv evidence/CH03/defects.csv|defect,before,with_defect,repaired|exercise=RTL3-005}}

![Illegal-state recovery removed](evidence/CH03/waves/RTL3-005_defect1.png)

#### RTL3-006: Two-flop synchronizer

**Result: PASS.** 122 checks of the two-edge latency. Simulation cannot prove metastability behaviour, MTBF, setup or hold.

Deliberate defects, then repair:

{{csv evidence/CH03/defects.csv|defect,before,with_defect,repaired|exercise=RTL3-006}}

![Blocking assignments: the output is one edge early](evidence/CH03/waves/RTL3-006_defect1.png)

### 3.7.1 ISA Exercise Track: State Behind Instruction Execution

#### ISA3-001: Program-Counter State Trace

**Result: PASS.**

| Cycle | PC before edge | Event | PC after edge |
|---|---|---|---|
| 0 | 0x00000000 | Reset active | 0x00000000 |
| 1 | 0x00000000 | Normal advance | 0x00000004 |
| 2 | 0x00000004 | Normal advance | 0x00000008 |
| 3 | 0x00000008 | Branch selected | 0x00000020 |

#### ISA3-002: Register Persistence

**Result: PASS.**

| Cycle | Event | x5 stored | Combinational "register" |
|---|---|---|---|
| 1 | No write | 7 | No value |
| 2 | Unrelated instruction | 7 | No value |
| 3 | Write 42 | 42 | 42 |
| 4 | Read x5 | 42 | No value |

A combinational block only follows its present input. When the write data goes away the value is gone, so it cannot keep program state.

#### ISA3-003: Retirement Counter

**Result: PASS.**

| Question | Answer |
|---|---|
| When does it increment? | When one instruction retires in that cycle |
| When does it hold? | On a stall, a flush, or any cycle without a retirement |
| What does wraparound mean? | The count is modulo 2^N; software sees a small number after a large one |
| Why is the width a specification issue? | Software can see it, and it limits how long a measurement can be |

#### ISA3-004: State Inventory

**Result: PASS.**

| Structure | Class |
|---|---|
| PC | Architectural |
| General-purpose register file | Architectural |
| CSR | Architectural (not in the current profile) |
| Pipeline register | Microarchitectural |
| Memory request FSM | Interface |
| Interrupt pending bit | Not yet defined |
| Decoder combinational output | Not state; recomputed every cycle |

### 3.7.2 Integrated Mini Project: A Verified Control Sequencer

**Result: PASS.** 358 checks against an independent transition table (evidence/CH03/sequencer_trace.csv).

![State diagram of the Control Sequencer](evidence/CH03/captures/state_diagram.png)

| State | load_enable | execute_enable | done |
|---|---|---|---|
| IDLE | 0 | 0 | 0 |
| LOAD | 1 | 0 | 0 |
| EXECUTE | 0 | 1 | 0 |
| DONE | 0 | 0 | 1 |
| Illegal (4 to 7) | 0 | 0 | 0 |

![GTKWave capture of the clean Control Sequencer: clock and reset trace](evidence/CH03/captures/gtkwave_sequencer.png)

All ten required sequences are covered: reset to IDLE, start to LOAD, delayed load, move to EXECUTE, delayed execute, DONE, return to IDLE, repeated start, illegal-state recovery, and reset from each active state.

Deliberate defects, then repair:

{{csv evidence/CH03/defects.csv|defect,before,with_defect,repaired|exercise=Control Sequencer}}

![Transition LOAD to EXECUTE removed: the state stays at 1](evidence/CH03/waves/Control Sequencer_defect1.png)

**Output decision ADR-CH03-001:** Moore outputs, so they depend only on the stored state and stay stable for the whole cycle. Status: accepted.

**Reflection.** A multi-cycle processor uses the same pattern: fetch, decode, execute and write-back replace LOAD and EXECUTE, and each state waits for its own completion signal. A bus controller does the same with request and acknowledge.

## 3.8 AI Companion: Review Temporal Meaning, Not Just Syntax

### 3.8.1 Engineering Decision: Sequential Design Baseline

ADR-CH03-002: Chapter 3 blocks use a synchronous active-high reset, the book's baseline. Chapter 7 uses an asynchronous active-low reset, so new blocks from Day 2 on use that style. The ALU, register file and decoder have no reset. Status: accepted.

## 3.9 EduRV-32 Processor Progress

| Inherited | New | Still missing |
|---|---|---|
| Combinational blocks | Flip-flop, register, counters, state machines, synchronizer | Arithmetic, register file |

### 3.9.1 Engineering Confidence Check

OPEN. Answered by the participant: 4 of 24 Yes, 20 Not yet (CH03/confidence_check.md).
