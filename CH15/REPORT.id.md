# Chapter 15: Data Hazards, Stalls, and Forwarding (PR-D4.15)

## 15.1 Opening Engineering Question: Which Value Does the Consumer Actually Own?

### 15.1.2 BIBC Steps 2-3: Stimulus and Observation - A RAW Producer/Consumer Pair

Diprediksi dan di-commit sebelum pengujian. Dua instruksi: instruksi kedua memerlukan hasil instruksi pertama. Nilai awal (desimal): x2 = 10, x3 = 7, x4 = 3, x5 lama = 100.

| Instruksi | Memerlukan | Hasil benar | Dengan x5 lama |
|---|---|---|---|
| add x5, x2, x3 | x2, x3 | 17 | 17 |
| sub x6, x5, x4 | x5 baru, x4 | 14 | 97 |

### 15.1.3 BIBC Step 4: Signature - Newest Correct Value or an Explicit Wait

Instruksi pembaca mendapat nilai benar yang terbaru, atau menunggu. Instruksi itu tidak pernah memakai nilai lama.

## 15.2 BIBC Step 5: Functional Hypothesis - Dependency, Availability, and Priority

### 15.2.1 BIBC Step 6: Representation - Dependency and Availability Graph

Kapan hasil tersedia, dan dari mana pembaca mengambilnya? Jarak 1 berarti instruksi berikutnya.

{{csv evidence/CH15/nb15_002_availability.csv}}

### 15.2.2 BIBC Step 7: Name the New Responsibilities

![Core Bab 15. Kotak tebal adalah bagian baru.](evidence/CH15/captures/logic_diagram.png)

### 15.2.3 Inherited Chapter 14 Contracts and the Deferred Responsibility Now Closed

HDS-PL-037 dari Bab 14 kini diselesaikan. Register boleh dibaca langsung setelah penulisnya, dan load boleh mengikuti langsung store ke word yang sama. Hanya 5 slot setelah perubahan PC yang tersisa sampai Bab 16.

| Catatan | Keputusan | Status |
|---|---|---|
| ADR-CH15-001 | Forwarding ke EX, WB ke ID, satu stall untuk load-use | Accepted |
| ADR-CH15-002 | Byte store diberikan ke load berikutnya | Accepted |

## 15.3 From Technical Specification to the Chapter 15 HDS-DH Family

### 15.3.3 Hardware Design Specification: HDS-DH-001-050

| Kelompok | Aturan | HDS-DH |
|---|---|---|
| Ketergantungan | Hanya register yang benar-benar dibaca yang dihitung; x0 dan slot kosong bukan produsen; penulis lebih tua yang termuda yang dihitung | 001 sampai 010 |
| Ketersediaan | Hasil perhitungan tersedia setelah EX, nilai load setelah MEM | 011 sampai 020 |
| Pemilihan dan stall | EX/MEM sebelum MEM/WB; menunggu bila nilai belum tersedia | 021 sampai 030 |
| Kasus khusus | x0, beberapa penulis, rantai, alamat store dan data store, reset | 031 sampai 040 |
| Bukti | Dua model, pengujian batas dan acak, cacat | 041 sampai 050 |

Semua 50 kebutuhan beserta pengujian dan assertion: requirements/hds/HDS-CH15.md. Temuan: nomor pada tabel buku bergeser seperti di Bab 14, sehingga dipakai urutan kalimat.

## 15.4 Selected HDS Architecture Realization View - HDS-DH-026

### 15.4.1 Forwarding Architecture for EX Operands

| Pilihan | Sumber operand |
|---|---|
| 10 | EX/MEM: hasil instruksi tepat sebelumnya |
| 01 | MEM/WB: hasil instruksi sebelum itu, atau nilai load |
| 00 | ID/EX: nilai yang dibaca di ID |

### 15.4.2 Load-Use Hazard: When Forwarding Is Too Early

lw x5, 0(x10), lalu addi x6, x5, 1, lalu add x7, x5, x6.

{{csv evidence/CH15/nb15_004_stall.csv}}

Pada siklus 3 nilai dari lw belum ada. addi menunggu satu siklus di ID dan EX mendapat slot kosong.

