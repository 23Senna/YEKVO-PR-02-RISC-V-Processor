# WBS 4-Day - Day 2 Report

**Instruction execution & memory, Chapters 7-10 (book pages 223-411)**

| Hal | Rincian |
|---|---|
| Peserta | PR-02 Bramantio |
| Paket kerja | PR-D2.07 sampai PR-D2.10 (WBS 30 hari: BRAMANTIO-D02) |
| Tanggal | 31 Desember 2026 |
| Tool | IIC-OSIC-TOOLS 2026.12: Icarus Verilog 14.0 devel, Verilator 5.054, Yosys 0.71, RISC-V GCC 16.1.0, Python 3.12.3 |
| Bab dalam laporan ini | CH07, CH08, CH09, CH10 |

## Status

| WBS | Bab | Latihan lulus | Mini-project | Cacat ditemukan dan diperbaiki | Confidence check |
|---|---|---|---|---|---|
| PR-D2.07 | 7. Program Counter and Control Flow | 14 of 14 | PASS | 24 of 24 | OPEN, 7 of 20 Yes |
| PR-D2.08 | 8. Single-Cycle Datapath | 14 of 14 | PASS | 22 of 22 | OPEN, 9 of 22 Yes |
| PR-D2.09 | 9. Control Unit and RV32I Execution | 14 of 14 | PASS | 30 of 30 | OPEN, 5 of 18 Yes |
| PR-D2.10 | 10. Loads, Stores, and Memory Interface | 14 of 14 | PASS | 31 of 31 | OPEN, 9 of 19 Yes |

**Day 2 gate: TESTS PASS, PARTICIPANT CHECK OPEN.** Kontrak, prediksi, dan RTL di-commit sebelum pengujian pertama setiap bab. Instruksi yang sah menghasilkan register dan memori yang diharapkan, instruksi deferred dan ilegal tidak mengubah apa pun, dan akses byte, halfword, serta word sudah diuji.
