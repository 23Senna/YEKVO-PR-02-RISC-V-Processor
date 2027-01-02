# Chapter 13: Multi-Cycle Processor (PR-D3.13)

## 13.1 Opening Engineering Question: Can Meaning Survive More Than One Clock?

### 13.1.2 BIBC Steps 2-3: Stimulus and Observation - Watch One Load Unfold

Satu load diikuti menurut waktu: lw x5, 0(x10), dengan x10 = 2000 dan word memori 2000 = 230.

Diprediksi dan di-commit sebelum pengujian. 

| Fase | Nilai baru di akhir fase | x5, PC |
|---|---|---|
| F FETCH | instr_q, instr_pc_q | lama |
| D DECODE | a_q = 2000, imm_q = 0 | lama |
| X EXECUTE | exec_q = 2000 | lama |
| M MEMORY | mdr_q = 230 | lama |
| C COMMIT | - | x5 = 230, PC + 4 |

## 13.2 BIBC Step 6: Representation - From One Long Path to Micro-Operations

### 13.2.1 BIBC Step 7: Component and Architecture - Name the Responsibilities

| Bagian baru | Tugas |
|---|---|
| Controller fase | Menentukan fase yang aktif sekarang |
| Register sementara | Menyimpan instruksi, operand, hasil, dan word memori |
| Gerbang commit | Mengizinkan penulisan register, store, dan perubahan PC hanya di COMMIT |

### 13.2.3 What Changes and What Does Not

| Sama dengan Bab 11 | Berbeda |
|---|---|
| Hasil setiap instruksi, aturan status, aturan memori, semua blok Bab 4 sampai 11 | Jumlah siklus clock, register sementara |

## 13.3 Instruction-Class Schedules

| Kelas | Fase | Siklus |
|---|---|---|
| Aritmetika, LUI, AUIPC, branch, JAL, JALR | F D X C | 4 |
| Load, store | F D X M C | 5 |
| Deferred, illegal | F D C | 3 |
| Load atau store misaligned | F D X M C, tanpa permintaan memori | 5 |
| Target misaligned | F D X C, tanpa pengalihan | 4 |

### 13.3.1 Current Chapter 13 Multi-Cycle Architecture

![Diagram logika. Kotak tebal adalah bagian baru; huruf adalah fase yang mengisi register.](evidence/CH13/captures/logic_diagram.png)

### 13.3.2 Controller FSM: Time Becomes an Explicit Design Object

![Diagram state controller. Memori di sini tanpa waktu tunggu, sehingga loop hanya diuji pada pengujian blok.](evidence/CH13/captures/fsm.png)

## 13.4 Loads and Stores Across Time

### 13.4.2 Deferred, Illegal, and Misaligned Behavior Across Phases

Instruksi deferred dan illegal langsung dari DECODE ke COMMIT. Alamat atau target misaligned baru diketahui setelah EXECUTE. Pada keempat kasus, COMMIT melaporkan status, tidak menulis apa pun, dan mempertahankan PC.

### 13.4.3 Reset and Microarchitectural State

Reset diberikan pada setiap fase: core kembali ke FETCH, PC = 0, dan tidak ada instruksi lama yang commit.

Temuan: pada listing 13.3 di buku, state yang tidak valid pergi ke COMMIT dengan data lamanya. Store yang belum selesai dapat menulis memori. Di sini flag valid dihapus dulu, sehingga COMMIT melaporkan illegal dan tidak menulis apa pun. Versi buku diuji sebagai cacat dan ditemukan.

| Catatan | Keputusan | Status |
|---|---|---|
| ADR-CH13-001 | Lima fase; setiap efek terjadi di COMMIT | Accepted |
| ADR-CH13-002 | State yang tidak valid dilaporkan sebagai illegal dan tidak dapat commit | Accepted |

## 13.5 Hardware Design Specification: Multi-Cycle Core Contract

| Kelompok | Aturan | HDS-MC |
|---|---|---|
| Arsitektur | Hasil sama dengan aturan instruksi; register sementara bukan state arsitektural | 001 sampai 010 |
| Fase | Pekerjaan setiap fase dan jumlah siklus | 011 sampai 020 |
| Commit | Register, store, dan PC berubah hanya di COMMIT | 021 sampai 030 |
| Kelas instruksi dan reset | Load, store, branch, status yang tidak ditangani, reset | 031 sampai 040 |
| Bukti | Dua perbandingan, state tidak valid, cacat, coverage | 041 sampai 050 |

