# Chapter 10: Loads, Stores, and Memory Interface (PR-D2.10)

## 10.2 Architecture Inherited from Chapters 1-9

### 10.2.2 Architecture View: Discover the Components Before Coding

![Diagram logika: alamat, permintaan, jalur store, memori, nilai load, dan selektor write-back kedua](evidence/CH10/captures/logic_diagram.png)

### 10.2.4 Project Memory-Port Decision: Simple Enough to Learn, Precise Enough to Test

| Aturan | Nilai |
|---|---|
| Alamat | Alamat efektif dengan bit [1:0] = 0 |
| Baca | Word 32 bit, siklus yang sama |
| Tulis | Pada tepi naik clock, satu bit enable (strobe) per byte |

## 10.3 Little-Endian Is a Controlled EduRV-32 Baseline

Alamat terendah menyimpan byte terendah. Word 11223344 disimpan sebagai 44, 33, 22, 11.

### 10.3.1 Alignment Policy: Separate ISA Freedom from Project Choice

| Akses | Bit alamat [1:0] yang diterima |
|---|---|
| Byte | 00, 01, 10, 11 |
| Halfword | 00, 10 |
| Word | 00 |

Alamat lain dilaporkan sebagai misaligned. Tidak ada permintaan, tidak ada penulisan, dan PC tetap. RISC-V mengizinkan pilihan lain; ini adalah pilihan proyek ini.

## 10.4 Store Alignment and Byte Enables

### 10.4.4 Compact Hardware Design Specification

| Blok | Aturan | HDS-MEM |
|---|---|---|
| Decoder memori | Menerima LB, LH, LW, LBU, LHU, SB, SH, dan SW; nilai funct3 lain ilegal | 004 sampai 006 |
| Load unit | Memilih byte atau halfword; LB dan LH memperluas tanda, LBU dan LHU menambahkan nol | 008 sampai 013 |
| Store unit | Memindahkan data ke jalurnya; 1, 2, atau 4 strobe | 014 sampai 016 |
| Memory path | Alamat port yang selaras; akses misaligned tidak membuat permintaan | 007, 017 sampai 021 |
| Core | Load ke x0 tetap membaca; store tidak pernah menulis rd; Bab 8 dan 9 tidak berubah | 022 sampai 027 |

Semua 30 kebutuhan beserta pengujian dan assertion: requirements/hds/HDS-CH10.md.

## 10.5 Architecture-to-HDS Traceability

### 10.5.1 Independent Executable Memory Oracle

CH10/model/memory_model.py menyimpan byte satu per satu, sehingga byte yang diharapkan tidak bergantung pada logika jalur di RTL. Semua 18 unit test lulus. Program acak dengan 1.050 load dan 1.205 store memberikan register, alamat, dan data store yang sama dengan Spike.

## 10.6 Alignment and Memory-Port Composer RTL

### 10.6.3 Directed Load Tests

Diprediksi dan di-commit sebelum pengujian. 

| Kasus | Prediksi | Pengamatan |
|---|---|---|
| Byte 80, LB dan LBU | FFFFFF80 dan 00000080 | Sama |
| Halfword 8000, LH dan LHU | FFFF8000 dan 00008000 | Sama |
| LW pada offset 1, 2, atau 3 | Misaligned, tanpa permintaan | Sama |
| LW ke x0 | Memori dibaca, x0 tetap 0 | Sama |

### 10.6.4 Directed Store Tests

rs2 = A1B2C3D4. Setiap baris diprediksi dan teramati.

| Instruksi | Offset | Data tulis | Strobe |
|---|---|---|---|
| SB | 0 | 000000D4 | 0001 |
| SB | 1 | 0000D400 | 0010 |
| SB | 2 | 00D40000 | 0100 |
| SB | 3 | D4000000 | 1000 |
| SH | 0 | 0000C3D4 | 0011 |
| SH | 2 | C3D40000 | 1100 |
| SW | 0 | A1B2C3D4 | 1111 |

## 10.7 Boundary and Random Tests

