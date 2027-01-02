# Chapter 16: Control Hazards, Redirect, Kill, and Precise Commit (PR-D4.16)

## 16.1 Opening Engineering Question: Correct Data, Wrong Instruction?

### 16.1.1 BIBC Step 1: Need - Preserve Program Meaning After a Redirect

Branch memutuskan belakangan. Instruksi di belakangnya sudah berada di pipeline. Bila branch diambil, instruksi tersebut bukan bagian dari program dan tidak boleh memberi efek.

### 16.1.2 BIBC Steps 2-3: Stimulus and Observation

Diprediksi dan di-commit sebelum pengujian. beq x0, x0, +12. Nilai awal: x6 = 666, x8 = 888 (heksadesimal).

{{csv evidence/CH16/nb16_001_authority.csv|pc,instruction,path,effect|program=ISA16-001}}

### 16.1.3 BIBC Step 4: Signature - Redirect Plus Revoked Authority

Dua hal harus benar: PC menuju target, dan setiap instruksi yang lebih muda kehilangan izinnya.

## 16.2 BIBC Steps 5-7: Responsibilities Before Component Names

### 16.2.1 Inherited Chapter 14 and Chapter 15 Contracts

![Core Bab 16. Kotak tebal adalah bagian baru.](evidence/CH16/captures/logic_diagram.png)

HDS-PL-038 dari Bab 14 dan HDS-DH-040 dari Bab 15 kini diselesaikan. Tidak ada lagi aturan jarak antarinstruksi.

| Catatan | Keputusan | Status |
|---|---|---|
| ADR-CH16-001 | Branch memutuskan di EX; dua instruksi yang lebih muda dihapus; tanpa prediksi | Accepted |
| ADR-CH16-002 | Instruksi yang tidak ditangani menghentikan program dari MEM. Ini bukan trap. | Accepted |

### 16.2.3 Hardware Design Specification: HDS-CH-001-050

| Kelompok | Aturan | HDS-CH |
|---|---|---|
| Makna | Branch dan jump sesuai RISC-V; commit sama dengan model sekuensial | 001 sampai 010 |
| Keputusan | Hanya instruksi yang valid dan diizinkan yang mengalihkan PC; target miliknya sendiri; instruksi lebih tua tetap | 011 sampai 020 |
| Penghapusan | Instruksi lebih muda tidak menulis register maupun memori | 021 sampai 030 |
| Waktu dan batas | Prioritas di atas stall, fetch target, reset, tanpa prediksi | 031 sampai 040 |
| Bukti | Dua model, pengujian, assertion, cacat | 041 sampai 050 |

Semua 50 kebutuhan beserta pengujian dan assertion: requirements/hds/HDS-CH16.md. Nomor 041 sampai 050 tercetak bergeser di buku, sehingga dipakai urutan kalimat.

## 16.3 Selected HDS Architecture Realization - HDS-CH-026

HDS-CH-026: instruksi yang dihapus oleh redirect dari instruksi lebih tua tidak memberi efek.

![Tampilan arsitektur HDS-CH-026 untuk program golden](evidence/CH16/captures/hds_ch_026.png)

### 16.3.2 L4 IP Purpose, Boundary, and Non-Responsibilities

![Batas IP](evidence/CH16/captures/ip_boundary.png)

| Di dalam | Di luar |
|---|---|
| Pemeriksaan keputusan, instruksi lebih muda, PC berikutnya, bit valid berikutnya, trace | Perbandingan dan target, forwarding dan stall, register, memori, commit gate, prediksi, trap |

### 16.3.3 L4 External Interfaces and Internal Responsibilities

| Masukan | Dari | Field |
|---|---|---|
| Keputusan | EX | valid, permitted, taken, PC, target dari satu instruksi |
| Stop | MEM | valid, tidak ditangani, PC |
| Stall | ID | menunggu load |

## 16.4 L4 State Ownership and Temporal Contract

IP tidak menyimpan state. Register PC memiliki PC dan setiap register pipeline memiliki bit valid-nya. IP hanya menghitung nilai berikutnya.

### 16.4.1 Redirect versus Stall: Priority Without Resurrection

