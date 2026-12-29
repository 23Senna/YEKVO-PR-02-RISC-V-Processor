# CH02 predictions (written and committed before any CH02 run)

| Question | Prediction |
|---|---|
| Mux: register 0, immediate 1, selection 0 | 0 |
| Mux: register 0, immediate 1, selection 1 | 1 |
| Mux: both values equal | That value, whatever the selection is |
| Mux: selection changes while the values differ | Output moves to the other value after the propagation delay; real hardware may glitch before it settles |
| Off-by-one decoder shift | Fails first at index 0 and at every index |
| Reversed priority | First failing pattern is 00000011 (expected 1, wrong design gives 0) |
| Missing signed interpretation | First fails at a = 0, b = 80000000 |
| Decoder alias 31 to 30 | Fails only at index 31 |
| Serial against balanced four-input AND | 3 against 2 gate delays |