### 10.7.1 Assertions: Make Memory Safety Executable

| Assertion | Aturan |
|---|---|
| a_port_aligned | Alamat port berakhir dengan 00 |
| a_half_aligned, a_word_aligned | Permintaan hanya ada untuk akses yang selaras |
| a_blocked | Akses misaligned tidak memiliki baca, tulis, atau commit register |
| a_signed, a_unsigned | Bit atas adalah tanda atau nol |
| a_byte, a_half, a_word | Tepat strobe yang benar |
| a_x0_read | Load ke x0 tetap membaca |
| a_store_no_rd | Store tidak pernah menulis register |
| a_code3, a_ch9 | Kode 3 Bab 8 tetap dicadangkan dan output Bab 9 tidak berubah |
| a_status | Tepat satu dari supported, deferred, illegal, dan misaligned |

### 10.7.2 Functional Coverage

{{csv evidence/CH10/memory_coverage.csv}}

Juga tercapai: 114 load dan store ilegal, serta 92 instruksi FENCE dan SYSTEM yang deferred.

### 10.7.3 Mandatory Defect Injection

Kesebelas cacat yang diminta buku disuntikkan dan ditemukan.

| Cacat yang diminta | Ditemukan di |
|---|---|
| LB diperluas dengan nol; LBU diperluas dengan tanda; LH memakai bit alamat yang salah | RTL10-002 |
| Strobe SB tidak bergeser; SH hanya jalur bawah; strobe SW 0011 | RTL10-003 |
| LW misaligned tetap membaca | RTL10-004, RTL10-005 |
| Offset diperluas dengan nol; load ke x0 membatalkan baca; memori memakai kode write-back 3; store menulis register | RTL10-005 |

### 10.7.4 Root Cause Must Name the Broken Responsibility

| Hal | LBU memberi nilai negatif |
|---|---|
| Teramati | FFFFFF80 |
| Seharusnya | 00000080 |
| Pemicu | lbu x7, 1(x5), byte 80 |
| Akar masalah | Load unit mengabaikan kontrol unsigned. Alamat, memori, dan pemilihan byte sudah benar. |
| Kebutuhan yang dilanggar | HDS-MEM-010 |
| Perbaikan | Mengisi dengan nol saat load tanpa tanda |
| Regresi | PASS |

## 10.8 Single-Cycle Timing Becomes Much More Difficult

Sebuah load kini melewati register file, ALU, memori, load unit, dan write-back dalam satu siklus. Tidak ada timing yang diukur.

### 10.8.3 Notebook Exercise Track

#### NB10-001: Architecture-to-HDS Matrix

**Result: PASS.** Interface ada di evidence/CH10/nb10_001_architecture_matrix.csv.

{{csv evidence/CH10/nb10_001_architecture_matrix.csv|responsibility,component,hds,test}}

Setiap file RTL memiliki tanggung jawab. Kebutuhan 028 berlaku untuk setiap blok dan 030 adalah ruang lingkup. Awalnya status akhir tidak memiliki pemilik: Bab 9 menyebut load sebagai deferred, dan Bab 9 tidak boleh berubah. Blok baru edurv32_mem_compose kini memilikinya.

#### NB10-002: Load/Store Oracle

**Result: PASS.** Kedelapan instruksi pada keempat offset: 20 diterima, 12 misaligned (evidence/CH10/nb10_002_access_matrix.csv). Pemetaan big-endian memberikan 11, 22, 33, 44 dan FAIL. Pemetaan yang diperbaiki memberikan 44, 33, 22, 11 dan PASS.

#### NB10-003: Byte-Lane Explorer

**Result: PASS.** Load dari word A1B2C3D4. Offset 0 adalah byte terendah.

| Offset | Byte | LB | LBU | LH | LHU |
|---|---|---|---|---|---|
| 0 | D4 | FFFFFFD4 | 000000D4 | FFFFC3D4 | 0000C3D4 |
| 1 | C3 | FFFFFFC3 | 000000C3 | Ditolak | Ditolak |
| 2 | B2 | FFFFFFB2 | 000000B2 | FFFFA1B2 | 0000A1B2 |
| 3 | A1 | FFFFFFA1 | 000000A1 | Ditolak | Ditolak |

