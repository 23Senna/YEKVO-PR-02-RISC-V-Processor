# WBS 4-Day - Day 3 Report

**Whole core & pipeline foundation, Chapters 11-14 (book pages 412-588)**

| Hal | Rincian |
|---|---|
| Peserta | PR-02 Bramantio |
| Paket kerja | PR-D3.11 sampai PR-D3.14 (WBS 30 hari: BRAMANTIO-D03) |
| Tanggal | 1 Januari 2027 |
| Tool | IIC-OSIC-TOOLS 2026.12: Icarus Verilog 14.0 devel, Verilator 5.054, Yosys 0.71, RISC-V GCC 16.1.0, Python 3.12.3 |
| Bab dalam laporan ini | CH11, CH12, CH13, CH14 |

## Status

| WBS | Bab | Latihan lulus | Mini-project | Cacat ditemukan dan diperbaiki | Confidence check |
|---|---|---|---|---|---|
| PR-D3.11 | 11. Complete Single-Cycle EduRV-32 | 14 of 14 | PASS | 34 of 34 | OPEN, 8 of 14 Yes |
| PR-D3.12 | 12. Understanding BIBC for Microprocessor Design | 14 of 14 | PASS | 30 of 30 | OPEN, 5 of 10 Yes |
| PR-D3.13 | 13. Multi-Cycle Processor | 14 of 14 | - | 50 of 50 | OPEN, 6 of 14 Yes |
| PR-D3.14 | 14. Five-Stage Pipeline | 15 of 15 | - | 47 of 47 | OPEN, 7 of 17 Yes |

**Day 3 gate: TESTS PASS, PARTICIPANT CHECK OPEN.** Kontrak, prediksi, model, dan RTL di-commit sebelum pengujian pertama setiap bab. Core single-cycle, core multi-cycle, dan pipeline memberikan hasil arsitektural yang sama untuk program yang didukung masing-masing. Pipeline Bab 14 tidak menangani hazard; itu adalah Bab 15 dan 16.
