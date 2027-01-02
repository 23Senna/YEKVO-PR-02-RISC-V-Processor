# Chapter 17: From Verified Blocks to a Complete Processor Core (PR-D4.17)

## 17.1 Opening Engineering Question: We Have Verified Blocks - Do We Have a Processor?

Setiap blok lulus pengujiannya sendiri. Itu belum membuktikan prosesornya benar. Satu kabel dari stage yang salah sudah cukup untuk merusaknya.

### 17.1.1 BIBC Step 1: Need - One Executable Machine, Not a Folder of Modules

Yang dibutuhkan: satu core yang menjalankan program dari reset sampai store terakhir, tanpa bantuan testbench.

### 17.1.2 BIBC Steps 2-3: Put Every Block on the Table Before Drawing Wires

{{csv CH17/docs/inventory.csv|responsibility,owner,kind,boundary}}

Tabel lengkap dengan input, output, dan kebutuhan turunan: CH17/docs/inventory.csv. Tidak ada tanggung jawab tanpa pemilik.

### 17.1.3 BIBC Step 4: Signature - An Ordered Architectural Commit Trace

Diprediksi dan di-commit sebelum pengujian. Program golden, register dan memori dimulai dari 0.

{{csv evidence/CH17/isa17_001_commits.csv|commit,pc,instruction,effect}}

### 17.1.4 BIBC Steps 5-7: Connect Contracts Before Signals

Kontrak setiap sambungan ditulis lebih dahulu, baru kabelnya digambar. Dua port dengan nama sama belum merupakan kontrak.

## 17.2 Four Views Before One Full Processor Schematic

Semua tampilan dibuat dari matriks sambungan. Nomor pada garis adalah baris di matriks. Garis penuh = data, tebal = perpindahan state, putus-putus = kontrol, titik-titik = status.

### 17.2.1 View 1 - Processor Datapath

![Tampilan datapath](evidence/CH17/captures/view_datapath.png)

### 17.2.2 View 2 - Pipeline State and Token Movement

![Tampilan state pipeline](evidence/CH17/captures/view_state.png)

### 17.2.3 View 3 - Control Overlay: Decode, Hazard, Stall, Redirect, and Kill

![Tampilan kontrol](evidence/CH17/captures/view_control.png)

### 17.2.4 View 4 - Commit and Architectural Authority

![Tampilan commit dan wewenang](evidence/CH17/captures/view_authority.png)

## 17.3 The Interface Connection Matrix - The Most Important Integration Artifact

{{csv CH17/docs/connection_matrix.csv|id,producer,meaning,consumer,class}}

42 baris dengan 115 kabel. Waktu, syarat, dan prediksi kegagalan setiap baris: CH17/docs/connection_matrix.csv.

### 17.3.1 Classify Every Connection: Data, Control, Status/Authority, State Transfer, Observation

| Kelas | Pertanyaan | Contoh |
|---|---|---|
| DATA | Nilai yang mana? | C18 |
| CONTROL | Pilihan yang mana? | C17 |
| STATUS | Apakah diizinkan? | C34 |
| STATE | Apa yang disimpan pada tepi clock? | C20 |
| OBSERVATION | Apa yang dilihat pengujian? | C39 |

### 17.3.4 Hardware Design Specification: HDS-PI-001-050

| Kelompok | HDS-PI |
|---|---|
| Makna dan pemilik sambungan | 001 sampai 010 |
| State, reset, perpindahan | 011 sampai 020 |
| Instruksi yang sama untuk data, kontrol, dan izin | 021 sampai 030 |
| Memori, commit, observasi, batas | 031 sampai 040 |
| Bukti | 041 sampai 050 |

Semua 50 kebutuhan beserta pengujian dan assertion: requirements/hds/HDS-CH17.md. Nomor di buku tercetak bergeser, sehingga dipakai urutan kalimat.

## 17.4 Selected HDS Architecture Realization - HDS-PI-026

HDS-PI-026: setiap field yang melewati sambungan milik instruksi yang dimaksud dan tiba pada siklus yang dimaksud.

