# Chapter 11: Complete Single-Cycle EduRV-32 (PR-D3.11)

## 11.1 Opening Engineering Question: What Must a Utility Processor Actually Do?

### 11.1.2 BIBC Steps 2-3: Stimulus and Observation

Tugas: baca sebuah sampel, tambah 1, simpan hasilnya. Awal: PC = 1000, x10 = 2000, x11 = 2004, word memori 2000 = 230. Ketiga baris diprediksi dan teramati pada core.

| PC | Instruksi | Perubahan |
|---|---|---|
| 1000 | lw x5, 0(x10) | x5 = 230 |
| 1004 | addi x5, x5, 1 | x5 = 231 |
| 1008 | sw x5, 0(x11) | word 2004 = 231, PC = 100C |

## 11.2 Big-Picture UtilitySoC View: Where Chapter 11 Sits

### 11.2.1 What "Complete" Means in Chapter 11

| Lengkap | Tidak termasuk |
|---|---|
| Semua 37 instruksi dalam profil, satu per siklus clock, diambil oleh PC milik core sendiri | FENCE, ECALL, EBREAK, trap, CSR, cache, wait state bus, timing closure, ASIC |

## 11.3 Instruction-Fetch Contract

### 11.3.1 The Commit Boundary: What May Change at the Edge?

Instruksi yang diterima dapat mengubah PC, satu register, dan satu word memori. Status lain mempertahankan PC, tidak menulis apa pun, dan dilaporkan. Ini adalah kebijakan proyek ini, bukan trap.

### 11.3.2 Whole-Core Status Composition

| Status akhir | Kapan | Commit |
|---|---|---|
| supported | Sah dan selaras | PC dan penulisan register atau memori yang diizinkan |
| deferred | FENCE, ECALL, EBREAK, CSR | Tidak ada |
| illegal | Encoding tidak dikenal atau salah, atau kesalahan internal | Tidak ada |
| access_misaligned | Load atau store sah pada alamat yang salah | Tidak ada |
| target_misaligned | Branch atau jump sah ke alamat yang salah | Tidak ada |

### 11.3.3 Current Chapter 11 Integration Architecture

![Diagram logika: blok Bab 4 sampai 10 dan dua composer baru](evidence/CH11/captures/logic_diagram.png)

## 11.4 Compact Hardware Design Specification

| Kelompok | Aturan | HDS-CORE |
|---|---|---|
| Pengambilan dan decode | Alamat = PC; Bab 6, 9, dan 10 melakukan decode tanpa perubahan | 001 sampai 009 |
| Memori dan control flow | Alamat = rs1 + immediate; load ke x0 tetap membaca; store tidak pernah menulis rd | 010 sampai 016 |
| Status | Lima nilai yang saling meniadakan | 017 sampai 027 |
| Commit | Satu sinyal accept untuk PC, register, dan memori | 019 sampai 030 |
| Trace dan pemeriksaan | Satu baris per instruksi; bandingkan perbedaan pertama | 031 sampai 040 |

Semua 40 kebutuhan beserta pengujian dan assertion: requirements/hds/HDS-CH11.md.

### 11.4.3 The Independent Whole-Core Reference Model

CH11/model/step_model.py menjalankan satu instruksi setiap kali dari aturan ISA. Model ini tidak mengenal modul atau selektor. Hasilnya sama dengan oracle Bab 10 yang lama, dan dengan Spike untuk 60 program acak (5.395 instruksi, 0 perbedaan).

## 11.6 Verification Plan: Programs, Not Just Instructions

### 11.6.1 Directed Program A: Arithmetic State Propagation

Diprediksi dan di-commit sebelum pengujian. 

| PC | Instruksi | Commit | PC berikutnya |
|---|---|---|---|
| 00 | addi x1, x0, 5 | x1 = 5 | 04 |
| 04 | addi x2, x0, 7 | x2 = 7 | 08 |
| 08 | add x3, x1, x2 | x3 = C | 0C |
| 0C | sub x4, x3, x1 | x4 = 7 | 10 |
| 10 | xor x5, x4, x2 | x5 = 0 | 14 |

### 11.6.2 Directed Program B: Memory Round Trip

| PC | Instruksi | Hasil |
|---|---|---|
| 0C | sw x2, 0(x1) | Byte 40 sampai 43 = 44, 33, 22, 11 |
| 10 | lb x3, 0(x1) | x3 = 00000044 |
| 14 | lbu x4, 3(x1) | x4 = 00000011 |
| 18 | lh x5, 2(x1) | x5 = 00001122 |
| 1C | lw x6, 0(x1) | x6 = 11223344 |
| 20 | lw x0, 0(x1) | Memori dibaca, tanpa commit register |

