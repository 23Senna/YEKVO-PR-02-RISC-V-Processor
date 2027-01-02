# Chapter 14: Five-Stage Pipeline (PR-D3.14)

## 14.1 Opening Engineering Question: Can Instructions Overlap Without Changing Meaning?

### 14.1.3 BIBC Step 4: Signature - Occupancy Overlap with Ordered Commit

Diprediksi dan di-commit sebelum pengujian.  Tiga instruksi yang tidak saling bergantung.

| Siklus | IF | ID | EX | MEM | WB |
|---|---|---|---|---|---|
| 1 | I0 | - | - | - | - |
| 2 | I1 | I0 | - | - | - |
| 3 | I2 | I1 | I0 | - | - |
| 4 | - | I2 | I1 | I0 | - |
| 5 | - | - | I2 | I1 | I0 |
| 6 | - | - | - | I2 | I1 |
| 7 | - | - | - | - | I2 |

Pekerjaan saling tumpang tindih, tetapi commit tetap berurutan: siklus 5, 6, dan 7.

## 14.2 BIBC Step 6: Representation - From Sequential Phases to a Space-Time Diagram

### 14.2.1 BIBC Step 7: Name the Five Responsibilities

| Stage | Pekerjaan |
|---|---|
| IF | Membaca instruksi pada PC |
| ID | Mendekode, membuat immediate, membaca register |
| EX | Menghitung hasil, alamat, dan PC berikutnya |
| MEM | Membaca memori untuk load, menyiapkan store, membuat status akhir |
| WB | Commit: menulis register atau memori |

### 14.2.3 What Changes and What Does Not

| Sama dengan Bab 11 dan 13 | Berbeda |
|---|---|
| Hasil setiap instruksi, aturan status, aturan memori, blok Bab 4 sampai 11 | Sampai lima instruksi pada waktu yang sama, empat register pipeline, port baca dan port tulis memori data yang terpisah |

### 14.2.4 The Chapter 14 Hazard-Free Acceptance Profile

Pipeline ini belum dapat menangani ketergantungan. Lingkungan pengujian menjaga jarak berikut dengan memberi slot kosong.

| Kasus | Jarak terkecil dalam slot fetch | Diselesaikan di |
|---|---|---|
| Register ditulis, lalu dibaca | 4 | Bab 15 |
| Store, lalu load dari word yang sama | 2 | Bab 15 |
| Setelah branch yang diambil, jump, atau instruksi yang tidak ditangani | 5 | Bab 16 |

## 14.3 Pipeline Registers as Controlled Interfaces

### 14.3.1 Current Chapter 14 Five-Stage Architecture

![Diagram stage. Kotak tebal adalah bagian baru.](evidence/CH14/captures/logic_diagram.png)

| Batas | Isi | Bit |
|---|---|---|
| IF/ID | valid, PC, instruksi | 65 |
| ID/EX | operand, immediate, rd, kontrol, status | 193 |
| EX/MEM | hasil, data store, PC berikutnya, rd, kontrol, status | 179 |
| MEM/WB | nilai akhir, rd, store yang disiapkan, PC berikutnya, status akhir | 209 |
| Jumlah | | 646 |

Ini perkiraan awal state tambahan. PC dan instruksi ada di setiap batas. Semua field dan penggunanya: requirements/interfaces/CH14_interfaces.md.

| Catatan | Keputusan | Status |
|---|---|---|
| ADR-CH14-001 | Profil bebas hazard dengan slot kosong dari luar; PC berikutnya yang lain ditulis saat commit | Accepted |
| ADR-CH14-002 | Load di MEM, store di WB, memori data dengan port baca dan port tulis | Accepted |

## 14.4 The MEM Stage: Memory Behavior with Token Ownership

Load membaca di MEM. Store hanya disiapkan di MEM dan ditulis di WB. Keduanya dapat terjadi pada siklus yang sama, sehingga satu port memori tidak cukup.

### 14.4.3 Latency, Initiation Interval, Throughput, and CPI

{{csv evidence/CH14/nb14_001_cycles.csv}}

Setiap instruksi tetap memerlukan 5 siklus (latensi). Pada keadaan tetap, satu instruksi commit per siklus (throughput).

### 14.4.4 Reset and Pipeline Validity

**Result: PASS.** Reset diberikan di tengah siklus dengan 0 sampai 4 instruksi setelah IF. Semua stage menjadi kosong, tidak ada instruksi lama yang commit, dan commit baru pertama muncul pada siklus 5.