![GTKWave: stall = 1 selama satu siklus, lalu nilai load datang dari MEM/WB](evidence/CH15/captures/gtkwave_load_use.png)

### 15.4.3 Store Address and Store Data Are Separate Dependency Problems

Store memiliki dua sumber: rs1 membentuk alamat dan rs2 adalah data. Masing-masing diteruskan secara terpisah.

## 15.5 x0, Unused Source Fields, and False Hazards

x0 selalu 0, sehingga instruksi yang menulis x0 bukan produsen. addi x6, x2, 4 berisi angka 4 pada posisi rs2, tetapi tidak membaca x4. Kedua kasus tidak memerlukan stall maupun forwarding.

### 15.5.1 Youngest-Producer Priority: Why "Nearest Mux" Is Not the Rule

Dua instruksi menulis x5, instruksi ketiga membacanya: addi x5, x0, 1; addi x5, x0, 2; add x6, x5, x0. Kedua nilai ada di pipeline pada siklus 5. Nilai yang lebih muda, yaitu 2 di EX/MEM, adalah yang benar.

### 15.5.3 Independent Availability and Schedule Model

Hasil berasal dari step model Bab 11 yang tidak mengenal forwarding. Model kedua hanya mengenal nomor instruksi, kelas, dan register. Model ini memprediksi stage, stall, dan sumber.

## 15.7 From Meaning to Evidence - One Complete Trace: RAW Forwarding

| Siklus | add x5, x2, x3 | sub x6, x5, x4 | Nilai |
|---|---|---|---|
| 1 | IF | - | |
| 2 | ID | IF | x2 = 10, x3 = 7 |
| 3 | EX | ID | 10 + 7 = 17; sub masih membaca x5 lama = 100 |
| 4 | MEM | EX | pilihan = 10: 17 datang dari EX/MEM, 17 - 3 = 14 |
| 5 | WB | MEM | x5 = 17 ditulis |
| 6 | - | WB | x6 = 14 ditulis |

![GTKWave: fa = 2 pada siklus saat sub berada di EX](evidence/CH15/captures/gtkwave_golden.png)

### 15.7.1 Verification Architecture: Meaning, Availability, and DUT

| Pemeriksaan | Pertanyaan |
|---|---|
| Schedule | Apakah instruksi yang benar ada di setiap stage? |
| Source | Apakah stall dan sumber yang dipilih benar? |
| Bundle | Apakah operand dan field milik instruksi ini? |
| Invariant | Apakah slot kosong tetap tanpa efek? |
| Architecture | Apakah commit, register, dan memori benar? |

### 15.7.2 Directed Verification Matrix

{{csv evidence/CH15/results.csv|exercise,check,result|exercise=RTL15-005*}}

**Result: PASS.** 484 program menggabungkan 11 produsen, 11 pembaca, dan 4 jarak. 550 program acak hanya memakai sedikit register, sehingga sebagian besar instruksi saling bergantung. Semua program lama Bab 11 dan 14 dijalankan lagi tanpa slot kosong untuk data.

### 15.7.3 Assertions for Data-Hazard Invariants

Assertion aktif pada semua run Verilator: sumber yang sah, produsen termuda, penahanan, satu slot kosong, satu siklus stall, tidak ada instruksi yang hilang atau ganda.

## 15.8 Coverage: Exercise Dependency Distance, Source, and Stall Cause

{{csv evidence/CH15/hazard_coverage.csv}}

### 15.8.1 Intentional Defect Campaign

{{csv evidence/CH15/defects.csv|exercise,defect,with_defect,repaired,verdict}}

### 15.8.2 First-Divergence Debugging for Dependency Failures

Perbedaan pertama dari sebelas cacat diprediksi sebelum run pertama. Kesebelasnya benar di semua pemeriksa. Temuan: 484 program pada matriks tidak menunjukkan cacat 2, karena tidak pernah memiliki dua penulis untuk satu register. Diperlukan program lain untuk itu.

{{csv evidence/CH15/checker_matrix.csv|no,defect,first_difference,prediction}}

Cacat 7 memberi hasil yang benar tetapi satu stall yang tidak perlu. Hanya pemeriksaan source dan schedule yang melihatnya.

## 15.9 Performance Meaning: Stalls Are Correctness Mechanisms with a Cost

