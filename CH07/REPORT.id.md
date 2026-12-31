# Chapter 7: Program Counter and Control Flow (PR-D2.07)

## 7.1 A Decoder That Still Cannot Run a Program

### 7.1.2 Notice and Predict: The PC Is State, Not a Label

Diprediksi dan di-commit sebelum pengujian. 

| Kasus | Prediksi | Pengamatan |
|---|---|---|
| PC 0x100, tanpa redirect | 0x104 | Sama |
| PC 0xFFFFFFFC, tanpa redirect | 0x00000000 | Sama |
| BEQ, PC 0x100, 7 dan 7, offset -8 | Taken, 0xF8 | Sama |
| BEQ, PC 0x100, 7 dan 8, offset -8 | Not taken, 0x104 | Sama |
| BLT dan BLTU dengan FFFFFFFF dan 1 | BLT taken, BLTU not taken | Sama |
| JAL, PC 0x200, offset 0x20 | Target 0x220, link 0x204 | Sama |
| JALR, PC 0x300, rs1 0x1001, offset 4 | Target 0x1004, link 0x304 | Sama |

Prosesor harus mengingat satu hal untuk mengambil instruksi berikutnya: alamat saat ini. Karena itu PC adalah register.

## 7.3 JALR: The Target Comes from a Register

### 7.3.3 Current Component Architecture

![Diagram logika: PC, pembanding, penjumlah target, dan pemilihan next PC](evidence/CH07/captures/logic_diagram.png)

## 7.4 Controlled Chapter 7 Interfaces

### 7.4.1 Compact Hardware Design Specification

| Blok | Aturan |
|---|---|
| PC | 32 bit, reset asinkron aktif-rendah ke 0, diperbarui pada tepi naik clock |
| Pembanding branch | Enam relasi; BLT dan BGE bertanda, BLTU dan BGEU tanpa tanda; funct3 010 dan 011 ilegal |
| Alamat berikutnya | PC + 4 kecuali satu permintaan sah mengalihkannya. Branch dan JAL: PC + immediate. JALR: rs1 + immediate dengan bit 0 dinolkan |
| Link | Selalu PC + 4 |
| Keamanan | Dua kelas sekaligus adalah ilegal. Target yang bukan kelipatan 4 dilaporkan. |

Semua kebutuhan beserta pengujian dan assertion: requirements/hds/HDS-CH07.md.

### 7.4.2 Independent Python Control-Flow Model

Oracle target (CH07/model/control_flow_model.py) bekerja dengan bilangan bulat dan tidak berbagi kode dengan RTL. Semua 16 unit test lulus. Oracle juga dibandingkan dengan Spike, sebuah simulator RISC-V: 2.931 instruksi dengan 816 jump dan branch, 0 perbedaan.

## 7.6 Verification Plan: Prove the Transition, Not Just the Arithmetic

### 7.6.3 Assertions and Invariants

| Aturan yang diperiksa di setiap pengujian | File |
|---|---|
| PC bernilai 0 selama reset dan mengambil alamat berikutnya pada tepi clock | CH07/sva/pc_sva.sv |
| Link sama dengan PC + 4; target JALR memiliki bit 0 = 0; kelas yang tumpang tindih ilegal; permintaan ilegal tidak pernah mengalihkan | CH07/sva/control_flow_sva.sv |
| Transisi ilegal atau misaligned mempertahankan PC | CH07/sva/slice_sva.sv |

Satu assertion awalnya memberi alarm palsu: reset singkat di antara dua tepi clock tidak terlihat olehnya. Assertion kini mengikuti reset asinkron. RTL sudah benar dan tidak berubah.

## 7.7 Functional Coverage Thinking

{{csv evidence/CH07/control_flow_coverage.csv}}

### 7.7.1 Defect Injection: Make the Processor Go to the Wrong Place

Kesembilan cacat yang diminta buku disuntikkan dan ditemukan.

| Cacat yang diminta | Ditemukan di |
|---|---|
| PC + 8; basis branch PC + 4; immediate B digeser lagi; keputusan branch dibalik | RTL7-005 |
| BLT tanpa tanda | RTL7-002, RTL7-005 |
| Bit 0 JALR dibiarkan; link sama dengan target; misalignment tidak dilaporkan | RTL7-003, RTL7-005 |
| Lebih dari satu kelas diterima | RTL7-003 |

### 7.7.2 A Representative Root-Cause Record

| Hal | Branch menuju alamat yang salah |
|---|---|
| Teramati | beq di 0x0C menuju 0x18 |
| Seharusnya | 0x14 |
| Pemicu | Setiap branch yang taken dengan offset |
| Akar masalah | Target memakai PC + 4 sebagai basis |
| Perbaikan | Memakai PC saat ini |
| Regresi | PASS |