## 14.5 Illegal, Deferred, and Misaligned Tokens in a Pipeline

Status berjalan bersama instruksinya dan dipakai di WB. Di sana instruksi memberi statusnya, tidak menulis apa pun, dan PC kembali ke alamat instruksi itu.

### 14.5.3 Four HDS-to-IP Mapping Patterns

| Pola | Contoh di proyek ini |
|---|---|
| Satu HDS, satu blok | HDS-PL-016: register pipeline |
| Satu HDS, beberapa blok | HDS-PL-026: decoder, register pipeline, ALU, unit load, gerbang commit, register file |
| Beberapa HDS, satu blok | HDS-PL-005, 006, 008, dan 025: gerbang commit |
| HDS untuk seluruh core | HDS-PL-031: reset |

## 14.6 Hardware Design Specification: HDS-PL-001-050

| Kelompok | Aturan | HDS-PL |
|---|---|---|
| Arsitektur dan urutan | Hasil sama, commit berurutan | 001 sampai 010 |
| Batas stage | Semua field satu instruksi berpindah bersama; slot kosong memiliki valid = 0 | 011 sampai 020 |
| Stage dan commit | Hanya WB yang mengubah register dan memori | 021 sampai 030 |
| Reset, status, batasan | Reset mengosongkan pipeline; hazard termasuk Bab 15 dan 16 | 031 sampai 040 |
| Bukti | Dua model, pengujian batas dan acak, cacat | 041 sampai 050 |

Semua 50 kebutuhan beserta pengujian dan assertion: requirements/hds/HDS-CH14.md. Temuan: sebagian nomor pada tabel buku bergeser, sehingga diberi nomor sesuai urutan kalimat.

### 14.6.1 Selected HDS Architecture Realization View - HDS-PL-026

HDS-PL-026: nomor register dan data pada suatu penulisan berasal dari instruksi commit yang sama.

| Pemilik | Bagian |
|---|---|
| Identitas | Decoder, rd di ID/EX, EX/MEM, dan MEM/WB |
| Nilai | ALU, unit load, nilai di EX/MEM dan MEM/WB |
| Wewenang | valid, status, gerbang commit |
| State | Register file |

### 14.6.3 Independent Architectural Model: Keep ISA Meaning Sequential

Model arsitektur adalah step model Bab 11. Model ini menjalankan satu instruksi setiap kali dan tidak mengenal siklus.

### 14.6.4 Independent Cycle-Schedule Model: Predict Occupancy Separately

Model jadwal hanya memindahkan nomor instruksi dari stage ke stage. Model ini tidak mengenal nilai.

## 14.7 Bounded RTL: A Generic Pipeline Register

### 14.7.4 From Meaning to Evidence - One Complete Trace: ADDI x5,x2,7

addi x5, x2, 7 pada PC 1000, dengan x2 = 10.

| Siklus | Stage | Nilai |
|---|---|---|
| 1 | IF | PC = 1000, word = 00710293 |
| 2 | ID | rd = 5, x2 = 10, immediate = 7 |
| 3 | EX | 10 + 7 = 17, rd = 5 |
| 4 | MEM | data = 17, rd = 5, status supported |
| 5 | WB | valid = 1, x5 = 17 (heksadesimal 11) |

![GTKWave: x5, x9, dan x12 ditulis pada tiga siklus berturut-turut](evidence/CH14/captures/gtkwave_golden.png)

## 14.8 Verification Architecture: Architectural Oracle + Schedule Oracle + DUT

Empat pemeriksaan terpisah berjalan pada setiap pengujian program.

| Pemeriksaan | Pertanyaan |
|---|---|
| Schedule | Apakah stage yang benar terisi atau kosong pada siklus ini? |
| Bundle | Apakah semua field stage milik instruksi yang diharapkan? |
| Invariant | Apakah slot kosong tetap tanpa efek? |
| Architecture | Apakah commit, register, dan memori sama dengan step model? |

### 14.8.2 Boundary Verification: Fill, Drain, Bubble, Reset, and Status

{{csv evidence/CH14/results.csv|exercise,check,result|exercise=RTL14-005*}}

Testbench memberi instruksi legal pada input memori di setiap slot kosong, sehingga pemeriksaan valid yang hilang akan terlihat.

### 14.8.3 Random and Model-Based Hazard-Free Program Comparison

**Result: PASS.** 200 program acak tanpa slot kosong (6.034 instruksi), 100 dengan slot kosong acak (2.843), dan 400 program Bab 11 (12.562). Bersama semua program lain: 21.905 commit sama dengan step model dan 41.568 siklus sama dengan model jadwal, 0 perbedaan.