| Kondisi pertama yang berlaku | PC | IF/ID | ID/EX | EX/MEM |
|---|---|---|---|---|
| Reset | 0 | kosong | kosong | kosong |
| Stop di MEM | PC miliknya | kosong | kosong | kosong |
| Redirect di EX | target | kosong | kosong | branch itu sendiri |
| Stall | tahan | tahan | kosong | load |
| Normal | PC + 4 | baru | dari ID | dari EX |

Temuan: redirect dari EX dan stall tidak pernah bertemu, karena EX berisi branch atau load. Dalam 86.300 siklus hal ini terjadi 0 kali. Hanya stop dari MEM yang bertemu stall, 23 kali. Prioritas diuji dengan kasus tersebut.

### 16.4.2 Anchor C Continued - L4 IP to Selected L5 RTL Architecture

Blok RTL yang dipilih adalah kill generator. Blok ini tidak memiliki register dan hanya menentukan stage mana yang lebih muda.

## 16.5 Selected RTL Responsibility Map

| Tanggung jawab | RTL | Jenis |
|---|---|---|
| Pemeriksaan keputusan | edurv32_redirect_qualify | kombinasional |
| Instruksi lebih muda | edurv32_kill_gen | kombinasional |
| PC dan bit valid berikutnya | edurv32_flow_next | kombinasional |
| PC | edurv32_pc | register |
| Bit valid | edurv32_pipe_reg | register |

## 16.6 Precise Commit: Kill Must Reach Every Side-Effect Boundary

Setiap penulisan memeriksa bit valid instruksinya sendiri. Instruksi yang dihapus masih bergerak di pipeline sebagai bit lama, tetapi tidak dapat melakukan apa pun.

### 16.6.1 Independent Architectural Oracle

Step model Bab 11 menjalankan instruksi satu per satu. Model ini tidak pernah melihat jalur yang salah.

### 16.6.2 Independent Schedule and Authority Model

Model kedua mengenal urutan program. Model ini memberi pemilik setiap redirect, instruksi yang dihapus, dan siklusnya. Model ini tidak memiliki sinyal kill.

### 16.6.3 From Meaning to Evidence - One Complete Golden Worked Trace

{{csv evidence/CH16/nb16_002_cycles.csv}}

T1 = beq, T2 = addi x6, T3 = addi x8, T4 = addi x7.

![GTKWave: turn = 1 dan kill = 3 pada siklus saat beq berada di EX. Hanya dua commit (cv).](evidence/CH16/captures/gtkwave_golden.png)

## 16.7 Directed Verification Matrix

{{csv evidence/CH16/results.csv|exercise,check,result|exercise=RTL16-005*}}

**Result: PASS.** 54.051 commit dan 86.300 siklus sama dengan model. 6.665 redirect, 577 stop, dan 14.132 instruksi yang dihapus. Tidak ada perbedaan.

### 16.7.1 Assertions for Redirect and Authority Invariants

Pemeriksaan tambahan dalam simulasi memberi nomor pada setiap instruksi yang diambil. Semua nomor yang lebih muda dari pemilik ditandai ditolak. Tidak pernah ada penulisan register, store, load, commit, atau redirect dari nomor yang ditolak. Pemeriksaan ini tidak memakai sinyal kill.

### 16.7.2 Coverage: Path, Kill Depth, and Side-Effect Risk

{{csv evidence/CH16/control_coverage.csv}}

### 16.7.3 Intentional Defect Campaign

{{csv evidence/CH16/defects.csv|exercise,defect,with_defect,repaired,verdict}}

## 16.8 First-Divergence Debugging

Perbedaan pertama dari dua belas cacat diprediksi sebelum run pertama. Kedua belasnya benar. Pada cacat 10, satu pemeriksa lain bereaksi satu siklus lebih awal dari prediksi.

{{csv evidence/CH16/checker_matrix.csv|no,defect,first_difference,prediction}}

Temuan: program golden tidak menunjukkan cacat 3. Targetnya berjarak tiga instruksi, dan PC sudah mencapai alamat itu. Diperlukan program dengan jarak lain.

### 16.8.1 Repair and Cumulative Regression

