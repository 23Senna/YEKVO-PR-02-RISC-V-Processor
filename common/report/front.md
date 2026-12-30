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
| PR-D1.00 | 0. Before We Build a Processor | No numbered exercises | PASS | 2 of 2 | OPEN |
| PR-D1.01 | 1. Bits Become Hardware | 8 of 8 | PASS | 8 of 8 | OPEN |
| PR-D1.02 | 2. Combinational Logic: Building Paths Without Memory | 10 of 10 | PASS | 8 of 8 | OPEN |
| PR-D1.03 | 3. Sequential Logic: Giving Hardware a Memory | 16 of 16 | PASS | 16 of 16 | OPEN |
| PR-D1.04 | 4. Arithmetic Logic Unit: Where Instructions Become Computation | 13 of 13 | PASS | 14 of 14 | OPEN |
| PR-D1.05 | 5. Register File: Giving the Processor Named Places to Remember | 13 of 13 | PASS | 14 of 14 | OPEN |
| PR-D1.06 | 6. Instruction Encoding and Decode | 14 of 14 | PASS | 13 of 13 | OPEN |

**Day 1 gate: TESTS PASS, PARTICIPANT CHECK OPEN.** Derive the components from their specifications and show a machine word activating the correct ALU operation.

## How to read this report

- Section and exercise names are exactly those of the book, and each exercise is under the section that assigns it. Sections that are only for reading are not listed.
- PASS means the declared tests passed. It does not mean timing, FPGA or ASIC proof.
- PASS-FAIL-PASS means the clean design passed, a deliberate defect made the test fail, and the repaired design passed again.
- Confidence checks are OPEN because only the participant can answer them.
- The reference models and the RTL come from the same workflow. The book treats such agreement as weaker evidence than a review by a second person, so an independent review is still open.