Store dari rs2 = 11223344 ke word yang sama:

{{csv evidence/CH10/nb10_003_lanes.csv}}

#### NB10-004: Mutation Signature Search

**Result: PASS.** Kasus terkecil untuk setiap cacat yang diminta:

{{csv evidence/CH10/nb10_004_mutations.csv}}

### 10.8.4 RTL Exercise Track

Perintah: `python3 common/scripts/run.py CH10`. Seed: 20261231.

![Regresi Bab 10](evidence/CH10/captures/regression.png)

#### RTL10-001: Memory Instruction Decoder

**Result: PASS.** Semua 1.024 kombinasi opcode dan funct3.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-001}}

![Store dengan funct3 100 diterima](evidence/CH10/waves/RTL10-001_defect1.png)

#### RTL10-002: Load Extraction and Extension Unit

**Result: PASS.** 5.304 kasus dibandingkan dengan oracle.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-002}}

![LB negatif: y bernilai 000000FF, bukan FFFFFFFF (e)](evidence/CH10/waves/RTL10-002_defect1.png)

#### RTL10-003: Store Alignment and Strobe Unit

**Result: PASS.** 2.821 store ke memori latihan. Data, strobe, dan word memori lengkap dibandingkan, sehingga byte yang tidak disentuh juga diperiksa.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-003}}

![Strobe SB tidak bergeser](evidence/CH10/waves/RTL10-003_defect1.png)

#### RTL10-004: Alignment and Local Memory-Port Composer

**Result: PASS.** 1.224 permintaan, semua ukuran pada keempat nilai alamat bawah.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-004}}

![Load misaligned tetap meminta baca](evidence/CH10/waves/RTL10-004_defect1.png)

#### RTL10-005: Integrated Zero-Wait-State Memory Slice

**Result: PASS.** PC, register, memori, permintaan, strobe, dan status dibandingkan setelah setiap instruksi, dan seluruh memori di akhir.

| Pengujian | Instruksi | Pemeriksaan | Hasil |
|---|---|---|---|
| Load, store, dan instruksi lain secara acak | 5.862 | 82.736 | PASS |
| Setiap load dan store pada setiap offset | 48 | 2.392 | PASS |
| Program acak Bab 9, sekali lagi | 3.062 | 37.245 | PASS |
| Program pada 10.9.1 | 15 | 1.261 | PASS |

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-005}}

Cacat pada tiga pengujian lainnya:

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-005 Matrix}}

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-005 Chapter 9}}

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-005 Program}}

![LBU diperluas dengan tanda pada core](evidence/CH10/waves/RTL10-005 Program_defect1.png)

## 10.9 ISA Exercise Track

![Pemeriksaan silang dengan assembler dan Spike](evidence/CH10/captures/assembler_spike.png)

#### ISA10-001: LB vs LBU

**Result: PASS.** Byte 80 dimuat dari 0(x5).

| Instruksi | Word | funct3 | Hasil | Sebagai angka |
|---|---|---|---|---|
| lb x10, 0(x5) | 00028503 | 000 | FFFFFF80 | -128 |
| lbu x11, 0(x5) | 0002C583 | 100 | 00000080 | 128 |

#### ISA10-002: LH vs LHU

**Result: PASS.** Halfword 8000 dimuat dari 2(x5).

| Instruksi | Word | funct3 | Hasil | Sebagai angka |
|---|---|---|---|---|
| lh x10, 2(x5) | 00229503 | 001 | FFFF8000 | -32.768 |
| lhu x11, 2(x5) | 0022D583 | 101 | 00008000 | 32.768 |

#### ISA10-003: SB Byte-Lane Sweep

**Result: PASS.** sb x6, n(x5) dengan x6 = A1B2C3D4 dan word memori kosong. Hanya D4 yang disimpan.