Pada run pertama, satu testbench blok tidak dapat dibangun di Verilator: alat ini tidak dapat membaca nilai file langsung ke bit tunggal suatu vektor. Testbench diubah, RTL tidak. Setelah itu regresi penuh lulus.

### 16.8.2 Performance Meaning and Physical Awareness

{{csv evidence/CH16/performance.csv}}

Branch yang diambil atau jump memerlukan dua siklus. Temuan: baris terakhir lebih lambat daripada Bab 15. Program tersebut berisi banyak jump ke instruksi berikutnya. Jump itu kini juga memerlukan dua siklus.

Sintesis: tanpa latch, 9.139 cell sebelum pemetaan teknologi (Bab 15: 9.120). Kecepatan clock tidak diukur.

## 16.9 Integration Delta from Chapter 15

### 16.9.2 Tool and Reproducibility Record

Revisi, perintah, seed 20270101, dan versi alat: evidence/CH16/regression.log. Program: evidence/CH16/programs.

### 16.9.3 Exercise Tracks - Chapter 16 Is the Student Design Transition

#### NB16-001: Accepted-Path Authority Explorer

![Screenshot: NB16-001](evidence/CH16/captures/nb16_001.png)

Baris terakhir menunjukkan apa yang akan dilakukan instruksi yang ditolak. Efek tersebut dilarang.

#### NB16-002: Redirect and Kill Schedule Model

![Screenshot: NB16-002](evidence/CH16/captures/nb16_002.png)

Pemilik T1 tetap ada, karena T1 membuat keputusan dan masih harus commit. Instruksi di MEM dan WB lebih tua.

#### NB16-003: Redirect-versus-Stall Explorer

![Screenshot: NB16-003](evidence/CH16/captures/nb16_003.png)

![GTKWave: stall lebih dahulu, lalu turn dua siklus kemudian](evidence/CH16/captures/gtkwave_wait.png)

Cacat: stall menang atas penghapusan. Instruksi yang menunggu tetap di ID setelah stop. Perbedaan pertama: bit valid ID pada siklus 6.

#### HDS16-001: Reconstruct HDS-CH-026 from a Blank Page

{{csv evidence/CH16/hds_ch_026.csv}}

![Screenshot: HDS16-001](evidence/CH16/captures/hds16_001.png)

Makna, pemilik, alur, tiga tanda kegagalan, dan perbandingan dengan bab: CH16/selected_hds/HDS-CH-026.md.

#### IP16-001: Build the L4 Redirect and Wrong-Path Authority Control IP

IP dijelaskan tanpa nama RTL. Batas dan interface ada di 16.3.2 dan 16.3.3. Kepemilikan, waktu, kegagalan, matriks trace, dan gate Appendix E: CH16/selected_ip/ip_dossier.md. Peta ke RTL dan gate Appendix F: CH16/selected_ip/rtl_dossier.md.

#### RTL16-001: Redirect Qualifier

**Result: PASS.** Semua 16 kombinasi empat flag dengan masing-masing 64 pasang alamat. Hanya satu kombinasi yang mengalihkan PC.

Akar masalah cacat pertama: bit valid tidak diperiksa. Perbaikan: slot kosong tidak pernah mengalihkan PC.

![Slot kosong: redirect (r) bernilai 1, seharusnya (e) 0](evidence/CH16/waves/RTL16-001_defect1.png)

#### RTL16-002: Younger-Token Kill Generator

**Result: PASS.** Semua 72 kombinasi sah dari stage yang terisi, redirect, dan stop. Masing-masing dari tiga output dirusak satu kali.

![Instruksi di ID tidak dihapus: kd bernilai 0](evidence/CH16/waves/RTL16-002_defect1.png)

#### RTL16-003: PC and Valid Next-State Integration

**Result: PASS.** Semua 64 kombinasi enam flag dengan masing-masing 16 set alamat, lalu empat kasus dari buku dan stop saat stall. Tabel state: 16.4.1.

![Redirect: PC berikutnya (n) bukan target, seharusnya (en) target](evidence/CH16/waves/RTL16-003_defect1.png)

#### RTL16-004: Wrong-Path Side-Effect Check

