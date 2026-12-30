# WBS 4-Day - Day 1 Report

**Logic to Instruction Decode, Chapters 0-6 (book pages 1-222)**

| Item | Detail |
|---|---|
| Participant | PR-02 Bramantio |
| Work packages | PR-D1.00 to PR-D1.06 (30-day WBS: BRAMANTIO-D01) |
| Date | 30 December 2026 |
| Tools | IIC-OSIC-TOOLS 2026.12: Icarus Verilog 14.0 devel, Verilator 5.054, Yosys 0.71, RISC-V GCC 16.1.0, Python 3.12.3 |
| Chapters in this report | CH00, CH01, CH02, CH03, CH04, CH05, CH06 |

## Status

| WBS | Chapter | Exercises passed | Mini-project | Defects detected and repaired | Confidence check |
|---|---|---|---|---|---|
| PR-D1.00 | 0. Before We Build a Processor | No numbered exercises | PASS | 2 of 2 | OPEN, 4 of 16 Yes |
| PR-D1.01 | 1. Bits Become Hardware | 8 of 8 | PASS | 8 of 8 | OPEN, 4 of 17 Yes |
| PR-D1.02 | 2. Combinational Logic: Building Paths Without Memory | 10 of 10 | PASS | 8 of 8 | OPEN, 3 of 22 Yes |
| PR-D1.03 | 3. Sequential Logic: Giving Hardware a Memory | 16 of 16 | PASS | 16 of 16 | OPEN, 4 of 24 Yes |
| PR-D1.04 | 4. Arithmetic Logic Unit: Where Instructions Become Computation | 13 of 13 | PASS | 14 of 14 | OPEN, 4 of 23 Yes |
| PR-D1.05 | 5. Register File: Giving the Processor Named Places to Remember | 13 of 13 | PASS | 14 of 14 | OPEN, 4 of 22 Yes |
| PR-D1.06 | 6. Instruction Encoding and Decode | 14 of 14 | PASS | 13 of 13 | OPEN, 4 of 22 Yes |

**Day 1 gate: TESTS PASS, PARTICIPANT CHECK OPEN.** Interfaces and HDS were committed before the first run of Chapters 2 to 6. The machine word 0x00C283B3 selects ADD and gives 18.