Semua 50 kebutuhan beserta pengujian dan assertion: requirements/hds/HDS-CH13.md. Temuan: sebagian nomor pada tabel buku bergeser, sehingga diberi nomor sesuai urutan kalimat.

## 13.6 Bounded RTL: Temporary-State Bank

### 13.6.3 Verification Architecture: Two Comparisons, Not One

Perbandingan 1: setiap commit dengan model referensi Bab 11, yang tidak mengenal fase. Perbandingan 2: setiap siklus clock dengan model jadwal, yang tidak mengenal hasil. Commit juga dibandingkan dengan trace core single-cycle yang tersimpan.

{{csv evidence/CH13/equivalence.csv}}

Total: 12.916 commit sama dengan model referensi, 12.876 di antaranya juga sama dengan core single-cycle. 0 perbedaan.

## 13.7 Boundary Verification: Where Timing and Meaning Meet

### 13.7.2 Assertions: Protect the Temporal Contract

| Assertion | Aturan |
|---|---|
| a_commit_only | Tidak ada penulisan register, store, atau perubahan PC di luar COMMIT |
| a_status | Status bernilai 0 di luar COMMIT dan tepat satu nilai di COMMIT |
| a_hold_mdr | Register data memori berubah hanya untuk load yang diterima |
| a_next_pc | PC baru adalah alamat berikutnya yang dipilih |
| a_unhandled | Status lain tidak memiliki efek |

Daftar lengkap: CH13/sva. Semua assertion PASS.

### 13.7.3 Coverage: Did We Exercise the Temporal Space?

Dihitung dari trace RTL. Tidak ada yang kosong.

{{csv evidence/CH13/core_coverage.csv}}

### 13.7.4 Intentional Defect Campaign

Kedua belas cacat dari buku, ditambah listing buku untuk state tidak valid (nomor 13). Perbedaan pertama dari setiap cacat diprediksi sebelum pengujian. Semua 13 prediksi benar.

| No | Cacat | Perbedaan pertama: seharusnya, teramati |
|---|---|---|
| 1 | PC berubah di FETCH | Program A, D, PC: 0, 4 |
| 2 | Penulisan register di EXECUTE | Program A, X, tulis: 0, 1 |
| 3 | Store menulis di MEMORY | Program B, M, store: 0, 1 |
| 4 | Register instruksi selalu aktif | Program A, X, instr_q: 500093, FFAFFF6C |
| 5 | Operand B tidak disimpan | Program A, X, b_q: 7, 0 |
| 6 | Hasil EXECUTE tidak disimpan | Program A, C, exec_q: 5, 0 |
| 7 | Load bukan kelas memori | Program B, load, fase: 3, 4 |
| 8 | Register memori menyimpan setiap siklus | Program A, D, mdr_q: 0, BAD0BAD0 |
| 9 | Branch mengalihkan di EXECUTE | Program C, C, PC: 8, 4 |
| 10 | Instruksi deferred memajukan PC | ecall, C, PC berikutnya: 4, 8 |
| 11 | Kelas memori pergi ke COMMIT | Program B, store, fase: 3, 4 |
| 12 | State tidak valid ke FETCH tanpa laporan | Fase: 4, 0 |
| 13 | State tidak valid dapat commit (listing buku) | Status: illegal, supported |

Cacat 4 dan 8 dapat memberikan commit yang benar. Perbandingan commit saja tidak melihatnya; perbandingan siklus melihatnya.

## 13.8 First-Divergence Debugging in a Multi-Cycle Core

### 13.8.1 Root Cause, Repair, and Regression

| Hal | Cacat 9: branch mengalihkan di EXECUTE |
|---|---|
| Siklus berbeda pertama | Program C, bne pertama, COMMIT |
| Field berbeda pertama | PC: seharusnya 8, teramati 4 |
| Akar masalah | Input PC memakai hasil branch satu fase terlalu cepat |
| Perbaikan dan regresi | Hanya gerbang commit yang mengubah PC. PASS |

### 13.8.2 Cycle Count, CPI, and What We May Conclude

