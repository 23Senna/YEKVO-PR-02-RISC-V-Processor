# Chapter 5: Register File: Giving the Processor Named Places to Remember (PR-D1.05)

## 5.1 When Computation Needs Architectural State

### 5.1.2 Notice and Predict: Two Operands Need Two Read Paths

**Jawaban.**

| Pengamatan | Yang diperlukan |
|---|---|
| Satu operasi ALU memiliki dua operand sumber | 2 port baca |
| Satu instruksi menghasilkan paling banyak satu hasil | 1 port tulis |
| Ada 32 register | 5 bit alamat |
| x0 selalu nol | Pembacaan menghasilkan 0 dan penulisan diabaikan |

## 5.2 The RV32I Architectural Register Contract

### 5.2.1 Detailed Architecture of the EduRV-32 Register File

![Diagram logika: register file terhubung ke ALU](evidence/CH05/captures/logic_diagram.png)

## 5.4 Same-Address Read/Write Behavior Must Be Explicit

### 5.4.1 Compact Hardware Design Specification for the Register File

| Aturan | Nilai |
|---|---|
| Register | 32 register berukuran 32 bit, dua port baca, satu port tulis |
| x0 | Selalu terbaca 0; penulisan diabaikan |
| Tulis | Tepi naik clock, hanya saat we = 1 |
| Baca | Kombinasional |
| Baca dan tulis pada alamat sama | Nilai lama sebelum tepi clock, nilai baru sesudahnya |
| Reset | Tidak ada; x1 sampai x31 tidak diketahui sampai ditulis |

Semua 12 kebutuhan beserta pengujian dan assertion: requirements/hds/HDS-CH05.md.

## 5.6 A Self-Checking Register-File Testbench

### 5.6.1 Assertions and Invariants

| Assertion | Aturan |
|---|---|
| a_x0_port1, a_x0_port2 | x0 terbaca 0 di kedua port |
| a_same | Alamat yang sama menghasilkan data yang sama |
| a_write | Nilai yang ditulis terlihat setelah tepi clock |
| a_hold | Tanpa penulisan, tidak ada perubahan |
| a_known | Kontrol dan alamat bernilai jelas |

### 5.6.2 Functional Coverage Describes Verification-Space Visitation

{{csv evidence/CH05/regfile_coverage.csv}}

## 5.7 Defect Injection: Prove the Verification Can Fail

Keenam cacat yang diminta buku disuntikkan ke register file lengkap.

{{csv evidence/CH05/defects.csv|defect,before,with_defect,repaired|exercise=RTL5-004}}

| Catatan akar masalah | x0 sebagai penyimpanan biasa |
|---|---|
| Teramati | x0 menghasilkan DEADBEEF |
| Seharusnya | x0 menghasilkan 0 |
| Pemicu | Penulisan ke alamat 0 |
| Kebutuhan yang dilanggar | HDS-RF-003, HDS-RF-004 |
| Perbaikan | Tahan penulisan ke alamat 0 dan paksa nol saat dibaca |
| Regresi | Pengujian terarah, acak, assertion, cacat, dan ALU: PASS |

### 5.7.1 The Register File as an Evidence-Backed IP Release Object

CH05/ip_manifest.md mencantumkan kebutuhan, HDS, keputusan, RTL, pengujian, assertion, model, hash, cacat, status sintesis, dan batasan.

### 5.7.2 Integration with the Frozen Chapter 4 ALU

Dengan x5 = 7 dan x12 = 11, ADD menghasilkan rs1 = 7, rs2 = 11, dan hasil 18. File ALU CH04/rtl/edurv32_alu.sv tidak diubah.

## 5.8 A New Combinational Path Appears

Alamat baca, pemilihan register, dan ALU sekarang membentuk satu jalur kombinasional, sehingga delay-nya bertambah. Tidak ada tool timing yang dijalankan.

### 5.8.1 Notebook Exercise Track

#### NB5-001: Architectural Register-State Model

**Result: PASS.** Semua 32 indeks diperiksa dan 35 unit test lulus. x0 selalu terbaca 0 dan tidak pernah disimpan. Membaca x5 di kedua port menghasilkan nilai yang sama.

