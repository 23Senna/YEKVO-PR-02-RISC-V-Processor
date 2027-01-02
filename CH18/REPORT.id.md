# Chapter 18: From Processor Core to FPGA-Executable SoC (PR-D4.18)

## 18.1 Opening Engineering Question: When Does a Processor Become a Usable Machine?

Core Bab 17 dapat menjalankan program, tetapi tidak memiliki memori, output, dan sumber clock sendiri. Sendirian, core belum menjadi mesin yang dapat dipakai.

## 18.2 Read the Processor Boundary Before Adding Peripherals

| Batas | Makna yang dipertahankan | Konsekuensi |
|---|---|---|
| Instruksi | Jawaban pada siklus yang sama | Boot ROM dari LUT |
| Data | Alamat, tulis, byte enable, jawaban pada siklus yang sama | Decoder, RAM dari LUT |
| Reset | Aktif rendah, langsung bekerja | Tombol board melalui synchronizer |
| Commit | Urutan efek | Hanya dipakai pengujian dan LED berhenti |
| Wait, interrupt | Tidak ada | Tidak ada blok yang boleh membutuhkannya |

File Bab 17 dipakai tanpa perubahan.

## 18.3 Derive the Smallest Useful SoC

{{csv CH18/docs/responsibility.csv|request,owner,why this block is needed}}

![Arsitektur SoC](evidence/CH18/captures/architecture.png)

## 18.4 Turn Addresses into Ownership

{{csv CH18/config/memory_map.csv}}

File ini adalah satu-satunya sumber. Package RTL, file assembler, dan linker script dibuat dari file ini.

| Catatan | Keputusan | Status |
|---|---|---|
| ADR-CH18-001 | Decode alamat penuh. Permintaan tanpa pemilik tidak berefek, membaca 0, dan menyalakan flag. | Accepted |
| ADR-CH18-002 | Dua top board, 25 MHz, memori dari LUT. | Accepted |

## 18.5 Reset, Boot ROM, and the First Instruction

{{csv evidence/CH18/fpga18_001_boot.csv}}

Program boot: CH18/sw/boot.s. Program menguji RAM dengan word, byte, dan half word, lalu mengirim teks.

## 18.6 Writable State and Byte-Accurate Memory Effects

![GTKWave: setiap store hanya mengubah byte sesuai byte enable (be)](evidence/CH18/captures/gtkwave_ram.png)

## 18.7 MMIO and UART: Turn an Internal Store into an Observable Effect

{{csv evidence/CH18/fail18_001_path.csv}}

![GTKWave: store 55 ke UART, lalu frame pada tx](evidence/CH18/captures/gtkwave_char.png)

115200 baud: 217 siklus clock 25 MHz untuk satu bit, kesalahan 0,006 %.

## 18.8 Clock, Reset, FPGA Top, and Board Constraints

| | Arty A7-100T | ULX3S |
|---|---|---|
| FPGA | XC7A100T | LFE5U-25F |
| Clock | 100 MHz, dibagi 4 | 25 MHz |
| Reset | ck_rst | btn0_n |
| UART | uart_rxd_out | ftdi_rxd |
| Constraint | CH18/fpga/arty_a7_100t.xdc | CH18/fpga/ulx3s.lpf |
| Build | Vivado 2025.2.1 | Yosys dan nextpnr |

Arty A7-100T adalah board di WBS. ULX3S ditambahkan karena alat gratis dapat membuatnya secara lengkap.

## 18.9 From Model to Physical Board: Build an Evidence Ladder

{{csv CH18/docs/maturity.csv}}

## 18.10 Intentional Failure, First Divergence, and Student Exercise Tracks

{{csv evidence/CH18/fail18_001.csv}}

Store benar. Perbedaan pertama ada pada kepemilikan. Jadi decoder yang salah, bukan UART.

### 18.10.1 Exercise Tracks - Predict Before You Run

#### ARCH18-001: Minimum-SoC Responsibility Map

Tabel dan gambar sendiri: 18.3. Setiap permintaan memiliki pemilik, dan setiap blok memiliki alasan.

#### MODEL18-001: Address-Ownership Oracle

Diprediksi dan di-commit sebelum pengujian. 100003FF adalah RAM, 10000400 tanpa pemilik, 2000000F adalah UART, 20000010 tanpa pemilik.

![Screenshot: MODEL18-001](evidence/CH18/captures/model18_001.png)

**Result: PASS.** 4.756 kasus sama. Kasus dan pemilik: evidence/CH18/address_cases.csv.

#### RTL18-001: Byte-Enable Memory Effect

Diprediksi dan di-commit sebelum pengujian. Word RAM 80FF7F01, data 11223344.

{{csv evidence/CH18/rtl18_001_words.csv}}

**Result: PASS.** Semua 16 byte enable dan 3.036 operasi. Program Bab 11 sampai 17 dijalankan lagi pada SoC.

![Cacat: seluruh word ditulis](evidence/CH18/waves/RTL18-001_defect1.png)

Run pertama menemukan pengujian yang lemah: load tanpa pemilik yang mengembalikan word RAM tidak terdeteksi, karena word RAM itu bernilai 0. RAM sekarang dimulai dengan nilai lain di sana, dan cacat itu terdeteksi.

{{csv evidence/CH18/soc_coverage.csv}}

#### FAIL18-001: Wrong UART Decode

Diprediksi dan di-commit sebelum pengujian. Decoder mengirim alamat UART ke RAM. Perbedaan pertama pada siklus 5 di kepemilikan.

![Screenshot: FAIL18-001](evidence/CH18/captures/fail18_001.png)

![Cacat: sram bernilai 1, bukan suart, tx tetap 1](evidence/CH18/waves/FAIL18-001_defect1.png)

Catatan akar masalah: CH18/docs/root_cause.md. Semua cacat:

{{csv evidence/CH18/checker_matrix.csv|no,defect,first_difference,prediction}}

{{csv evidence/CH18/defects.csv|exercise,defect,with_defect,repaired,verdict}}

#### FPGA18-001: Evidence Promotion

{{csv evidence/CH18/fpga/resources.csv}}

ULX3S, nextpnr:

{{csv evidence/CH18/fpga/timing.csv}}

Arty A7-100T, Vivado:

{{csv evidence/CH18/fpga/arty_vivado.csv}}

![Screenshot: FPGA18-001](evidence/CH18/captures/fpga.png)

Laporan dan hash: evidence/CH18/fpga. Dua build ULX3S menghasilkan bitstream yang sama. Netlist Arty setelah routing juga mengirim teks (21 dari 21 pemeriksaan).

Jumlah flip-flop diprediksi terlalu tinggi (1.694 sampai 1.726, ditemukan 453 dan 451). Alat menempatkan register file di memori LUT dan menghapus field pipeline yang hanya dibaca pengujian.

## 18.11 P1 FPGA SoC Integration Gate and Release Package

{{csv CH18/docs/p1_package.csv}}

P1 OPEN, karena tidak ada board yang dipakai. Klaim yang tidak dibuat:

{{csv CH18/docs/open_claims.csv}}

## 18.12 What Is Now Proven - and Why Chapter 19 Is Necessary

Terbukti: SoC menjalankan program boot dalam simulasi, juga sebagai netlist, dan bitstream untuk kedua board dapat dibuat pada 25 MHz. Belum terbukti: apa pun pada board nyata. Berikutnya: peristiwa dari luar program (Bab 19).

Confidence check: OPEN, 4 of 11 Yes, 7 Not yet (CH18/confidence_check.md).
