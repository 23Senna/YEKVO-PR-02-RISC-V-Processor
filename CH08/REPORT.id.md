# Chapter 8: Single-Cycle Datapath (PR-D2.08)

## 8.1 The Components Exist, but the Processor Still Has No Road Network

### 8.1.2 Notice and Predict: One ALU, Several Possible Sources

Diprediksi dan di-commit sebelum pengujian. Setiap baris teramati sesuai prediksi.

| Instruksi | Input A ALU | Input B ALU | Nilai untuk rd | Tulis rd |
|---|---|---|---|---|
| ADD | rs1 | rs2 | Hasil ALU | Ya |
| ADDI | rs1 | Immediate | Hasil ALU | Ya |
| LUI | Tidak dipakai | Tidak dipakai | Immediate | Ya |
| AUIPC | PC | Immediate | Hasil ALU | Ya |
| JAL, JALR | Tidak dipakai | Tidak dipakai | PC + 4 | Ya |
| BEQ | Tidak dipakai | Tidak dipakai | Tidak ada | Tidak |

## 8.2 Current Component Architecture

![Diagram datapath: tiga selektor menghubungkan blok Bab 4 sampai 7](evidence/CH08/captures/logic_diagram.png)

Kepemilikan sinyal: setiap sinyal memiliki satu penggerak.

| Sinyal | Digerakkan oleh | Dipakai oleh |
|---|---|---|
| rs1, rs2, rd | Pengambil field (Bab 6) | Register file |
| Immediate | Pembentuk immediate (Bab 6) | Selektor ALU-B, selektor write-back, control flow |
| Data rs1 dan rs2 | Register file (Bab 5) | Selektor ALU, pembanding branch |
| PC, next PC | Control flow (Bab 7) | Selektor ALU-A, link |
| Hasil ALU | ALU (Bab 4) | Selektor write-back |
| Nilai untuk rd | Selektor write-back (Bab 8) | Register file |
| Kode selektor, kode ALU, write enable | Testbench saat ini, unit kontrol di Bab 9 | Selektor, ALU, register file |

### 8.2.2 The Datapath Route Table Comes Before the Control Unit

| Selektor | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| ALU-A (2 bit) | rs1 | PC | Ilegal | Ilegal |
| ALU-B (1 bit) | rs2 | Immediate | - | - |
| Write-back (2 bit) | Hasil ALU | PC + 4 | Immediate | Ilegal |

## 8.3 The Same-Cycle rd=rs1 Case Reveals Why Chapter 5 Was Specified Carefully

### 8.3.1 A Compact Hardware Design Specification for the Datapath

| Aturan | Arti |
|---|---|
| Rute | Setiap kode selektor menghubungkan tepat satu sumber |
| Kode ilegal | Output bernilai 0, illegal = 1, dan tidak ada yang ditulis |
| Waktu | Sumber dibaca sebelum tepi clock, rd berubah setelahnya |
| x0 | Selalu 0 |

Semua kebutuhan beserta pengujian dan assertion: requirements/hds/HDS-CH08.md.

### 8.3.3 Independent Executable Datapath Oracle

CH08/model/datapath_oracle.py mencari setiap rute di sebuah tabel. Semua 11 unit test lulus. Program acak berisi 1.645 instruksi memberikan register dan alamat yang sama dengan Spike.

## 8.4 Datapath Selector RTL

### 8.4.2 Engineering Decision: Should Illegal Datapath Control Be Allowed to Write?

Tidak. Kode selektor yang salah tidak boleh mengubah register. Nilai 0 tetap terlihat untuk debugging (ADR-CH08-001).

### 8.4.3 Directed Route Experiments

{{csv evidence/CH08/route_trace.csv|route,alu_a,alu_b,alu_result,write_back,illegal,rd,rd_after_edge}}

## 8.5 Alias Experiments: rd Equals a Source

add x5, x5, x6 dengan 7 dan 3 membaca nilai lama 7 dan menulis 10 setelah tepi clock. Hasilnya sama saat rd = rs2. Untuk rd = x0, ALU menghasilkan nilai, tetapi x0 tetap 0.

### 8.5.2 Assertions: Make the Routes Executable

| Aturan yang diperiksa di setiap pengujian | File |
|---|---|
| Setiap selektor memberikan sumber yang dipilih, dan 0 untuk kode ilegal | CH08/sva/select_sva.sv |
| Kontrol ilegal tidak pernah menulis register | CH08/sva/datapath_sva.sv |
| Instruksi yang tidak diterima mempertahankan PC dan register | CH08/sva/slice_sva.sv |

### 8.5.3 Functional Coverage: Did We Visit the Routes?

