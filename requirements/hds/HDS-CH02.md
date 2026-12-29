# HDS CH02 Combinational library

| Field | Mux | Decoder | Priority encoder | Comparator | Field router |
|---|---|---|---|---|---|
| Purpose | Select one source | Turn an index into one active line | Pick one of several requests | Relation between two words | Route one register field and decode it |
| Boundary | NUM 2 to 16, WIDTH 1 or more | N = 5, 32 outputs | 8 requests | 32 bits | Three 5-bit fields, 2-bit selector |
| Function | y = source[sel] | bit index = 1 when enabled | Highest active bit wins | eq, unsigned less-than, signed less-than | field = selected input, onehot = 2^field |
| Illegal behaviour | sel >= NUM gives 0 and a flag; bad NUM or WIDTH stops elaboration | None; every index is legal | No request gives valid = 0, index = 0 | None | sel = 11 gives all 0 and a flag |
| Timing | Combinational, no state | Same | Same | Same | Same |
| Safety | Default assigned first, no latch | Same | Same | Direct assignment | Same |
| Verification | All selectors, boundary and random data | All 32 indices, enabled and disabled, one-hot property | All 256 patterns | 5 x 5 boundary pairs and random | All selectors, all 32 indices, 4 sample words |
| Constraints | Synthesizable, no latch | Same | Same | Same | Same |
| Definition of done | Clean PASS, defect FAIL, repaired PASS, lint and synthesis clean | Same | Same | Same | Same plus notebook/RTL cross-check |