{{csv evidence/CH13/cycle_counts.csv}}

CPI adalah rata-rata jumlah siklus untuk satu instruksi. Angka ini tidak mengatakan apa pun tentang kecepatan: tidak ada periode clock yang diukur.

## 13.9 Integration Delta from Chapter 11

### 13.9.2 Tool and Reproducibility Record

Perintah: `run.py CH13`, lalu `nb.py CH13` (common/scripts). Seed: 20270101.

![Regresi Bab 13](evidence/CH13/captures/regression.png)

### 13.9.3 Exercise Tracks

#### NB13-001: Temporal State Explorer

**Result: PASS.** Setiap register sementara dirusak pada model setelah fasenya sendiri. Jika hasil akhir berubah, nilainya diperlukan.

{{csv evidence/CH13/nb13_001_lifetimes.csv|class,instruction,needed,not_needed}}

![Waktu saat setiap register dari sebuah load diperlukan](evidence/CH13/captures/nb13_001_lifetimes.png)

#### NB13-002: Architectural Equivalence Oracle

**Result: PASS.** Model dengan fase dibandingkan dengan model tanpa fase: 3.195 instruksi dan 13.255 siklus, semua commit sama. Word memori yang salah memberikan 231, bukan 230, dan ditemukan; setelah diperbaiki hasilnya sama lagi.

#### NB13-003: Cycle Count and CPI Explorer

**Result: PASS.** "equal_at" adalah periode clock, dibandingkan dengan single-cycle, saat kedua core memerlukan waktu yang sama. Ketiga kolom rasio adalah asumsi, bukan pengukuran.

{{csv evidence/CH13/nb13_003_cpi.csv|mix,source,memory_percent,cpi,equal_at}}

![Rasio waktu untuk tiga campuran instruksi. Di bawah 1,0 multi-cycle memerlukan waktu lebih sedikit.](evidence/CH13/captures/nb13_003_tradeoff.png)

#### NB13-004: Mutation Signature Search

**Result: PASS.** 13 dari 13 perbedaan pertama sama dengan prediksi (tabel pada 13.7.4).

![Cacat 1: PC sudah 4 di DECODE](evidence/CH13/waves/NB13-004_defect1.png)

#### RTL13-001: Phase Controller FSM

**Result: PASS.** Semua 8 kode state dengan semua 8 kombinasi input, dan pengujian acak 3.000 siklus dengan waktu tunggu memori.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH13/defects.csv|exercise,defect,before,with_defect,repaired|exercise=RTL13-001*}}

![Store melewati MEMORY](evidence/CH13/waves/RTL13-001_defect1.png)

#### RTL13-002: Instruction and Operand Holding Registers

**Result: PASS.** Instruksi, PC, operand, dan immediate berubah hanya dengan enable masing-masing. 1.200 siklus acak.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH13/defects.csv|defect,before,with_defect,repaired|exercise=RTL13-002}}

![Register instruksi terisi tanpa enable](evidence/CH13/waves/RTL13-002_defect1.png)

#### RTL13-003: Execute and Memory Temporary Registers

**Result: PASS.** Hasil, flag pengalihan, dan word memori mempertahankan nilainya sampai COMMIT.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH13/defects.csv|defect,before,with_defect,repaired|exercise=RTL13-003}}

![Register hasil tidak pernah terisi](evidence/CH13/waves/RTL13-003_defect1.png)

#### RTL13-004: Commit Gate and Side-Effect Control

**Result: PASS.** Semua 16 kombinasi input. Sebuah efek memerlukan COMMIT dan instruksi yang diterima.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH13/defects.csv|defect,before,with_defect,repaired|exercise=RTL13-004}}

![Penulisan register tanpa COMMIT](evidence/CH13/waves/RTL13-004_defect1.png)

#### RTL13-005: Integrated Multi-Cycle EduRV-32 Slice

**Result: PASS.** Tanpa peringatan lint, tanpa latch, 7.961 sel. Input instruksi hanya benar di FETCH dan data memori hanya benar saat pembacaan, sehingga nilai yang lama atau terlalu cepat akan terlihat.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH13/defects.csv|exercise,defect,before,with_defect,repaired|exercise=RTL13-005*}}

![Program B: load memakai input memori, bukan registernya](evidence/CH13/captures/load_defect.png)