Siklus clock untuk program yang sama. Bab 14 memerlukan slot kosong untuk setiap ketergantungan.

{{csv evidence/CH15/performance.csv}}

Seberapa sering setiap sumber dipakai?

{{csv evidence/CH15/dependencies.csv}}

Jumlah siklus saja tidak menunjukkan kecepatan, karena periode clock tidak diukur.

### 15.9.2 Integration Delta from Chapter 14

Sintesis: tanpa latch, 9.120 cell sebelum pemetaan teknologi (Bab 14: 6.885). Angka ini bukan luas area.

## 15.10 Tool and Reproducibility Record

Revisi, perintah, seed 20270101, dan versi alat: evidence/CH15/regression.log. Program: evidence/CH15/programs.

### 15.10.1 Exercise Tracks

#### NB15-001: Producer/Consumer Dependency Explorer

{{csv evidence/CH15/nb15_001_dependencies.csv}}

Load x4 yang diikuti addi x6, x2, 4 tidak ada di tabel: angka 4 adalah immediate, bukan register.

#### NB15-002: Availability and Forwarding Schedule Model

**Result: PASS.** Tabelnya ada di 15.2.1. Sumbernya sama untuk semua 11 pembaca. Hanya kelas produsen dan jaraknya yang menentukan.

#### NB15-003: Youngest-Producer Priority Search

![Screenshot: NB15-003](evidence/CH15/captures/nb15_003.png)

Diperlukan sedikitnya tiga instruksi untuk melihat prioritas yang salah: dua penulis dan satu pembaca.

#### NB15-004: Stall/Bubble Token Accounting

![Screenshot: NB15-004](evidence/CH15/captures/nb15_004.png)

Satu stall memberi satu slot kosong dan satu siklus tambahan. Tidak ada instruksi yang hilang atau ganda.

#### HDS15-001: Reconstruct HDS-DH-026 from Meaning to Evidence

HDS-DH-026: instruksi lebih tua yang sah dan termuda dengan nilai yang tersedia memberi operand. Bila belum tersedia, pembaca menunggu.

![Tampilan arsitektur HDS-DH-026 untuk add x5 dan sub x6](evidence/CH15/captures/hds_dh_026.png)

{{csv evidence/CH15/hds_dh_026.csv}}

![Screenshot: HDS15-001](evidence/CH15/captures/hds15_001.png)

ALU benar pada kedua kasus. Kesalahan pertama adalah pemilihan operand. Semua langkah: CH15/selected_hds/HDS-DH-026.md.

#### RTL15-001: Source-Use-Aware Comparator

**Result: PASS.** Semua 16.384 kombinasi komparator dan semua 128 opcode.

Cacat yang disengaja: 15.8.1. Akar masalah cacat pertama: pemeriksaan rd bukan 0 hilang. Perbaikan: x0 tidak pernah menjadi produsen.

![rs = rd = 0: match (m) bernilai 1, seharusnya (em) 0](evidence/CH15/waves/RTL15-001_defect1.png)

#### RTL15-002: Dual-Stage Forwarding Priority Unit

**Result: PASS.** 10.240 kasus: semua kombinasi valid, permitted, write, dan ready dari kedua instruksi yang lebih tua.

Cacat yang disengaja: 15.8.1. Akar masalah cacat pertama: MEM/WB diperiksa sebelum EX/MEM. Perbaikan: produsen yang lebih muda diperiksa lebih dahulu.

![Kedua produsen cocok: pilihan (sb) bernilai 1, seharusnya (eb) 2](evidence/CH15/waves/RTL15-002_defect1.png)

#### RTL15-003: Load-Use Stall and Bubble Controller

**Result: PASS.** 4.000 kasus dengan semua flag.

Cacat yang disengaja: 15.8.1. Akar masalah cacat pertama: permintaan stall selalu 0. Perbaikan: bandingkan load di EX dengan sumber di ID.

![Load dibaca oleh instruksi berikutnya: output (o) bernilai 7, seharusnya (e) 8](evidence/CH15/waves/RTL15-003_defect1.png)

#### RTL15-004: Store Address and Store-Data Forwarding