![Tampilan arsitektur HDS-PI-026](evidence/CH17/captures/hds_pi_026.png)

### 17.4.1 Anchor C - Selected L4 IP: The Integrated EduRV-32 Processor Core

| Di dalam core | Di luar |
|---|---|
| PC, register pipeline, decode, register file, hazard, ALU, permintaan memori, redirect, commit, trace | Memori, sumber clock, reset board, periferal, bus, cache, trap, struktur uji |

### 17.4.2 L4 External Interface Contract

| Port | Makna |
|---|---|
| clk_i, rst_ni | Clock, reset (0 = reset) |
| imem_addr_o, imem_rdata_i | Alamat fetch dan instruksi pada siklus yang sama |
| dmem_req_o, dmem_we_o, dmem_addr_o, dmem_wdata_o, dmem_be_o, dmem_rdata_i | Satu port data untuk load dan store |
| commit_* | Observasi setiap commit |

Dibekukan sebagai revisi 1.0: requirements/interfaces/CH17_interfaces.md.

| Catatan | Keputusan | Status |
|---|---|---|
| ADR-CH17-001 | Satu port data. Store menulis di MEM, bukan di WB. | Accepted |
| ADR-CH17-002 | Top level hanya berisi blok dan kabel. Core melakukan fetch pada setiap siklus. | Accepted |

### 17.4.4 The Full Integrated Processor Schematic

![Skema prosesor lengkap](evidence/CH17/captures/view_full.png)

## 17.5 State-Ownership and Next-State Priority Matrix

{{csv CH17/docs/priority.csv}}

Hazard dan redirect hanya membuat permintaan. Satu blok (State arbiter) menentukan state berikutnya.

### 17.5.1 Reset Integration: The First Full-Core Transaction

**Result: PASS.** Reset pada 16 saat berbeda dengan 0 sampai 4 instruksi lama di pipeline. Fetch pertama selalu 0, commit pertama selalu pada siklus 5, dan tidak ada yang ditulis sebelumnya.

### 17.5.2 Anchor C Continued - L4 Integrated Core to L5 RTL Hierarchy

| Tanggung jawab | RTL |
|---|---|
| Decode | edurv32_core_decode |
| Hazard | edurv32_core_hazard |
| Execute | edurv32_core_execute |
| Redirect, kill | edurv32_core_redirect |
| Jalur memori | edurv32_core_memory |
| Commit | edurv32_core_commit |
| Penentu state | edurv32_flow_next |
| State | edurv32_pc, edurv32_pipe_reg (4 x), edurv32_regfile |

## 17.6 Preferred Single-Owner Next-State Pattern

Setiap register pipeline memiliki satu write enable dan satu bit valid, dan keduanya berasal dari blok yang sama.

### 17.6.1 Full-Core RTL Connection Review Checklist

Checklist berisi 14 butir. 13 lulus dengan bukti alat. Satu OPEN: penjelasan oleh orang lain. File: CH17/docs/review_checklist.md.

### 17.6.2 The First Complete Processor Program

{{csv evidence/CH17/isa17_001_cycles.csv}}

### 17.6.3 Integrated L6 Evidence Architecture

{{csv evidence/CH17/results.csv|exercise,check,result}}

### 17.6.4 Independent Architectural Oracle

Step model Bab 11. Model ini tidak mengenal siklus maupun kabel.

## 17.7 Independent Schedule and Integration Model

Model jadwal memberi stage, stall, sumber, redirect, dan permintaan memori untuk setiap siklus.

### 17.7.1 From Meaning to Evidence - One Complete Processor Golden Trace

![GTKWave: forwarding (fa, fb), redirect (turn), store (mwe), dan commit (st) dari program golden](evidence/CH17/captures/gtkwave_golden.png)

### 17.7.2 Directed Integration Verification Matrix

**Result: PASS.** 58.601 commit dan 85.873 siklus sama dengan model. 1.408 stall, 6.999 redirect, 15.424 permintaan memori. Tidak ada perbedaan. Semua program Bab 11, 14, 15, dan 16 dijalankan lagi pada core ini.