## 7.8 Walk a Small Program-Order Trace

Setiap alamat di bawah ini diprediksi sebelum pengujian, dan semuanya cocok. Register: x5 = 3, x6 = 3, x7 = 4, x10 = FFFFFFFF, x11 = 1, x12 = 0x44.

| PC | Instruksi | Next PC | Alasan |
|---|---|---|---|
| 0x00, 0x04, 0x08 | addi, addi, add | 0x04, 0x08, 0x0C | PC + 4 |
| 0x0C | beq x5, x6, +8 | 0x14 | Taken maju |
| 0x14 | beq x5, x7, +8 | 0x18 | Not taken |
| 0x18 | jal x1, +24 | 0x30 | Jump, link 0x1C |
| 0x30 | blt x10, x11, +8 | 0x38 | Taken, -1 lebih kecil dari 1 |
| 0x38 | bne x5, x7, -28 | 0x1C | Taken mundur |
| 0x1C | bltu x10, x11, +8 | 0x20 | Not taken, tanpa tanda |
| 0x20 | bge x11, x10, +8 | 0x28 | Taken |
| 0x28 | jalr x0, 1(x12) | 0x44 | 0x45 dengan bit 0 dinolkan |
| 0x44 | bgeu x10, x11, +8 | 0x4C | Taken |
| 0x4C | jal x0, +6 | 0x4C | Kandidat 0x52 misaligned, sehingga PC tetap |

![GTKWave: jejak PC dengan branch yang taken, jump, dan target misaligned](evidence/CH07/captures/gtkwave_pc_trace.png)

## 7.9 Exercise Execution Standard: From PC Meaning to Evidence

### 7.9.2 Notebook Exercise Track

#### NB7-001: PC Transition Explorer

**Result: PASS.** Sembilan transisi (evidence/CH07/nb7_001_transitions.csv).

{{csv evidence/CH07/nb7_001_transitions.csv}}

#### NB7-002: Branch Signedness Matrix

**Result: PASS.** 25 pasangan operand, enam relasi. Pada 12 pasangan, jawaban bertanda dan tanpa tanda berbeda. Contoh:

| rs1 | rs2 | BLT | BLTU | BGE | BGEU |
|---|---|---|---|---|---|
| FFFFFFFF | 00000001 | 1 | 0 | 0 | 1 |
| 00000001 | FFFFFFFF | 0 | 1 | 1 | 0 |
| 80000000 | 7FFFFFFF | 1 | 0 | 0 | 1 |
| 00000001 | 00000001 | 0 | 0 | 1 | 1 |

#### NB7-003: Control-Flow Oracle

**Result: PASS.** Sembilan kasus terarah, termasuk tiga kasus ilegal yang tetap di PC + 4 tanpa redirect. 16 unit test lulus.

#### NB7-004: Mutation Signature Search

**Result: PASS.** Input terkecil yang menunjukkan setiap cacat:

| Cacat | Input | Benar | Yang cacat | Diperbaiki |
|---|---|---|---|---|
| BLT tanpa tanda | blt, FFFFFFFF, 00000000, +8 | 00000008 | 00000004 | PASS |
| Basis PC + 4 | beq, 00000000, 00000000, +8 | 00000008 | 0000000C | PASS |
| Link sama dengan target | beq, 00000000, 00000000, +8 | 00000004 | 00000008 | PASS |
| Bit 0 JALR dibiarkan | jalr, 00000000, +1 | 00000000 | 00000001 | PASS |

### 7.9.3 RTL Exercise Track

Perintah: `python3 common/scripts/run.py CH07`. Seed: 20261231.

![Regresi Bab 7](evidence/CH07/captures/regression.png)

#### RTL7-001: Program Counter State

**Result: PASS.** 604 pemeriksaan selama 300 siklus, termasuk reset di antara tepi clock.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH07/defects.csv|defect,before,with_defect,repaired|exercise=RTL7-001}}

![Reset dibuat sinkron: PC tidak diketahui sebelum tepi clock pertama](evidence/CH07/waves/RTL7-001_defect1.png)

#### RTL7-002: Branch Comparator

**Result: PASS.** 2.512 perbandingan: tabel lengkap nilai batas untuk kedelapan kode funct3 (evidence/CH07/branch_table.csv) dan nilai acak dengan seed.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH07/defects.csv|defect,before,with_defect,repaired|exercise=RTL7-002}}

![BLT dibandingkan tanpa tanda](evidence/CH07/waves/RTL7-002_defect1.png)

#### RTL7-003: Target and Next-PC Control

