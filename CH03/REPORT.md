# Chapter 3 - Sequential Logic (PR-D1.03)

**Goal.** Store values, count, and move through controlled states with a clear clock and reset contract.

**Baseline.** Rising clock edge, synchronous active-high reset, nonblocking assignments.

## 3.1 Work completed

| Exercise | Work | Result |
|---|---|---|
| NB3-001 to 006 | Sampling, enable, counter, FSM, timing budget, synchronizer | PASS |
| RTL3-001 | D flip-flop | PASS |
| RTL3-002 | Parameterized register, widths 1, 8, 32 | PASS |
| RTL3-003 | Up-counter with enable, widths 2 to 8 | PASS |
| RTL3-004 | Up/down counter | PASS |
| RTL3-005 | Three-state controller with forced illegal state | PASS |
| RTL3-006 | Two-flop synchronizer | PASS |
| ISA3-001 to 004 | PC trace, persistence, retirement counter, state inventory | PASS |
| Mini-project | Verified Control Sequencer | PASS |

## 3.2 Predictions and observations

| Prediction | Observed |
|---|---|
| Changes between edges are ignored | Same |
| 15 + 1 becomes 0 and 0 - 1 becomes 15 in four bits | Same |
| Reset wins over enable | Same |
| Illegal state goes to IDLE after one edge | Same |
| Blocking assignments make the synchronizer one edge early | Same |
| Minimum period 2.16 ns, about 463 MHz | Same. This is educational arithmetic, not silicon capability. |

![Edge sampling model: clock, data input and sampled output](evidence/CH03/captures/nb3_001.png)

## 3.3 State diagram of the Control Sequencer

![State diagram of the Control Sequencer](evidence/CH03/captures/state_diagram.png)

| State | load_enable | execute_enable | done |
|---|---|---|---|
| IDLE | 0 | 0 | 0 |
| LOAD | 1 | 0 | 0 |
| EXECUTE | 0 | 1 | 0 |
| DONE | 0 | 0 | 1 |
| Illegal (4 to 7) | 0 | 0 | 0 |

The outputs are Moore outputs, so they depend only on the stored state (ADR-CH03-001).

## 3.4 Clock and reset trace

![GTKWave capture of the clean Control Sequencer](evidence/CH03/captures/gtkwave_sequencer.png)

All ten required sequences are covered: reset, start, delayed load, EXECUTE, delayed execute, DONE, return to IDLE, repeated start, illegal-state recovery, and reset from each active state.

## 3.5 Assertions

| Block | Assertions |
|---|---|
| Flip-flop | Output equals the previous input |
| Register | Reset, capture, hold |
| Up-counter | Reset, hold, wrap |
| Up/down counter | Reset, hold, underflow |
| Controller | Reset, recovery, busy and done never together |
| Synchronizer | Two-edge latency |
| Sequencer | Reset, one output at most, recovery, done lasts one cycle |

## 3.6 Regression

Command: `python3 common/scripts/run.py CH03`. Seed: 20261229.

![Chapter 3 regression](evidence/CH03/captures/regression.png)

## 3.7 PASS-FAIL-PASS

{{csv evidence/CH03/defects.csv|exercise,defect,before,with_defect,repaired}}

![Transition LOAD to EXECUTE removed: the state stays at 1](evidence/CH03/waves/Control Sequencer_defect1.png)

![Synchronizer with blocking assignments: output one edge early](evidence/CH03/waves/RTL3-006_defect1.png)

![Down counter that stops at zero](evidence/CH03/waves/RTL3-004_defect1.png)

## 3.8 Problem found and fixed

In the first run Verilator reported a reset assertion failure in two tests. The cause was the test, not the design: it injected an illegal state in the cycle right after reset. The injections are now spaced one cycle away from resets, and the assertions were kept as strict as before.

## 3.9 Open items and limits

- Chapter 7 uses an active-low asynchronous reset. The reset style must be settled before Day 2 integration (ADR-CH03-002).
- Simulation cannot prove metastability behaviour, MTBF, setup or hold.