{{csv evidence/CH08/route_coverage.csv}}

## 8.6 Mandatory Defect Injection: Prove the Datapath Can Fail

Kesepuluh cacat yang diminta buku disuntikkan dan ditemukan.

| Cacat yang diminta | Ditemukan di |
|---|---|
| rs1 dan PC tertukar | RTL8-001, RTL8-005 |
| ALU-B selalu rs2; ALU-B selalu immediate | RTL8-002, RTL8-005 |
| Write-back selalu ALU; link adalah PC; write-back immediate memakai rs2 | RTL8-005 |
| Kode write-back 3 diterima | RTL8-003, RTL8-005 |
| Kontrol ilegal menulis rd; nilai baru mencapai rs1 terlalu awal; hasil x0 dilewatkan | RTL8-004, RTL8-005 |

Pada pengujian pertama, cacat penulisan ilegal tidak terlihat di RTL8-005, karena slice memblokir penulisan untuk kedua kalinya. Cacat kini ditempatkan di pengaman slice, dan ditemukan.

### 8.6.1 Root Cause Should Name the Broken Route

| Hal | Nilai yang salah dari LUI |
|---|---|
| Teramati | x10 mendapat data rs2 |
| Seharusnya | 0x12345000 |
| Pemicu | lui x10, 0x12345 |
| Akar masalah | Kode write-back 2 terhubung ke data rs2 |
| Perbaikan | Menghubungkan kode 2 ke immediate |
| Regresi | PASS |

### 8.6.2 Integrated Mini Project: Controlled One-Cycle Execution Slice

**Result: PASS.** Jejak siklus: evidence/CH08/controlled_slice_trace.csv. Satu baris adalah satu siklus clock.

| Langkah | PC | Input ALU | Nilai untuk rd | Setelah tepi clock |
|---|---|---|---|---|
| 1. add x7, x5, x12 | 0C | 7, B | 12 | x7 = 12, PC = 10 |
| 2. addi x8, x7, 4 | 10 | 12, 4 | 16 | x8 = 16, PC = 14 |
| 3. auipc x9, 0x12 | 14 | 14, 12000 | 12014 | x9 = 12014, PC = 18 |
| 4. lui x10, 0x12345 | 18 | - | 12345000 | x10 = 12345000, PC = 1C |
| 5. jal x1, +8 | 1C | - | 20 | x1 = 20, PC = 24 |
| 6. add x5, x5, x6 | 24 | 7, 3 | A | x5 = A, PC = 28 |
| 7. add x0, x5, x6 | 28 | A, 3 | D | x0 = 0, PC = 2C |
| 8. kode write-back 3 | 2C | A, 3 | 0 | x7 = 12 dan PC = 2C, tidak ada yang berubah |

Nilai dalam heksadesimal.

![GTKWave: langkah 1 sampai 8 dari slice terkontrol](evidence/CH08/captures/gtkwave_slice.png)

## 8.8 Tools and Learning Links

### 8.8.1 Notebook Exercise Track

#### NB8-001: Route Table Explorer

**Result: PASS.** 32 kombinasi selektor, 12 sah dan 20 ilegal (evidence/CH08/nb8_001_route_table.csv). ALU-B hanya memiliki satu bit selektor, sehingga tidak ada kode ilegal.

#### NB8-002: Independent Datapath Oracle

**Result: PASS.** 10.000 transaksi acak, 0 perbedaan. Harapan yang salah (link = PC) menghasilkan FAIL, dan yang diperbaiki (PC + 4) menghasilkan PASS.

#### NB8-003: Alias-State Experiment

**Result: PASS.**

{{csv evidence/CH08/nb8_003_alias.csv}}

#### NB8-004: Single-Cycle Delay Budget

**Result: PASS.** Semua delay adalah angka hipotetis untuk belajar dalam ns, bukan timing hasil ukur.

| Rute | Delay | Total |
|---|---|---|
| OP, OP-IMM | RF 0.8 + MUX 0.2 + ALU 1.5 + WB 0.2 + setup 0.3 | 3.0 |
| AUIPC | MUX 0.2 + ALU 1.5 + WB 0.2 + setup 0.3 | 2.2 |
| Link | PC + 4 0.5 + WB 0.2 + setup 0.3 | 1.0 |
| LUI | WB 0.2 + setup 0.3 | 0.5 |

Rute paling lambat menentukan periode clock: 3.0. Mengubah setiap bagian sebesar 25 persen:

{{csv evidence/CH08/nb8_004_delay_budget.csv}}

ALU paling banyak mengubah periode. PC + 4 tidak mengubahnya, karena tidak berada di rute paling lambat.