### 14.8.4 Assertions: Protect the Pipeline Contract Every Cycle

**Result: PASS.** Assertion aktif pada semua run Verilator CH14. Tiga di antaranya menjelaskan batas jarak pada 14.2.4. Ketiganya dimatikan hanya untuk program ISA14-004 dan ISA14-005.

Setelah run pertama, salah satunya diperbaiki: instruksi illegal dihitung sebagai pembaca, padahal instruksi itu tidak membaca apa pun.

## 14.9 Coverage: Did We Exercise the Pipeline Space?

{{csv evidence/CH14/core_coverage.csv}}

### 14.9.1 Intentional Defect Campaign

{{csv evidence/CH14/defects.csv|exercise,defect,with_defect,repaired,verdict}}

### 14.9.4 What Chapter 14 May and May Not Claim About Performance

Program yang sama pada tiga core, dalam siklus clock. Semua commit sama.

{{csv evidence/CH14/three_cores.csv}}

Pipeline memerlukan lebih sedikit siklus daripada core multi-cycle bila instruksinya independen. Program C memiliki banyak jump dan memerlukan slot kosong paling banyak. Jumlah siklus saja tidak menunjukkan kecepatan, karena periode clock tidak diukur.

## 14.10 Production Relevance - UtilityCore-RV32 / UtilitySoC-RV32

### 14.10.2 Integration Delta from Chapter 13

Sintesis: tanpa latch, 6.885 cell sebelum pemetaan teknologi. Angka ini bukan luas area.

## 14.11 Exercise Tracks

#### NB14-001: Pipeline Space-Time Explorer

**Result: PASS.** Siklus = jumlah instruksi + 4, bila tidak ada slot kosong. Tabelnya ada di 14.4.3.

![Screenshot: NB14-001](evidence/CH14/captures/nb14_001.png)

Slot kosong mengubah jarak antar-commit, bukan urutan dan bukan maknanya.

#### NB14-002: Architectural Trace versus Cycle Trace

**Result: PASS.** Sepuluh instruksi: 10 langkah arsitektur, 14 siklus clock.

{{csv evidence/CH14/nb14_002_traces.csv}}

Pada siklus 7 ada lima instruksi di dalam pipeline, tetapi hanya tiga yang pertama sudah mencapai WB.

#### NB14-003: Hazard-Free Program Generator

**Result: PASS.** 1.000 program hasil generator tidak memiliki pelanggaran. Lima program dengan pelanggaran ditolak.

{{csv evidence/CH14/profile_rejections.csv}}

![Screenshot: NB14-003](evidence/CH14/captures/nb14_003.png)

#### NB14-004: Pipeline Mutation Signature Search

**Result: PASS.** Perbedaan pertama dari sepuluh cacat diprediksi sebelum run pertama. Pemeriksa pertama, program, siklus, dan field benar untuk kesepuluhnya.

{{csv evidence/CH14/checker_matrix.csv|no,defect,first_difference,prediction}}

Dua prediksi tidak lengkap. Cacat 5: catatan commit tetap benar, tetapi perbandingan register melihat bahwa slot kosong mengubah x31. Cacat 8: target yang salah juga membuat alamat fetch berikutnya salah.

Pemeriksaan commit melihat semua sepuluh cacat, tetapi pemeriksaan lain melihat cacat 2, 4, 5, dan 11 lebih awal dan menunjukkan stage tempat kesalahan dimulai.

#### HDS14-001: Reconstruct HDS-PL-026 from Meaning to Evidence

![Tampilan arsitektur HDS-PL-026 untuk addi x5, x2, 7](evidence/CH14/captures/hds_pl_026.png)

{{csv evidence/CH14/hds_pl_026.csv}}

Temuan: untuk cacat ini buku memberi x12 di Bab 14 dan x9 di Appendix D. Hasilnya bergantung pada sumber nomor yang salah: register ID/EX berisi 9 dan decoder berisi 12. Keduanya diuji. Nilai 17 tetap benar pada keduanya. Semua langkah: CH14/selected_hds/HDS-PL-026.md.

![Screenshot: HDS14-001](evidence/CH14/captures/hds14_001.png)

#### RTL14-001: Valid-Payload Pipeline Register

**Result: PASS.** 3.000 siklus acak dibandingkan dengan referensi.

Cacat yang disengaja: 14.9.1. Akar masalah cacat pertama: valid terisi tanpa memeriksa enable, sehingga valid dan payload terpisah. Perbaikan: satu enable untuk keduanya.

