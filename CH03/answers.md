# CH03 written answers

## ISA3-001 program-counter trace

| Cycle | PC before edge | Event | PC after edge |
|---|---|---|---|
| 0 | 0x00000000 | Reset active | 0x00000000 |
| 1 | 0x00000000 | Normal advance | 0x00000004 |
| 2 | 0x00000004 | Normal advance | 0x00000008 |
| 3 | 0x00000008 | Branch selected | 0x00000020 |

## ISA3-002 register persistence

| Cycle | Event | x5 stored | Combinational "register" |
|---|---|---|---|
| 1 | No write | 7 | Nothing drives it |
| 2 | Unrelated instruction | 7 | Nothing drives it |
| 3 | Write 42 | 42 | 42 |
| 4 | Read x5 | 42 | Nothing drives it |

A combinational block only follows its present input. When the write data goes away the value is gone, so it cannot hold program state.

## ISA3-003 retirement counter

- It increments when one instruction retires in that cycle.
- It holds on a stall, a flush, or any cycle without a retirement.
- Wraparound means the count is modulo 2^N; software sees a small number after a large one.
- The width is visible to software and decides how long a measurement can be, so it belongs in the specification.

## ISA3-004 state inventory

| Structure | Class | Reason |
|---|---|---|
| PC | Architectural | Software-visible program position |
| General-purpose registers | Architectural | Named by instructions |
| CSR | Architectural | Defined by the ISA; not in the current profile |
| Pipeline register | Microarchitectural | Exists only because of the implementation |
| Memory request FSM | Interface | Tracks a bus transaction |
| Interrupt pending bit | Not yet defined here | Architectural when a CSR shows it; its source flag may be interface state |
| Decoder combinational output | Not state | Recomputed from the instruction every cycle |

## What the synchronizer simulation cannot prove

It shows the two-edge latency only. It cannot show metastability, MTBF, or the behaviour of real flip-flops near an edge.

## Reflection on the sequencer

A multi-cycle processor uses the same pattern: fetch, decode, execute and write-back replace LOAD and EXECUTE, and each state waits for its own completion signal. A bus controller does the same with request and acknowledge.