#### NB5-002: Collision Timeline

**Result: PASS.**

| Siklus | Alamat | we | Lama | Data tulis | Baca sebelum tepi | Baca setelah tepi |
|---|---|---|---|---|---|---|
| 0 | x5 | 1 | 7 | 9 | 7 | 9 |
| 1 | x5 | 0 | 9 | 33 | 9 | 9 |
| 2 | x5 | 1 | 9 | 12 | 9 | 12 |

#### NB5-003: Random State Scoreboard

**Result: PASS.** Seed 20261229.

| Desain | Hasil |
|---|---|
| Benar | Tidak ada perbedaan dalam 1.000 siklus |
| Write enable diabaikan | Perbedaan pertama pada siklus 9, alamat x9 dan x24: seharusnya CCA39C3D, hasilnya FAB9EE13 |

#### NB5-004: Mutation Explorer

**Result: PASS.**

| Cacat | Urutan terpendek | Seharusnya | Yang cacat |
|---|---|---|---|
| x0 dapat ditulis | Tulis 1 ke x0, baca x0 dan x0 | 0, 0 | 1, 1 |
| Port 2 memakai alamat port 1 | Tulis 1 ke x1, baca x0 dan x1 | 0, 1 | 0, 0 |

### 5.8.2 RTL Exercise Track

Perintah: `python3 common/scripts/run.py CH05`. Seed: 20261229.

![Regresi Bab 5](evidence/CH05/captures/regression.png)

#### RTL5-001: One-write, one-read state bank

**Result: PASS.** 128 pemeriksaan tepi tulis dan write enable.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH05/defects.csv|defect,before,with_defect,repaired|exercise=RTL5-001}}

![Write enable diabaikan: penulisan yang dinonaktifkan mengubah register](evidence/CH05/waves/RTL5-001_defect1.png)

#### RTL5-002: Two-read-port register file

**Result: PASS.** Semua 1.024 pasangan alamat, termasuk alamat yang sama.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH05/defects.csv|defect,before,with_defect,repaired|exercise=RTL5-002}}

![Port 2 memakai alamat port 1](evidence/CH05/waves/RTL5-002_defect1.png)

#### RTL5-003: Architectural x0 protection

**Result: PASS.** 82 pemeriksaan.

| Pengujian | Prediksi | Pengamatan |
|---|---|---|
| Tulis DEADBEEF ke x0, baca kedua port | 0 dan 0 | 0 dan 0 |

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH05/defects.csv|defect,before,with_defect,repaired|exercise=RTL5-003}}

![x0 dapat ditulis: x0 tidak nol](evidence/CH05/waves/RTL5-003_defect1.png)

#### RTL5-004: Complete Chapter 5 register file

**Result: PASS.** 43 siklus terarah dan 1.000 siklus acak dibandingkan dengan model. Keenam cacat tercantum di 5.7. Sebanyak 60 siklus pertama ada di evidence/CH05/regfile_trace.csv.

| Pengujian | Prediksi | Pengamatan |
|---|---|---|
| x5 = 7, tulis 9 sambil membaca x5 | 7 sebelum, 9 sesudah | Sama |
| Penulisan dinonaktifkan | Nilai tetap | Sama |
| Alamat baca tidak diketahui | Data tidak diketahui, bukan nol | Sama (hanya Icarus, four-state) |

![Screenshot GTKWave, jejak baca dan tulis: tulis, tulis dinonaktifkan, tulis ke x0, dan tabrakan alamat sama](evidence/CH05/captures/gtkwave_regfile.png)

![Perilaku tabrakan yang salah: nilai baru muncul sebelum tepi clock](evidence/CH05/waves/RTL5-004_defect1.png)

#### RTL5-005: Register-file/ALU integration slice

**Result: PASS.** 661 siklus dengan ADD, SUB, logika, geser, perbandingan, x0, dan kode ilegal.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH05/defects.csv|defect,before,with_defect,repaired|exercise=RTL5-005 Slice}}