![GTKWave, Program B: load terakhir memiliki mr = 1 dan we = 0](evidence/CH11/captures/gtkwave_program_b.png)

### 11.6.3 Directed Program C: Branch and Jump History

Riwayat PC: 00, 04, 08, 04, 08, 04, 08, 0C, 14. Branch diambil dua kali dan tidak diambil satu kali. x5 = 10. Alamat 10 tidak pernah dijalankan, sehingga x6 tidak ditulis. x7 = 7.

![GTKWave, Program C: ia mengikuti riwayat PC yang diprediksi](evidence/CH11/captures/gtkwave_program_c.png)

## 11.7 Assertions: Whole-Core Safety Becomes Executable

| Assertion | Aturan |
|---|---|
| a_status_onehot | Tepat satu status akhir |
| a_supported_commits | Supported dan diterima selalu sama |
| a_no_bad_rf_commit, a_no_bad_memory | Status lain tidak menulis apa pun dan tidak membuat permintaan |
| a_hold_pc, a_next_pc | PC tetap, atau pindah ke PC berikutnya yang dipilih |
| a_store_no_rf_commit, a_load_x0, a_load_reads | Efek samping store dan load |
| a_address, a_code3, a_fetch | Penjumlahan alamat, kode 3 dicadangkan, alamat pengambilan = PC |
| a_reset | PC = 0 dan tanpa commit selama reset |

### 11.7.1 Functional Coverage: Did the Whole Core Exercise Its Contracts?

Dihitung dari trace RTL. Tidak ada yang kosong.

{{csv evidence/CH11/core_coverage.csv}}

### 11.7.2 Mandatory Whole-Core Defect Injection

Kedua belas cacat dari buku diuji, ditambah satu untuk reset. Program, PC, dan field dari setiap perbedaan pertama diprediksi sebelum pengujian, dan ke-13 prediksi benar.

| Cacat | Perbedaan pertama | HDS-CORE |
|---|---|---|
| PC berikutnya selalu PC + 4 | Program C, PC 08, PC berikutnya | 012, 020 |
| Penulisan register tanpa gerbang accept | Load misaligned menulis x3 | 022 |
| Penulisan store tanpa gerbang | Store misaligned menulis memori | 023 |
| Load memakai kode write-back 3 | Program B, PC 10, illegal | 009, 016 |
| Operand B tidak diganti untuk load atau store | Program B, PC 0C, alamat 11223384 | 010 |
| Load ke x0 membatalkan pembacaan | Program B, PC 20, tidak ada pembacaan | 014 |
| Store menulis register | sw x3, 4(x1) menulis x4 | 015, 030 |
| Target misaligned diabaikan | JAL ke 0A diterima | 025 |
| Store misaligned diterima | Status supported | 023, 024 |
| Instruksi deferred memajukan PC | ECALL, PC berikutnya 08 | 017, 021 |
| Opcode tidak dikenal dijalankan sebagai ADD | Status supported | 018 |
| Trace melaporkan PC setelah perubahan | Program A, baris pertama | 031 |
| Commit saat reset aktif | Nilai pertama D, bukan B | 003 |

Dua perubahan tunggal tidak terlihat dari luar, karena store misaligned ditahan oleh dua pengaman: pemeriksaan keselarasan dan gerbang accept. Menghapus satu pengaman tidak mengubah apa pun pada program uji. Menghapus keduanya ditemukan.

### 11.7.3 Root Cause: Find the First Broken Responsibility

| Hal | Store menulis register |
|---|---|
| Baris berbeda pertama | Program store misaligned, PC 04, sw x3, 4(x1) |
| Field berbeda pertama | rd_we: seharusnya 0, teramati 1 |
| Akar masalah | Write enable juga aktif untuk store. Bit immediate [4:0] = 4 lalu dipakai sebagai rd. |
| Mengapa Program B tidak menunjukkannya | Store di program itu memiliki offset 0, sehingga rd palsu adalah x0 |
| Perbaikan dan regresi | Write enable hanya untuk load dan penulisan Bab 9. PASS |

### 11.7.4 The Single-Cycle Critical Path Is Now Visible

Jalur terpanjang adalah load: PC, memori instruksi, decode, register file, ALU, memori data, load unit, write-back. Tidak ada timing yang diukur.

## 11.8 Exercise Execution Standard

