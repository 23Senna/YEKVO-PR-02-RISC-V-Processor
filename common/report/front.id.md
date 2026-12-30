# WBS 4 Hari - Laporan Hari 1

**Dari Logika ke Decode Instruksi, Bab 0-6 (halaman buku 1-222)**

| Hal | Rincian |
|---|---|
| Peserta | PR-02 Bramantio |
| Paket kerja | PR-D1.00 sampai PR-D1.06 (WBS 30 hari: BRAMANTIO-D01) |
| Tanggal | 30 Desember 2026 |
| Tool | IIC-OSIC-TOOLS 2026.12: Icarus Verilog 14.0 devel, Verilator 5.054, Yosys 0.71, RISC-V GCC 16.1.0, Python 3.12.3 |
| Bab dalam laporan ini | CH00, CH01, CH02, CH03, CH04, CH05, CH06 |

## Status

| WBS | Bab | Latihan lulus | Mini-project | Cacat ditemukan dan diperbaiki | Confidence check |
|---|---|---|---|---|---|
| PR-D1.00 | 0. Before We Build a Processor | No numbered exercises | PASS | 2 of 2 | OPEN |
| PR-D1.01 | 1. Bits Become Hardware | 8 of 8 | PASS | 8 of 8 | OPEN |
| PR-D1.02 | 2. Combinational Logic: Building Paths Without Memory | 10 of 10 | PASS | 8 of 8 | OPEN |
| PR-D1.03 | 3. Sequential Logic: Giving Hardware a Memory | 16 of 16 | PASS | 16 of 16 | OPEN |
| PR-D1.04 | 4. Arithmetic Logic Unit: Where Instructions Become Computation | 13 of 13 | PASS | 14 of 14 | OPEN |
| PR-D1.05 | 5. Register File: Giving the Processor Named Places to Remember | 13 of 13 | PASS | 14 of 14 | OPEN |
| PR-D1.06 | 6. Instruction Encoding and Decode | 14 of 14 | PASS | 13 of 13 | OPEN |

**Day 1 gate: TESTS PASS, PARTICIPANT CHECK OPEN.** Menurunkan komponen dari spesifikasinya dan menunjukkan machine word yang mengaktifkan operasi ALU yang benar.

## How to read this report

- Nama bagian dan latihan sama persis dengan buku, dan setiap latihan berada di bawah bagian yang menugaskannya. Bagian yang hanya untuk dibaca tidak dicantumkan.
- PASS berarti pengujian yang ditentukan lulus. PASS tidak berarti bukti timing, FPGA, atau ASIC.
- PASS-FAIL-PASS berarti desain yang benar lulus, cacat yang disengaja membuat pengujian gagal, dan desain yang diperbaiki lulus kembali.
- Confidence check berstatus OPEN karena hanya peserta yang dapat menjawabnya.
- Model acuan dan RTL berasal dari alur kerja yang sama. Buku menganggap kecocokan seperti ini lebih lemah daripada peninjauan oleh orang kedua, sehingga peninjauan independen masih terbuka.
- Tangkapan layar adalah output asli dari tool, sehingga teks di dalam gambar tetap berbahasa Inggris.