| n | Strobe | Word memori |
|---|---|---|
| 0 | 0001 | 000000D4 |
| 1 | 0010 | 0000D400 |
| 2 | 0100 | 00D40000 |
| 3 | 1000 | D4000000 |

#### ISA10-004: Alignment Boundary

**Result: PASS.** Semua word adalah instruksi yang sah. Hanya alamat yang menentukan.

| Offset | LH | LW | SW |
|---|---|---|---|
| 0 | Diterima | Diterima | Diterima |
| 1 | Misaligned | Misaligned | Misaligned |
| 2 | Diterima | Misaligned | Misaligned |
| 3 | Misaligned | Misaligned | Misaligned |

#### ISA10-005: Load to x0 Still Reads Memory

**Result: PASS.** lw x0, 0(x5), word 0002A003: permintaan baca bernilai 1 dan memori memberikan A1B2C3D4, tetapi x0 tetap 0. Perangkat nyata dapat bereaksi terhadap pembacaan, sehingga pembacaan tidak boleh hilang.

### 10.9.1 Integrated Mini Project: HDS-Driven Memory Execution

**Result: PASS.** Jejak load dan store. x5 = 100, x6 = FFFFFF80, x9 = 34, x3 = A1B2C3D4. Word memori 100 awalnya 11223344. Setiap nilai diprediksi sebelum pengujian dan cocok.

| PC | Instruksi | Alamat | Alamat port, permintaan | Data tulis, strobe | State akhir | HDS-MEM |
|---|---|---|---|---|---|---|
| 10 | sb x6, 1(x5) | 101 | 100, tulis | 00008000, 0010 | word 100 = 11228044 | 001, 007, 014 |
| 14 | lbu x7, 1(x5) | 101 | 100, baca | - | x7 = 00000080 | 008, 010, 024 |
| 18 | lb x8, 1(x5) | 101 | 100, baca | - | x8 = FFFFFF80 | 008, 009, 024 |
| 20 | sh x9, 2(x5) | 102 | 100, tulis | 00340000, 1100 | word 100 = 00348044 | 015, 018, 023 |
| 24 | lhu x10, 2(x5) | 102 | 100, baca | - | x10 = 00000034 | 012, 018 |
| 28 | sw x3, 4(x5) | 104 | 104, tulis | A1B2C3D4, 1111 | word 104 = A1B2C3D4 | 016, 019 |
| 2C | lw x11, 4(x5) | 104 | 104, baca | - | x11 = A1B2C3D4 | 013, 019 |
| 30 | lh x12, 4(x5) | 104 | 104, baca | - | x12 = FFFFC3D4 | 011, 018 |
| 34 | lw x0, 4(x5) | 104 | 104, baca | - | x0 = 0 | 022 |
| 38 | lw x14, 2(x5) | 102 | Tidak ada, misaligned | - | x14 tidak ditulis, PC tetap 38 | 019, 020, 021 |

funct3, nomor register, immediate, dan data baca untuk setiap langkah: evidence/CH10/memory_program_trace.csv.

![GTKWave: load dan store, serta amis = 1 pada load yang misaligned](evidence/CH10/captures/gtkwave_memory.png)

### 10.9.3 Engineering Decisions for the Chapter 10 Baseline

| Catatan | Keputusan | Status |
|---|---|---|
| ADR-CH10-001 | Selektor kedua membawa nilai load ke rd. Kode write-back 3 tetap dicadangkan, dan file Bab 8 dan 9 tidak berubah. | Accepted |
| ADR-CH10-002 | Akses misaligned tidak membuat permintaan, tidak menulis apa pun, dan mempertahankan PC | Accepted |

## 10.10 Functional Evidence Package

### 10.10.1 EduRV-32 Processor Progress

| Dari bab sebelumnya | Baru | Belum ada |
|---|---|---|
| 29 instruksi Bab 9, diuji lagi | Delapan load dan store, sehingga semua 37 instruksi dalam profil berjalan | Core lengkap dengan memori instruksi (Bab 11), FENCE, trap |

### 10.10.2 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 9 of 19 Yes, 10 Not yet (CH10/confidence_check.md).