![valid (vo) berubah saat en = 0; payload (po) tidak](evidence/CH14/waves/RTL14-001_defect1.png)

![GTKWave: en = 0 mempertahankan valid dan payload bersama-sama](evidence/CH14/captures/gtkwave_register.png)

#### RTL14-002: IF/ID and ID/EX Bundle Boundaries

**Result: PASS.** 2.000 siklus dengan instruksi bersebelahan yang field-nya selalu berbeda.

Cacat yang disengaja: 14.9.1. Akar masalah cacat pertama: PC pada ID/EX berasal dari input IF/ID, bukan dari output-nya. Perbaikan: semua field berasal dari IF/ID. Kegunaan setiap field dan catatan peninjauan: requirements/interfaces/CH14_interfaces.md.

![ID/EX berisi instruksi 1 dengan PC milik instruksi 4](evidence/CH14/waves/RTL14-002_defect1.png)

#### RTL14-003: EX/MEM and MEM/WB Boundaries

**Result: PASS.** 2.000 siklus yang sama untuk EX/MEM dan MEM/WB.

Cacat yang disengaja: 14.9.1. Akar masalah cacat pertama: rd pada MEM/WB berasal dari instruksi di belakangnya. Datanya tetap benar, tetapi masuk ke register yang salah. Perbaikan: rd berasal dari EX/MEM.

![MEM/WB berisi instruksi 1 dengan rd milik instruksi 4](evidence/CH14/waves/RTL14-003_defect1.png)

#### RTL14-004: Controlled WB/COMMIT Gate

**Result: PASS.** Semua 4.096 kombinasi. Hanya instruksi valid tanpa status kesalahan yang boleh menulis.

Cacat yang disengaja: 14.9.1. Akar masalah cacat pertama: penulisan register tidak memeriksa valid. Perbaikan: valid menjadi bagian dari setiap write enable.

![Slot kosong menulis: output (o) bernilai 2, seharusnya (e) 0](evidence/CH14/waves/RTL14-004_defect1.png)

#### RTL14-005: Integrated Hazard-Free Five-Stage Slice

**Result: PASS.** Instruksi tunggal, aliran pendek, semua program Bab 11, dan program acak sampai 49 instruksi. Hasil: 14.8.2, 14.8.3, dan 14.9. Tidak termasuk: forwarding, stall, flush, memori dengan wait state.

Cacat yang disengaja: 14.9.1. Akar masalah cacat pertama: data store pada EX/MEM berasal dari instruksi di belakangnya. Perbaikan: data itu berasal dari ID/EX.

![Siklus 4, MEM: data store bernilai 5, seharusnya 7](evidence/CH14/waves/RTL14-005_defect1.png)

#### ISA14-001: Independent Arithmetic Stream

**Result: PASS.** x20 = 64, x21 = 7, x22 = 80000000, x23 = 12345678, x24 = 0F0F00FF. Disassembly semua program ISA14: evidence/CH14/isa14_disassembly.txt.

| Word | Instruksi | Hasil | Siklus commit |
|---|---|---|---|
| 00B00093 | addi x1, x0, 11 | 0000000B | 5 |
| 015A0133 | add x2, x20, x21 | 0000006B | 6 |
| 417B01B3 | sub x3, x22, x23 | 6DCBA988 | 7 |
| FFFC4213 | xori x4, x24, -1 | F0F0FF00 | 8 |
| 004A1293 | slli x5, x20, 4 | 00000640 | 9 |
| 016AB333 | sltu x6, x21, x22 | 00000001 | 10 |
| 123453B7 | lui x7, 0x12345 | 12345000 | 11 |
| 018BF433 | and x8, x23, x24 | 02040078 | 12 |
| 018A64B3 | or x9, x20, x24 | 0F0F00FF | 13 |
| 00001517 | auipc x10, 0x1 | 00001024 | 14 |

![GTKWave: satu commit per siklus setelah pipeline penuh](evidence/CH14/captures/gtkwave_arithmetic.png)

#### ISA14-002: Independent Load and ALU Stream

**Result: PASS.** x10 = 80, word memori 80 = 80FF7F01, word 84 = 9ABC80DE.