Perintah: `python3 common/scripts/run.py CH11`. Seed: 20270101.

![Regresi Bab 11](evidence/CH11/captures/regression.png)

### 11.8.2 Notebook Exercise Track

#### NB11-001: Architectural State-Step Table

**Result: PASS.** PC mulai dari 100, x1 = 40, x2 = 7, x4 = FFFFFFFF, word memori 40 = 80FF7F01. Nilai yang diharapkan ditulis dengan tangan.

{{csv evidence/CH11/nb11_001_state_steps.csv}}

#### NB11-002: First-Divergence Trace Comparator

**Result: PASS.** Trace yang sama memberikan PASS. Dengan cacat pada baris 4 dan 7, hanya baris 4 yang dilaporkan. Setelah baris 4 diperbaiki, baris 7 dilaporkan. Setelah keduanya diperbaiki: PASS. Trace yang berakhir terlalu cepat juga dilaporkan.

#### NB11-003: Program-Level Reference Runner

**Result: PASS.** Program A sampai C dan tugas data pada 11.1.2 dijalankan pada model referensi. Setiap nilai antara cocok dengan prediksi. Tabel: evidence/CH11/nb11_003_programs.csv.

#### NB11-004: Random Short-Program Generator

**Result: PASS.** 405 program dengan 10 sampai 50 instruksi. Setiap program berakhir pada instruksi terakhirnya; tidak ada henti yang tidak terduga. Lima seed yang dicatat:

{{csv evidence/CH11/seed_manifest.csv}}

### 11.8.3 RTL Exercise Track

#### RTL11-001: Whole-Core Status Composer

**Result: PASS.** Semua 24 kombinasi input yang bermakna.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH11/defects.csv|defect,before,with_defect,repaired|exercise=RTL11-001}}

![Load tetap deferred](evidence/CH11/waves/RTL11-001_defect1.png)

#### RTL11-002: Final Commit Composer

**Result: PASS.** Semua 128 kombinasi kontrol dengan 1.024 set data.

| Diterima | Load | rf_we dari Bab 9 | Penulisan register | Nilai |
|---|---|---|---|---|
| 0 | bebas | bebas | 0 | - |
| 1 | 0 | 0 | 0 | - |
| 1 | 0 | 1 | 1 | Nilai Bab 8 |
| 1 | 1 | bebas | 1 | Nilai load |

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH11/defects.csv|defect,before,with_defect,repaired|exercise=RTL11-002}}

![Penulisan register tanpa penerimaan](evidence/CH11/waves/RTL11-002_defect1.png)

#### RTL11-003: Complete Core Structural Integration

**Result: PASS.** Tanpa peringatan lint, tanpa latch, 6.284 sel. Semua file RTL Bab 4 sampai 10 memiliki hash yang sama dengan rilis Hari 2 (evidence/CH11/frozen_sources.csv). Smoke test: Program A dan tugas data pada alamat 1000.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH11/defects.csv|defect,before,with_defect,repaired|exercise=RTL11-003}}

![Core mengambil dari alamat 0, bukan 1000](evidence/CH11/waves/RTL11-003_defect1.png)

#### RTL11-004: Program-Level Self-Checking Testbench

**Result: PASS.** Testbench hanya menggerakkan clock, reset, dan memori. Setiap baris trace, semua register setelah setiap instruksi, dan memori akhir dibandingkan.

| Program | Baris trace | Hasil |
|---|---|---|
| A, B, dan C | 23 | PASS |
| Nilai batas, jump mundur, reset | 36 | PASS |
| Dua belas kasus henti | 49 | PASS |
| Lima seed yang dicatat | 147 | PASS |
| 400 program acak lainnya | 12.562 | PASS |

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH11/defects.csv|exercise,defect,before,with_defect,repaired|exercise=RTL11-004*}}

![Program C: branch tidak mengalihkan PC](evidence/CH11/waves/RTL11-004_defect1.png)

#### RTL11-005: Integration Mutation Campaign

**Result: PASS.** Setiap cacat disuntikkan sendiri, lalu diperbaiki. Perbedaan pertama: lihat 11.7.2.

{{csv evidence/CH11/defects.csv|defect,before,with_defect,repaired|exercise=RTL11-005}}

### 11.8.4 ISA Exercise Track

![Pemeriksaan silang Program A sampai C dengan assembler dan Spike. Spike mulai dari 80000000 dan datanya berada di 80010000.](evidence/CH11/captures/assembler_spike.png)