**Result: PASS.** 4.178 keputusan dibandingkan dengan oracle, 12.534 pemeriksaan.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH07/defects.csv|defect,before,with_defect,repaired|exercise=RTL7-003}}

![Bit 0 JALR tidak dinolkan: 0x1005, bukan 0x1004](evidence/CH07/waves/RTL7-003_defect1.png)

#### RTL7-004: Chapter 6 + Register File + Control-Flow Integration

**Result: PASS.** 2.217 siklus, termasuk 1.500 instruksi acak. File Bab 5 dan 6 tidak berubah.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH07/defects.csv|defect,before,with_defect,repaired|exercise=RTL7-004}}

![Branch memakai immediate I](evidence/CH07/waves/RTL7-004_defect1.png)

#### RTL7-005: PC Trace Regression and Mutations

**Result: PASS.** Program pada 7.8 berjalan di RTL. Setiap cacat pertama kali terlihat di alamat yang diprediksi.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH07/defects.csv|defect,before,with_defect,repaired|exercise=RTL7-005}}

![Basis branch adalah PC + 4: 0x18, bukan 0x14](evidence/CH07/waves/RTL7-005_defect1.png)

## 7.10 ISA Exercise Track: Follow the Address

Keenam machine word diprediksi sebelum assembler dipakai, dan assembler memberikan word yang sama.

![Pemeriksaan silang dengan assembler dan Spike](evidence/CH07/captures/assembler_spike.png)

#### ISA7-001: Backward Loop Branch

**Result: PASS.** bne x5, x6, -8 di PC 0x108, word FE629CE3.

| Kondisi | Next PC |
|---|---|
| x5 = 1, x6 = 0 | 0x100, loop berulang |
| x5 = x6 | 0x10C, loop selesai |

#### ISA7-002: BLT versus BLTU

**Result: PASS.** x10 = FFFFFFFF, x11 = 1, offset +16, PC 0x100.

| Instruksi | Word | x10 dibaca sebagai | Next PC |
|---|---|---|---|
| blt x10, x11, +16 | 00B54863 | -1 | 0x110, taken |
| bltu x10, x11, +16 | 00B56863 | 4.294.967.295 | 0x104, not taken |

#### ISA7-003: JAL Link

**Result: PASS.** jal x1, +32 di PC 0x200, word 020000EF: target 0x220, link 0x204. Link adalah alamat setelah jump, bukan target.

#### ISA7-004: JALR Return-Like Case

**Result: PASS.** jalr x0, 4(x1) dengan x1 = 0x1001, word 00408067: jumlah 0x1005, target 0x1004. rd = x0, sehingga link tidak disimpan.

#### ISA7-005: Misaligned Redirect Evidence Is Not Trap Commit

**Result: PASS.** jal x0, +6 di PC 0x4C, word 0060006F: kandidat 0x52 bukan kelipatan 4. Slice hanya melaporkannya dan mempertahankan PC. Register trap belum ada. Spike, yang memiliki trap, menghasilkan exception address-misaligned untuk kasus yang sama.

### 7.10.1 Integrated Mini Project: Verified Control-Flow Explorer

**Result: PASS.** Jejak: evidence/CH07/program_order_trace.csv, ditampilkan pada 7.8.

| Skenario yang diminta | Alamat | Status |
|---|---|---|
| Tiga instruksi biasa | 0x00, 0x04, 0x08 | PASS |
| BEQ taken, dan BEQ not taken dengan offset yang sama | 0x0C, 0x14 | PASS |
| BNE mundur | 0x38 | PASS |
| BLT dan BLTU memberi jawaban berbeda | 0x30, 0x1C | PASS |
| Target dan link JAL | 0x18 | PASS |
| JALR menolkan bit 0 | 0x28 | PASS |
| Target misaligned dilaporkan, tanpa klaim trap | 0x4C | PASS |
| Minimal tiga cacat gagal lalu pulih | Delapan di RTL7-005 | PASS |

### 7.10.3 Engineering Decisions for the Control-Flow Baseline

| Catatan | Keputusan | Status |
|---|---|---|
| ADR-CH07-001 | Transisi ilegal atau misaligned mempertahankan PC | Accepted |
| ADR-CH07-002 | Satu penjumlah target untuk branch, JAL, dan JALR | Accepted |

## 7.11 Misconception Repair

### 7.11.2 EduRV-32 Processor Progress

| Dari bab sebelumnya | Baru | Belum ada |
|---|---|---|
| ALU, register file, dan decoder, tidak berubah | PC, pembanding branch, pemilihan alamat berikutnya | Pemilihan operand, write-back, unit kontrol, memori |

### 7.11.3 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 7 of 20 Yes, 13 Not yet (CH07/confidence_check.md).