| Word | Instruksi | Alamat | Hasil | Siklus commit |
|---|---|---|---|---|
| 00052083 | lw x1, 0(x10) | 80 | 80FF7F01 | 5 |
| 001A0113 | addi x2, x20, 1 | - | 00000065 | 6 |
| 00550183 | lb x3, 5(x10) | 85 | FFFFFF80 | 7 |
| 015A4233 | xor x4, x20, x21 | - | 00000063 | 8 |
| 00655283 | lhu x5, 6(x10) | 86 | 00009ABC | 9 |
| 01408333 | add x6, x1, x20 | - | 80FF7F65 | 10 |
| 415183B3 | sub x7, x3, x21 | - | FFFFFF79 | 11 |
| 00052003 | lw x0, 0(x10) | 80 | tidak menulis | 12 |
| 01428433 | add x8, x5, x20 | - | 00009B20 | 13 |

Register hasil load dibaca 5, 4, dan 4 instruksi kemudian, sehingga jarak 4 terpenuhi.

#### ISA14-003: Independent Store Stream

**Result: PASS.** x10 = 80, x11 = A1B2C3D4, x12 = 11223344, x13 = 55667788, x14 = 99AABBCC.

| Word | Instruksi | Alamat word | Strobe | Data tulis | Siklus commit |
|---|---|---|---|---|---|
| 00B50023 | sb x11, 0(x10) | 80 | 0001 | 000000D4 | 5 |
| 00C500A3 | sb x12, 1(x10) | 80 | 0010 | 00004400 | 6 |
| 00D50323 | sb x13, 6(x10) | 84 | 0100 | 00880000 | 7 |
| 00E51423 | sh x14, 8(x10) | 88 | 0011 | 0000BBCC | 8 |
| 00B51723 | sh x11, 14(x10) | 8C | 1100 | C3D40000 | 9 |
| 00C52823 | sw x12, 16(x10) | 90 | 1111 | 11223344 | 10 |
| FED52E23 | sw x13, -4(x10) | 7C | 1111 | 55667788 | 11 |

Cacat yang disengaja: 14.9.1.

#### ISA14-004: Profile Violation - Deliberate RAW Dependency

**Result: PASS.** Pemeriksa menolak program sebelum simulasi. Simulasi hanya untuk diagnosis.

{{csv evidence/CH14/outside_profile.csv}}

add x4, x3, x3 membaca x3 di ID saat add x3, x1, x2 masih di EX, sehingga mendapat nilai lama. Ini batas yang diketahui, bukan cacat. Bab 15 menyelesaikannya.

![GTKWave: x3 = F pada siklus 5, tetapi x4 = 66 pada siklus 6](evidence/CH14/captures/gtkwave_raw.png)

#### ISA14-005: Profile Violation - Taken Branch with Younger Tokens

**Result: PASS.** beq x2, x2, +24 pada alamat 0 diambil. Targetnya 18.

| Siklus | IF | ID | EX | MEM | WB |
|---|---|---|---|---|---|
| 5 | 10 | 0C | 08 | 04 | 00 (branch) |
| 6 | 18 (target) | 10 | 0C | 08 | 04 |

Instruksi 04, 08, 0C, dan 10 berada di jalur yang salah dan tetap commit. Bab 16 harus menghapusnya.

### 14.11.3 Functional Evidence Package

| Yang diminta | Lokasi |
|---|---|
| Arsitektur, HDS, interface | requirements/hds/HDS-CH14.md, requirements/interfaces/CH14_interfaces.md |
| HDS terpilih dan golden trace | CH14/selected_hds/HDS-PL-026.md |
| Dua model | CH11/model/step_model.py, CH14/model/pipe_schedule.py |
| RTL, testbench, assertion | CH14/rtl, CH14/tb, CH14/sva |
| Program | CH14/model/programs14.py, evidence/CH14/programs |
| Trace stage dan commit | evidence/CH14, file stages_* dan trace_* |
| Coverage, cacat | 14.9, 14.9.1 |

## 14.12 Capability Delta

### 14.12.1 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 7 of 17 Yes, 10 Not yet (CH14/confidence_check.md).

### 14.12.2 Chapter 14 Readiness Gate

| Kebutuhan | Status |
|---|---|
| HDS-PL-001 sampai 050 terhubung ke pengujian | PASS |
| HDS-PL-026 dari makna sampai bukti | PASS |
| Commit sama dengan model arsitektur | PASS |
| Stage sama dengan model jadwal | PASS |
| Reset, pengisian, pengosongan, status, assertion, coverage, cacat | PASS |
| Batas Bab 15 dan 16 tertulis | PASS |
| Penjelasan oleh peserta, review oleh orang kedua | OPEN |

Pipeline ini belum menangani semua hazard, belum dipilih sebagai core produk, dan belum memiliki hasil timing.