### 8.8.2 RTL Exercise Track

Perintah: `python3 common/scripts/run.py CH08`. Seed: 20261231.

![Regresi Bab 8](evidence/CH08/captures/regression.png)

#### RTL8-001: ALU-A Selector

**Result: PASS.** 1.204 pemilihan, keempat kode.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH08/defects.csv|defect,before,with_defect,repaired|exercise=RTL8-001}}

![rs1 dan PC tertukar](evidence/CH08/waves/RTL8-001_defect1.png)

#### RTL8-002: ALU-B Selector

**Result: PASS.** 2.002 pemilihan.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH08/defects.csv|defect,before,with_defect,repaired|exercise=RTL8-002}}

![ALU-B selalu memakai rs2](evidence/CH08/waves/RTL8-002_defect1.png)

#### RTL8-003: Writeback Selector

**Result: PASS.** 1.204 pemilihan, keempat kode.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH08/defects.csv|defect,before,with_defect,repaired|exercise=RTL8-003}}

![Rute link mengembalikan hasil ALU](evidence/CH08/waves/RTL8-003_defect1.png)

#### RTL8-004: RF/ALU Datapath Integration

**Result: PASS.** 10.055 transaksi, 10.000 di antaranya acak, 90.527 pemeriksaan.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH08/defects.csv|defect,before,with_defect,repaired|exercise=RTL8-004}}

![ALU-B mendapat rs2 saat immediate dipilih](evidence/CH08/waves/RTL8-004_defect1.png)

#### RTL8-005: Controlled One-Cycle Slice

**Result: PASS.** 4.076 instruksi, 4.000 di antaranya acak, 56.843 pemeriksaan.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH08/defects.csv|defect,before,with_defect,repaired|exercise=RTL8-005}}

![rs1 dan PC tertukar pada slice](evidence/CH08/waves/RTL8-005_defect1.png)

### 8.8.3 ISA Exercise Track: Translate Meaning into Routes

![Pemeriksaan silang dengan assembler dan Spike](evidence/CH08/captures/assembler_spike.png)

#### ISA8-001: ADD vs ADDI

**Result: PASS.** x5 = 7, x12 = 11. Hanya sumber ALU-B yang berbeda.

| Instruksi | Word | Input B ALU | x7 |
|---|---|---|---|
| add x7, x5, x12 | 00C283B3 | Data rs2, 11 | 18 |
| addi x7, x5, 12 | 00C28393 | Immediate, 12 | 19 |

#### ISA8-002: LUI vs AUIPC

**Result: PASS.** PC = 0x100. Keduanya memakai immediate U 0x12345000.

| Instruksi | Word | Rute | x10 |
|---|---|---|---|
| lui x10, 0x12345 | 12345537 | Immediate langsung ke rd | 12345000 |
| auipc x10, 0x12345 | 12345517 | PC + immediate melalui ALU | 12345100 |

#### ISA8-003: JAL Link vs Target

**Result: PASS.** jal x1, +32 di PC 0x200: x1 = 0x204 dan next PC = 0x220. Dua nilai berbeda dalam satu siklus, sehingga perlu dua jalur.

#### ISA8-004: Branch Has No rd Writeback

**Result: PASS.** beq x5, x12, +16, word 00C28863. Bit [11:7] berisi 16, tetapi merupakan bagian dari immediate. Tidak ada register yang berubah, taken maupun tidak.

#### ISA8-005: Load/Store Boundary

**Result: PASS.** lw x10, 12(x5) dan sw x12, 16(x5) memerlukan alamat x5 + immediate, yang dapat dihitung oleh ALU ini. Bab 8 belum dapat menyelesaikannya. Yang belum ada: permintaan memori, ukuran akses, byte enable, perluasan, aturan alignment, dan sumber write-back untuk data memori.

## 8.9 AI Companion: Ask for Routes, Not a Surprise Processor

### 8.9.1 Engineering Decisions for the Chapter 8 Baseline

| Catatan | Keputusan | Status |
|---|---|---|
| ADR-CH08-001 | Kontrol ilegal tidak pernah menulis register | Accepted |
| ADR-CH08-002 | Satu instruksi mengubah PC dan rd bersama, atau tidak mengubah apa pun | Accepted |

## 8.10 Functional Evidence Package

### 8.10.1 EduRV-32 Processor Progress

| Dari bab sebelumnya | Baru | Belum ada |
|---|---|---|
| ALU, register file, decoder, dan PC, tidak berubah | Tiga selektor dan rute satu siklus yang lengkap | Unit kontrol, memori |

### 8.10.2 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 9 of 22 Yes, 13 Not yet (CH08/confidence_check.md).
