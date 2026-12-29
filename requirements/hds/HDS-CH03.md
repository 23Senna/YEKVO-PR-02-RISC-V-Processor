# HDS CH03 Sequential blocks

| Field | D flip-flop | Register | Up-counter | Up/down counter | Three-state controller | Synchronizer | Control sequencer |
|---|---|---|---|---|---|---|---|
| Purpose | Store one bit | Store a word | Count events | Count both ways | Track one job | Bring a level into this clock domain | Order load, execute, done |
| State | 1 bit | WIDTH bits | WIDTH bits | WIDTH bits | 2 bits | 2 bits | 3 bits |
| Update | Every rising edge | Edge and enable | Edge and enable | Edge and enable | Every edge | Every edge | Every edge |
| Reset | None, unknown until first capture | 0 | 0 | 0 | IDLE | 0 | IDLE |
| Next state | d | d or hold | count + 1 | count + 1 or - 1 | See interface table | shift | See interface table |
| Priority | - | reset, enable | reset, enable | reset, enable, direction | reset, transition | reset, shift | reset, transition |
| Illegal state | None | None | None | None | 3 goes to IDLE on the next edge, outputs 0 | None | 4 to 7 go to IDLE on the next edge, outputs 0 |
| Timing | One-cycle capture | Same | Same | Same | Moore outputs | Two-edge latency | Moore outputs |
| Clock crossing | Same domain | Same | Same | Same | Same | Persistent single-bit level only | Same |
| Verification | Data moves between edges | Widths 1, 8, 32 | Widths 2 to 8 | Five required cases | Every transition, forced illegal state | Latency, asynchronous edges | Ten required sequences |
| Definition of done | Clean PASS, defect FAIL, repaired PASS, assertion, waveform, lint, synthesis | Same | Same | Same | Same | Same | Same plus independent transition table |