![Port 2 memakai alamat port 1 pada slice](evidence/CH05/waves/RTL5-005 Slice_defect1.png)

## 5.9 ISA Exercise Track: From Register Names to Instruction Fields

#### ISA5-001: Source-Register Selection

**Result: PASS.**

| rs1 | rs2 | Kode rs1 | Kode rs2 |
|---|---|---|---|
| x1 | x2 | 00001 | 00010 |
| x5 | x12 | 00101 | 01100 |
| x0 | x31 | 00000 | 11111 |
| x10 | x10 | 01010 | 01010 |

#### ISA5-002: x0 as Source and Destination

**Result: PASS.** Sebagai sumber, register file sudah menghasilkan 0, sehingga ALU menerima operand biasa dan tidak memerlukan kasus khusus. Sebagai tujuan, x0 ditetapkan selalu nol: register file mengabaikan penulisan, sehingga write-back ke rd = x0 nanti tidak mengubah apa pun yang terlihat.

#### ISA5-003: Manual Pre-Decode Trace

**Result: PASS.**

| Operasi | rs1 | rs2 | rd | Kode ALU | Hasil |
|---|---|---|---|---|---|
| ADD | x5 (7) | x12 (11) | x7 | 0 | 18 |
| SUB | x7 (18) | x5 (7) | x8 | 1 | 11 |
| XOR | x8 (11) | x8 (11) | x9 | 4 | 0 |
| ADD | x5 (7) | x12 (11) | x0 | 0 | 18, x0 tetap 0 |
| ADD | x0 (0) | x7 (18) | x6 | 0 | 18 |

#### ISA5-004: Bridge Observation

**Result: PASS.**

| Diperlukan dari word instruksi | Dipakai untuk |
|---|---|
| rs1, 5 bit | Alamat baca 1 |
| rs2, 5 bit | Alamat baca 2 |
| rd, 5 bit | Alamat tulis nanti |
| Maksud operasi | Kode ALU 4-bit |

### 5.9.1 Integrated Mini Project: Verified Register-ALU Slice

**Result: PASS.** Nilai awal: x1 = 5, x2 = 3, x3 = FFFFFFFF, x4 = 80000000, x10 = 20 (heksadesimal), x11 = 4. Jejak lengkap ada di evidence/CH05/slice_trace.csv.

| Operasi | rs1 | rs2 | Hasil |
|---|---|---|---|
| ADD x5, x12 | 7 | 11 | 00000012 (18) |
| SUB x1, x2 | 5 | 3 | 00000002 |
| SUB x2, x1 | 3 | 5 | FFFFFFFE |
| AND, OR, XOR x1, x2 | 5 | 3 | 1, 7, 6 |
| SLL x1, x11 | 5 | 4 | 00000050 |
| SRL x4, x11 | 80000000 | 4 | 08000000 |
| SRA x4, x11 | 80000000 | 4 | F8000000 |
| SLT x3, x1 | FFFFFFFF | 5 | 1 |
| SLTU x3, x1 | FFFFFFFF | 5 | 0 |
| ADD x0, x1 | 0 | 5 | 5 |
| Kode ilegal A | 5 | 3 | 0, illegal = 1 |

Geser sebanyak x10 (32) berarti geser 0, karena hanya lima bit yang dipakai. Cacat register file juga gagal pada slice, dan salinan bersih menghasilkan PASS akhir yang sama.

## 5.10 Engineering Decisions for the Register-File Baseline

- ADR-CH05-001: tidak ada reset untuk x1 sampai x31. Status: proposed.
- ADR-CH05-002: tidak ada bypass di dalam register file; pipeline nanti harus menangani kasus ini. Status: proposed.

### 5.10.2 EduRV-32 Processor Progress

| Dari bab sebelumnya | Baru | Belum ada |
|---|---|---|
| ALU, tidak berubah | 32 register dengan dua port baca, terhubung ke ALU | Decode instruksi, write-back |

## 5.11 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 4 of 22 Yes, 18 Not yet (CH05/confidence_check.md). Tidak ada hasil timing, FPGA, atau memory macro yang diklaim.
