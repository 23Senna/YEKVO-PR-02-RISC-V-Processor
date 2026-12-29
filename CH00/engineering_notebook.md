# CH00 Engineering Notebook Entry

**Question.** Can this environment compile, run, fail when it should, and recover?

**Prediction, written before the run.** With `&` replaced by `|`, the first failing check is a=0, b=1,
because the checks run in the order 00, 01, 10, 11 and OR first differs from AND at 01.

**Observation.** The original passed. The defect failed at a=0, b=1 with y=1, expected 0. The repaired
file was byte-identical to the original and passed. The prediction was correct.

**Conclusion.** The chain source, compile, simulate, self-check, result works, and the test can reject a wrong
gate. A test with only 00 and 11 would have accepted the OR gate.

**Limits.** This shows the behaviour of one gate in simulation. It says nothing about timing, an FPGA, or any processor.