### 17.7.3 Assertions for Integration Invariants

32 assertion. Assertion membandingkan kedua sisi sambungan: PC sama, instruksi sama, siklus sama. File: CH17/sva/core17_sva.sv.

### 17.7.4 Coverage for Processor Integration

{{csv evidence/CH17/integration_coverage.csv}}

## 17.8 Intentional Integration Defect Campaign

Setiap cacat hanya mengubah kabel di top level. Tidak ada blok yang diubah.

{{csv evidence/CH17/checker_matrix.csv|no,defect,connection,first_difference,prediction}}

Kesebelas perbedaan pertama diprediksi sebelum run pertama. Cacat 12, yaitu reset yang tidak tersambung ke MEM/WB, ditemukan oleh pengujian reset.

### 17.8.1 First-Divergence Debugging for Integration Failures

| Jenis | Cacat |
|---|---|
| Sambungan | 1, 2, 3, 5, 6, 7, 9, 10, 11 |
| Pembaruan state | 4, 12 |
| Izin untuk efek | 8 |

### 17.8.2 Repair and Cumulative Regression

{{csv evidence/CH17/defects.csv|exercise,defect,with_defect,repaired,verdict}}

Pada run pertama core lulus, tetapi dua definisi cacat di daftar pengujian salah: satu tidak dapat dikompilasi, satu dipasangkan dengan program yang tidak dapat menunjukkannya. Keduanya diperbaiki dan run penuh diulang.

### 17.8.3 Performance and Physical Awareness Without False Closure

{{csv evidence/CH17/performance.csv}}

Sintesis: tanpa latch, 9.033 cell sebelum pemetaan teknologi (Bab 16: 9.139). Kecepatan clock tidak diukur di sini.

## 17.9 Integration Delta from Chapter 16

| Bab 16 | Bab 17 |
|---|---|
| Testbench menentukan kapan instruksi diambil | Core melakukan fetch sendiri |
| Dua port memori, store di WB | Satu port memori, store di MEM |
| Gerbang di antara blok | Tidak ada logika di top level |

### 17.9.2 Tool and Reproducibility Record

Revisi, perintah, seed 20270101, dan versi: evidence/CH17/regression.log. Checksum semua file: CH17/docs/package_manifest.csv.

### 17.9.3 Exercise Tracks - Integration Should Feel Systematic, Not Mysterious

#### ARCH17-001: Processor Responsibility Inventory

Tabel: 17.1.2. Log dengan sembilan temuan (tujuh ditutup, dua terbuka): CH17/docs/issue_log.md. Contoh: pada revisi pertama, pertanyaan "bolehkah instruksi baru diambil?" tidak memiliki pemilik.

#### ARCH17-002: Interface Connection Matrix

Matriks: 17.3. Revisi pertama memiliki 40 baris. Pemeriksaan terhadap RTL menemukan dua baris yang kurang: C41 (nilai WB ke ID) dan C42 (observasi).

#### ARCH17-003: Four Schematic Views

Empat tampilan: 17.2. Tabel yang menunjukkan setiap baris pada tampilannya: CH17/docs/view_trace.csv. Setiap baris di skema lengkap ada di setidaknya satu tampilan yang lebih sederhana.

#### ARCH17-004: Full Processor Schematic Review

Skema: 17.4.4. Checklist: 17.6.1. Review oleh orang lain: OPEN.

#### RTL17-001: Structural Top-Level Skeleton

![Screenshot: RTL17-001](evidence/CH17/captures/connect.png)

**Result: PASS.** Yosys membaca RTL dan mendaftar kabel yang sebenarnya. Hasilnya sama dengan matriks. Lint: 0 peringatan.

#### RTL17-002: State-Owner Priority Implementation

{{csv evidence/CH17/rtl17_002_state.csv|cycle,PC,ID,EX,MEM,stall,stop,kill}}

Siklus 5: stop dan stall bersamaan. Stop menang: pada siklus 6 semua stage kosong.