#### ISA11-001: Assemble and Trace an Arithmetic Dependency Chain

**Result: PASS.** Kelima word yang diprediksi sama dengan output assembler. Decode manual:

| Word | funct7 / immediate | rs2 | rs1 | funct3 | rd | Opcode | Arti |
|---|---|---|---|---|---|---|---|
| 002081B3 | 0000000 | 2 | 1 | 000 | 3 | 33 | add x3, x1, x2 |
| 00500093 | 5 | - | 0 | 000 | 1 | 13 | addi x1, x0, 5 |

#### ISA11-002: Store-Then-Load Round Trip

**Result: PASS.** Nilai: lihat 11.6.2. Byte memori 40 sampai 43 sebelum: 00, 00, 00, 00. Sesudah: 44, 33, 22, 11, karena byte terendah disimpan lebih dulu. lw x0 tetap membaca memori dan tidak menulis register.

#### ISA11-003: Branch Loop and JAL Link

**Result: PASS.** Offset bne = -4, offset jal = +8. Link x5 = 0C + 4 = 10. Riwayat PC: lihat 11.6.3.

#### ISA11-004: Deferred and Illegal Stop Signatures

**Result: PASS.** Instruksi uji berada di PC 04. x3 = 55 dan word memori 40 = CAFEF00D tidak berubah, dan PC tetap 04 selama dua siklus berikutnya.

| Word | Instruksi | Status |
|---|---|---|
| 00000073 | ecall | deferred |
| 00100073 | ebreak | deferred |
| 0FF0000F | fence | deferred |
| 022081B3 | mul x3, x1, x2, tidak ada di RV32I | illegal |
| 002081FF | Opcode 7F tidak dikenal | illegal |
| 0030B023 | Store dengan funct3 3 | illegal |

Ini bukan trap: tidak ada penyebab yang disimpan dan tidak ada handler yang berjalan.

#### ISA11-005: Misalignment as Runtime Evidence, Not Encoding Illegality

**Result: PASS.** Word tersebut adalah instruksi yang sah. Hanya alamat saat berjalan yang salah, sehingga statusnya bukan illegal. Register, memori, dan PC tidak berubah.

| Instruksi | Alamat atau target | Status |
|---|---|---|
| lw x3, 0(x1) | 42 | access_misaligned |
| sw x3, 1(x1) | 41 | access_misaligned |
| sh x3, 0(x1) | 41 | access_misaligned |
| jal x3, +6 | 0A | target_misaligned |
| jalr x3, 2(x1) | 42 | target_misaligned |
| beq x0, x0, +6 | 0A | target_misaligned |

## 11.9 Integrated Mini Project: Release the First Whole-Core Evidence Package

**Result: PASS.**

| Yang diminta | Lokasi |
|---|---|
| Sumber yang dibekukan | evidence/CH11/frozen_sources.csv |
| Arsitektur dan HDS | 11.3.3 dan requirements/hds/HDS-CH11.md |
| Model referensi | CH11/model |
| Core dan model memori | CH11/rtl, CH11/tb |
| Program dan machine word | evidence/CH11/programs |
| Trace referensi dan RTL | evidence/CH11, file trace_* |
| Assertion dan coverage | 11.7, 11.7.1 |
| Cacat yang ditemukan, 13 dalam campaign | 11.7.2 |
| Log dan hash sumber | evidence/CH11/regression.log, evidence/CH11/source_hashes.txt |
| Ruang lingkup | Belum dikerjakan: FENCE, ECALL, EBREAK, trap, CSR, timing bus, ASIC closure |

### 11.9.2 Engineering Decisions for the Chapter 11 Baseline

| Catatan | Keputusan | Status |
|---|---|---|
| ADR-CH11-001 | Core berhenti pada status yang tidak ditangani; memori menjawab pada siklus yang sama | Accepted |
| ADR-CH11-002 | Tidak ada commit saat reset aktif. Listing di buku tidak menahannya. | Accepted |
| ADR-CH11-003 | Wrapper Bab 10 tidak diubah; bloknya dihubungkan kembali dalam core baru | Accepted |

## 11.10 EduRV-32 Processor Progress

| Dari bab sebelumnya | Baru | Belum ada |
|---|---|---|
| Semua blok Bab 4 sampai 10, tidak berubah | Core lengkap yang mengambil dan menjalankan programnya sendiri, dengan trace | Multi-cycle (Bab 13), pipeline (Bab 14), trap |

### 11.10.2 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 8 of 14 Yes, 6 Not yet (CH11/confidence_check.md).