#### ISA13-001: Same ADD, Different Timing

**Result: PASS.** add x3, x1, x2 = 002081B3, dengan 15 + 27 = 3C. Single-cycle menulis x3 pada siklus 1, multi-cycle pada siklus 4. Nilai dan PC berikutnya sama.

![Kedua core dalam satu pengujian: sc adalah single-cycle, mc adalah multi-cycle](evidence/CH13/captures/gtkwave_two_cores.png)

#### ISA13-002: Load Temporal Trace

**Result: PASS.** x10 = 40, word memori 40 = 80FF7F01, word 44 = 0000C0DE.

| Word | Instruksi | exec_q | mdr_q | Register |
|---|---|---|---|---|
| 00350083 | lb x1, 3(x10) | 43 | 80FF7F01 | FFFFFF80 |
| 00354103 | lbu x2, 3(x10) | 43 | 80FF7F01 | 00000080 |
| 00251183 | lh x3, 2(x10) | 42 | 80FF7F01 | FFFF80FF |
| 00255203 | lhu x4, 2(x10) | 42 | 80FF7F01 | 000080FF |
| 00052283 | lw x5, 0(x10) | 40 | 80FF7F01 | 80FF7F01 |
| 00150303 | lb x6, 1(x10) | 41 | 80FF7F01 | 0000007F |
| 00452003 | lw x0, 4(x10) | 44 | 0000C0DE | tidak menulis |

![GTKWave: pembacaan pada fase 3, penulisan register pada fase 4](evidence/CH13/captures/gtkwave_load.png)

#### ISA13-003: Store Commit Boundary

**Result: PASS.** x10 = 40, x11 = A1B2C3D4. Sinyal tulis aktif hanya di COMMIT.

| Word | Instruksi | Strobe | Data tulis |
|---|---|---|---|
| 00B500A3 | sb x11, 1(x10) | 0010 | 0000D400 |
| 00B501A3 | sb x11, 3(x10) | 1000 | D4000000 |
| 00B51123 | sh x11, 2(x10) | 1100 | C3D40000 |
| 00B52223 | sw x11, 4(x10) | 1111 | A1B2C3D4 |
| 00B52123 | sw x11, 2(x10) | 0000 | access_misaligned, tidak menulis |

![GTKWave: sw pada 44 menulis di fase 4; sw misaligned pada 42 tidak menulis](evidence/CH13/captures/gtkwave_store.png)

#### ISA13-004: Branch Redirect at Commit

**Result: PASS.** Target sudah siap setelah EXECUTE, tetapi PC baru berubah setelah COMMIT.

| PC | Word | Instruksi | exec_q | PC setelah COMMIT |
|---|---|---|---|---|
| 00 | 00208463 | beq x1, x2, +8 | 08 | 08 |
| 08 | 00209463 | bne x1, x2, +8 | 0C | 0C |
| 0C | 00208363 | beq x1, x2, +6 | 12 | 0C, target_misaligned |

![GTKWave: exec_q = 8 pada fase 4, dan ia = 8 satu siklus kemudian](evidence/CH13/captures/gtkwave_branch.png)

#### ISA13-005: Deferred and Illegal Hold Behavior

**Result: PASS.** Fase F D C. Register dan memori tetap sama, dan PC tetap 0 saat instruksi dijalankan untuk kedua kali.

| Word | Instruksi | Status |
|---|---|---|
| 00000073 | ecall | deferred |
| 022081B3 | mul x3, x1, x2, tidak ada di RV32I | illegal |

## 13.10 Misconception Repair

### 13.10.1 Functional Evidence Package

| Yang diminta | Lokasi |
|---|---|
| Arsitektur, HDS, interface | requirements/hds/HDS-CH13.md, requirements/interfaces/CH13_interfaces.md |
| Dua model | CH13/model |
| RTL dan testbench | CH13/rtl, CH13/tb |
| Trace state dan commit | evidence/CH13, file path_* dan trace_* |
| Assertion, coverage, cacat | 13.7.2, 13.7.3, 13.7.4 |
| Ruang lingkup | Belum dikerjakan: wait state pada core, trap, timing, area, dan daya |

### 13.10.4 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 6 of 14 Yes, 8 Not yet (CH13/confidence_check.md).