![Cacat: stall diprioritaskan. Instruksi yang menunggu tetap valid di ID.](evidence/CH17/waves/RTL17-002_defect1.png)

#### RTL17-003: Same-Token Memory Transaction

{{csv evidence/CH17/rtl17_003_store.csv}}

{{csv evidence/CH17/rtl17_003_memory.csv}}

![Cacat: byte enable terlambat satu siklus. Alamat 80 dan data AB000000 benar, be bernilai 0.](evidence/CH17/waves/RTL17-003_defect1.png)

#### RTL17-004: Same-Token Commit Transaction

{{csv evidence/CH17/rtl17_004_commit.csv}}

Kolom terakhir adalah rd satu stage sebelumnya. Nilainya selalu berbeda, sehingga kabel yang salah langsung terlihat.

![Cacat: rd dari EX/MEM. Nilai AB masuk ke x9, bukan x5.](evidence/CH17/waves/RTL17-004_defect1.png)

#### ISA17-001: First Complete Processor Program

![Screenshot: ISA17-001](evidence/CH17/captures/isa17_001.png)

![Screenshot: ISA17-001](evidence/CH17/captures/isa_check.png)

Hasil: x5 = 17, x6 = 10, x7 = 12, x8 tidak berubah, memory[0] = 12. Sumber: CH17/programs/golden.s. Disassembly dan hash: evidence/CH17/isa17_disassembly.txt.

#### DBG17-001: Correct Blocks, Broken Processor

{{csv evidence/CH17/dbg17_001.csv}}

![Screenshot: DBG17-001](evidence/CH17/captures/dbg17_001.png)

MEM/WB, sebagai produsen, benar. Input blok commit adalah nilai salah yang pertama. Jadi sambungan C36 yang salah (HDS-PI-026 dan 027). Perbaikan: satu kabel, lalu regresi penuh.

#### EVID17-001: Build the Processor Integration Evidence Package

Paket: CH17/docs/package_manifest.csv dengan checksum setiap file. Langkah untuk orang lain: CH17/docs/reproduce.md. Reproduksi di container baru: evidence/DAY4/clean_reproduction.log. Reproduksi oleh orang lain: OPEN.

## 17.10 Misconception Repair

### 17.10.1 Functional Evidence Package and Repository Layout

| Bagian | Lokasi |
|---|---|
| Arsitektur, matriks, tampilan, checklist | CH17/docs |
| Kebutuhan, interface, keputusan | requirements |
| Kebutuhan terpilih | CH17/selected_hds/HDS-PI-026.md |
| RTL, testbench, assertion, model, program | CH17 |
| Hasil | evidence/CH17 |

### 17.10.3 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 4 of 16 Yes, 12 Not yet (CH17/confidence_check.md).

### 17.10.4 Chapter 17 Processor Integration Gate - P0

| Kebutuhan | Status |
|---|---|
| Inventaris tanpa pemilik yang hilang | PASS |
| HDS-PI-001 sampai 050, HDS-PI-026 terpilih | PASS |
| Batas dan interface dibekukan, matriks sambungan lengkap | PASS |
| Empat tampilan dan skema lengkap | PASS |
| Pemilik state dan prioritas | PASS |
| Hierarki bersih, tanpa driver ganda, tanpa input terbuka | PASS |
| Forwarding, memori, dan commit dari instruksi yang sama | PASS |
| Reset sampai commit pertama | PASS |
| Oracle, model jadwal, program golden | PASS |
| Assertion, coverage, cacat, diagnosis, perbaikan | PASS |
| Regresi Bab 14 sampai 17, asal-usul bukti | PASS |
| Batas: tanpa wait state, trap, prediksi, clock crossing, klaim FPGA atau ASIC | PASS |
| Review dan reproduksi oleh orang kedua | OPEN |

P0 lulus untuk semua syarat teknis. Tanda tangan reviewer masih OPEN.

## 17.11 Bridge to Chapter 18 - FPGA: A World of Models

Core kini dibekukan. Bab 18 menempatkan memori, UART, dan board di sekelilingnya tanpa mengubahnya.
