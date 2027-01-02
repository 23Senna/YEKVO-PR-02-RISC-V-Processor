# WBS 4-Day - Day 3 Report

**Whole core & pipeline foundation, Chapters 11-14 (book pages 412-588)**

| Item | Detail |
|---|---|
| Participant | PR-02 Bramantio |
| Work packages | PR-D3.11 to PR-D3.14 (30-day WBS: BRAMANTIO-D03) |
| Date | 1 January 2027 |
| Tools | IIC-OSIC-TOOLS 2026.12: Icarus Verilog 14.0 devel, Verilator 5.054, Yosys 0.71, RISC-V GCC 16.1.0, Python 3.12.3 |
| Chapters in this report | CH11, CH12, CH13, CH14 |

## Status

| WBS | Chapter | Exercises passed | Mini-project | Defects detected and repaired | Confidence check |
|---|---|---|---|---|---|
| PR-D3.11 | 11. Complete Single-Cycle EduRV-32 | 14 of 14 | PASS | 34 of 34 | OPEN, 8 of 14 Yes |
| PR-D3.12 | 12. Understanding BIBC for Microprocessor Design | 14 of 14 | PASS | 30 of 30 | OPEN, 5 of 10 Yes |
| PR-D3.13 | 13. Multi-Cycle Processor | 14 of 14 | - | 50 of 50 | OPEN, 6 of 14 Yes |
| PR-D3.14 | 14. Five-Stage Pipeline | 15 of 15 | - | 47 of 47 | OPEN, 7 of 17 Yes |

**Day 3 gate: TESTS PASS, PARTICIPANT CHECK OPEN.** Contracts, predictions, models and RTL were committed before the first run of each chapter. The single-cycle core, the multi-cycle core and the pipeline give the same architectural results for the programs that each of them supports. The pipeline of Chapter 14 does not handle hazards; that is Chapter 15 and 16.