**Result: PASS.** 4.000 kasus untuk byte, lalu 185 program dengan semua ukuran store, ukuran load, dan posisi byte.

Cacat yang disengaja: 15.8.1. Akar masalah cacat pertama: load mengambil word dari memori saat store masih ditulis. Perbaikan: ambil byte yang ditulis dari store.

![Load langsung setelah store: word (q) berbeda dari word yang diharapkan (e)](evidence/CH15/waves/RTL15-004_defect1.png)

#### RTL15-005: Integrated Hazard-Capable Five-Stage Core

**Result: PASS.** 38.537 commit, 63.580 siklus, dan 656 stall sama dengan model. Tidak ada perbedaan.

Cacat yang disengaja: 15.8.1. Akar masalah cacat pertama: unit branch mendapat nilai dari ID/EX, bukan dari mux. Perbaikan: semua pengguna di EX mengambil nilai setelah mux.

![Branch memakai x5 lama dan mengambil PC berikutnya yang salah](evidence/CH15/waves/RTL15-005_defect1.png)

#### ISA15-001: Back-to-Back ALU Dependency

Tabel menunjukkan kelima program: asal setiap operand, hasil, dan siklus commit. Semua nilai ditulis dengan tangan sebelum run. "-" berarti register file atau tidak dibaca. Disassembly: evidence/CH15/isa15_disassembly.txt.

{{csv evidence/CH15/isa15_sources.csv}}

ISA15-001: tiga ketergantungan berturut-turut tidak memerlukan stall.

#### ISA15-002: Two Producers, One Destination

Dua instruksi menulis x5. Pembaca mendapat 3 dari yang lebih muda, bukan 1.

#### ISA15-003: Load-Use Dependency

Satu stall. Nilai load kemudian datang dari MEM/WB. Jadwal: 15.4.2.

#### ISA15-004: Dependent Store

Kolom untuk store: alamat word, strobe, data tulis. lw x7 membaca word 84 saat sb masih ditulis, sehingga byte 2 berasal dari store.

#### ISA15-005: Data-Correct Branch Operand, Control Hazard Deferred

Kedua branch mendapat x5 baru = 0. Dengan nilai lama 100, kedua keputusan akan salah. Instruksi setelah branch yang diambil masih menjadi masalah Bab 16:

{{csv evidence/CH15/outside_profile.csv}}

## 15.11 Functional Evidence Package

| Yang diminta | Lokasi |
|---|---|
| HDS, interface | requirements/hds/HDS-CH15.md, requirements/interfaces/CH15_interfaces.md |
| HDS terpilih dan golden trace | CH15/selected_hds/HDS-DH-026.md |
| Dua model | CH11/model/step_model.py, CH15/model/availability.py |
| RTL, testbench, assertion | CH15/rtl, CH15/tb, CH15/sva |
| Program | CH15/model/programs15.py, evidence/CH15/programs |
| Trace, coverage, cacat | evidence/CH15, 15.8, 15.8.1 |

### 15.11.2 Capability Delta

| Sebelum | Sesudah |
|---|---|
| Instruksi yang bergantung memerlukan sampai 3 slot kosong | Tanpa slot kosong; hanya satu stall bila load langsung dibaca |

### 15.11.3 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 4 of 13 Yes, 9 Not yet (CH15/confidence_check.md).

## 15.12 Chapter 15 Readiness Gate

| Kebutuhan | Status |
|---|---|
| HDS-DH-001 sampai 050 terhubung ke pengujian, HDS-PL-037 diselesaikan | PASS |
| HDS-DH-026 dan golden trace | PASS |
| Penggunaan sumber, x0, produsen termuda, EX/MEM, MEM/WB | PASS |
| Stall load-use, penahanan, slot kosong, alamat dan data store | PASS |
| Kedua model, assertion, coverage, cacat, regresi Bab 14 | PASS |
| Batas Bab 16 tertulis | PASS |
| Penjelasan oleh peserta, review oleh orang kedua | OPEN |

### 15.12.1 Bridge to Chapter 16: Correct Data Can Still Belong to the Wrong Path

Nilai suatu instruksi dapat benar walaupun instruksi itu seharusnya tidak berjalan sama sekali. Bab 16 menghapus instruksi seperti itu.