**Result: PASS.** 112 program: 14 branch dan jump di depan 8 jenis instruksi yang lebih muda. Setiap jalur penulisan dirusak satu kali. Pemeriksaan ledger dan pemeriksa invariant menemukan keduanya.

![Slot kosong di WB: we = 1 walaupun instruksinya sudah dihapus](evidence/CH16/waves/RTL16-004_defect1.png)

Akar masalah: penulisan register tidak memeriksa bit valid. Perbaikan: pakai output commit gate.

#### RTL16-005: Integrated Ch14-Ch16 Five-Stage Core

**Result: PASS.** Semua program Bab 11, 14, dan 15 dijalankan lagi tanpa slot kosong, bersama 550 program acak dengan branch. Hasil: 16.7.

![Instruksi di ID tidak dihapus: kill bernilai 1, seharusnya 3](evidence/CH16/waves/RTL16-005_defect1.png)

#### ISA16-001: Taken Branch with Visible Wrong-Path Writes

Tabel menunjukkan commit semua program. Semua nilai ditulis dengan tangan sebelum run. Disassembly: evidence/CH16/isa16_disassembly.txt.

{{csv evidence/CH16/isa16_commits.csv}}

ISA16-001: x6 dan x8 tidak berubah. Nol commit dari jalur yang salah.

#### ISA16-002: Not-Taken Branch Must Not False-Kill

Branch tidak diambil. Tidak ada yang dihapus dan tidak ada siklus yang hilang. Dengan cacat, dua instruksi diambil dua kali: hasil tetap benar, tetapi dua siklus hilang.

#### ISA16-003: Wrong-Path Store Must Never Escape

{{csv evidence/CH16/isa16_memory.csv}}

Memori tidak berubah. Dengan cacat, store terlihat tepat saat penulisan pada siklus 6.

#### ISA16-004: JAL Owner Remains Authoritative

jal menulis link miliknya x1 = 4, walaupun jal menghapus dua instruksi yang lebih muda.

#### ISA16-005: Data Hazard Feeding a Branch

005a: branch mendapat x5 dari EX/MEM dan tidak memerlukan stall. 005b: branch menunggu load satu siklus. Branch tidak mengalihkan PC sebelum mendapat x5 yang baru.

## 16.10 AI Companion: Ask About Authority, Not "Write a Flush Unit"

### 16.10.2 Functional Evidence Package and Repository Layout

| Yang diminta | Lokasi |
|---|---|
| HDS, interface | requirements/hds/HDS-CH16.md, requirements/interfaces/CH16_interfaces.md |
| HDS terpilih, dossier IP dan RTL | CH16/selected_hds, CH16/selected_ip |
| Dua model | CH11/model/step_model.py, CH16/model/authority.py |
| RTL, testbench, assertion | CH16/rtl, CH16/tb, CH16/sva |
| Trace, coverage, cacat | evidence/CH16, 16.7.2, 16.7.3 |

### 16.10.3 Processor Inventory and Capability Delta

| Sebelum | Sesudah |
|---|---|
| 5 slot kosong setelah setiap perubahan PC | Tidak ada aturan bagi programmer; 2 siklus hilang untuk setiap branch yang diambil atau jump |

## 16.11 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 4 of 12 Yes, 8 Not yet (CH16/confidence_check.md).

### 16.11.1 Chapter 16 Readiness Gate

| Kebutuhan | Status |
|---|---|
| HDS-CH-001 sampai 050 terhubung ke pengujian | PASS |
| HDS-CH-026, dossier IP, dossier RTL | PASS |
| Redirect, target, penghapusan, state berikutnya | PASS |
| Redirect dan stall: tidak ada redirect terlalu awal, tidak ada yang kembali | PASS |
| Tidak ada penulisan register atau store dari jalur yang salah | PASS |
| Kedua model, assertion, coverage, cacat, regresi Bab 14 dan 15 | PASS |
| Batas tertulis | PASS |
| Penjelasan oleh peserta, review oleh orang kedua | OPEN |

### 16.11.2 Bridge to Chapter 17 - From Verified Blocks to a Complete Processor Core

Semua bagian prosesor kini tersedia. Bab 17 menghubungkannya menjadi satu core lengkap dan memeriksa setiap sambungan.
