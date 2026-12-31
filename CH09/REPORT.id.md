# Chapter 9: Control Unit and RV32I Execution (PR-D2.09)

## 9.1 The Datapath Is Built; the Instruction Still Does Not Drive It

### 9.1.2 Notice and Predict: Same Hardware, Different Routes

Diprediksi dan di-commit sebelum pengujian. Setiap baris teramati sesuai prediksi.

| Instruksi | Input A ALU | Input B ALU | Nilai untuk rd | Status |
|---|---|---|---|---|
| ADD | rs1 | rs2 | Hasil ALU | Supported |
| ADDI | rs1 | Immediate I | Hasil ALU | Supported |
| LUI | - | - | Immediate U | Supported |
| AUIPC | PC | Immediate U | Hasil ALU | Supported |
| JAL, JALR | - | - | PC + 4 | Supported |
| BEQ | - | - | Tidak ada | Supported |
| LW, SW, FENCE, ECALL | - | - | Tidak ada | Deferred |
| JALR dengan funct3 001, BRANCH dengan funct3 010 | - | - | Tidak ada | Illegal |

## 9.2 A Crucial Distinction: Supported, Deferred, and Illegal

| Status | Arti | Akibat |
|---|---|---|
| Supported | RV32I yang sah, dijalankan sekarang | Mengubah PC dan mungkin rd |
| Deferred | RV32I yang sah, dijalankan di bab berikutnya | Tidak mengubah apa pun |
| Illegal | Bukan instruksi yang sah di sini | Tidak mengubah apa pun |

### 9.2.3 The Instruction-to-Route Contract

Tabel kontrol. Kode: immediate 0 I, 1 S, 2 B, 3 U, 4 J; A 0 rs1, 1 PC; B 0 rs2, 1 immediate; WB 0 ALU, 1 PC + 4, 2 immediate.

| Kelas | Immediate | ALU | A | B | WB | Tulis rd | Next PC | Status |
|---|---|---|---|---|---|---|---|---|
| OP | - | Decoder | 0 | 0 | 0 | 1 | PC + 4 | Supported |
| OP-IMM | 0 | Decoder | 0 | 1 | 0 | 1 | PC + 4 | Supported |
| LUI | 3 | - | - | - | 2 | 1 | PC + 4 | Supported |
| AUIPC | 3 | ADD | 1 | 1 | 0 | 1 | PC + 4 | Supported |
| JAL | 4 | - | - | - | 1 | 1 | Target | Supported |
| JALR | 0 | - | - | - | 1 | 1 | Target | Supported |
| BRANCH | 2 | - | - | - | - | 0 | Target atau PC + 4 | Supported |
| LOAD | 0 | - | - | - | - | 0 | PC tetap | Deferred |
| STORE | 1 | - | - | - | - | 0 | PC tetap | Deferred |
| MISC-MEM, SYSTEM | - | - | - | - | - | 0 | PC tetap | Deferred |
| Lainnya | - | - | - | - | - | 0 | PC tetap | Illegal |

## 9.3 Arithmetic Decode Remains a Separate Verified Responsibility

### 9.3.1 Current Component Architecture

![Diagram logika: unit kontrol menghubungkan decode, datapath, dan control flow](evidence/CH09/captures/logic_diagram.png)

### 9.3.2 Compact Hardware Design Specification for the Control Unit

| Aturan | Kebutuhan |
|---|---|
| Decode aritmetika, kode ALU, dan kode selektor dari Bab 4, 6, dan 8 dipertahankan | HDS-CTL-001 sampai 003 |
| Satu rute per kelas, seperti pada 9.2.3 | HDS-CTL-004 sampai 010 |
| LOAD, STORE, MISC-MEM, dan SYSTEM berstatus deferred | HDS-CTL-011 sampai 013 |
| Field funct yang salah adalah ilegal | HDS-CTL-014 sampai 016 |
| Hanya instruksi supported yang menulis; tepat satu status | HDS-CTL-017, 018 |

Semua 20 kebutuhan beserta pengujian dan assertion: requirements/hds/HDS-CH09.md.

## 9.4 Independent Executable Control Oracle

CH09/model/control_oracle.py menyimpan satu baris tabel per kelas. Semua 20 unit test lulus. Program acak berisi 3.062 instruksi dengan 436 jump mundur memberikan PC dan register yang sama dengan Spike.

## 9.6 Assertions: Make Control Safety Executable

| Assertion | Aturan |
|---|---|
| a_one_status | Tepat satu dari supported, deferred, dan illegal bernilai 1 |
| a_safe | Tanpa supported tidak ada penulisan, branch, atau jump |
| a_branch | Branch tidak pernah menulis rd |
| a_link | Jump menulis PC + 4 |
| a_deferred | LOAD, STORE, MISC-MEM, dan SYSTEM berstatus deferred, bukan illegal |
| a_arith, a_jalr, a_branch_f3 | Field funct yang salah adalah ilegal |
| a_stop, a_no_write | Core mempertahankan PC dan register untuk semua yang tidak supported |

### 9.6.1 Functional Coverage: Did We Exercise the Control Space?

{{csv evidence/CH09/control_coverage.csv}}

### 9.6.2 Mandatory Defect Injection: Prove the Control Unit Can Be Wrong

Kesembilan cacat yang diminta buku disuntikkan dan ditemukan, semuanya di RTL9-001 dan delapan di antaranya sekali lagi di pengujian terintegrasi.

### 9.6.3 Root Cause Should Name the Decision That Was Wrong

| Hal | ADDI memberi hasil yang salah |
|---|---|
| Teramati | Input B ALU adalah data rs2 |
| Seharusnya | Input B ALU adalah immediate I |
| Pemicu | addi x1, x0, 1 |
| Akar masalah | Selektor ALU-B tetap 0 untuk OP-IMM. ALU-nya sendiri benar. |
| Kebutuhan yang dilanggar | HDS-CTL-005 |
| Perbaikan | Mengatur selektor menjadi 1 untuk OP-IMM |
| Regresi | PASS |

## 9.7 Integrated Mini Project: Instruction-Driven Non-Memory Core Slice

**Result: PASS.** Program diambil berdasarkan PC dari desain. Setiap nilai diprediksi sebelum pengujian dan cocok. Jejak lengkap memuat semua field: evidence/CH09/instruction_to_state_trace.csv.

{{csv evidence/CH09/nb9_004_trace.csv|pc,instruction,class,immediate,alu_a,alu_b,register_write,next_pc}}

![GTKWave: program berjalan, dan st berubah dari 4 (supported) menjadi 2 (deferred) pada load](evidence/CH09/captures/gtkwave_core.png)

Dua commit yang diminta terlihat: branch yang taken di 0x2C menuju 0x34, dan jump di 0x20 menulis link 0x24 ke x7.

### 9.7.1 A Deferred Instruction Must Stop Before Architectural Commit

Instruksi terakhir, lw x10, 12(x5), menghasilkan deferred = 1. x10 tidak ditulis dan PC tetap di 0x3C. Spike menjalankan load ini, karena Spike mendukungnya. Ini satu-satunya perbedaan.

## 9.8 Tools and Learning Links

### 9.8.1 Notebook Exercise Track

#### NB9-001: Instruction-to-Control Table

**Result: PASS.** 15 catatan: tujuh kelas supported, empat kelas deferred, dan empat word ilegal. Keabsahan berasal dari spesifikasi RV32I; kode selektor berasal dari bab sebelumnya dalam proyek ini.

{{csv evidence/CH09/nb9_001_control_table.csv|class,word,imm_kind,a_sel,b_sel,wb_sel,rf_we,status}}

#### NB9-002: Independent Control Oracle

**Result: PASS.** Semua kombinasi opcode, funct3, dan funct7:

| Status | Kombinasi |
|---|---|
| Supported | 4.749 |
| Deferred | 4.096 |
| Illegal | 122.227 |

Catatan yang salah (LOAD ilegal) menghasilkan FAIL. Catatan yang diperbaiki (LOAD deferred) menghasilkan PASS.

#### NB9-003: Mutation Explorer

**Result: PASS.** Satu instruksi kecil menunjukkan setiap cacat dari kesembilan cacat.

{{csv evidence/CH09/nb9_003_mutations.csv|defect,instruction,first_wrong_field,with_defect,repaired}}

#### NB9-004: Instruction-to-State Trace

**Result: PASS.** Jejak pada 9.7 dibuat di sini lebih dahulu, lalu dibandingkan dengan RTL dan Spike.

### 9.8.2 RTL Exercise Track

Perintah: `python3 common/scripts/run.py CH09`. Seed: 20261231.

![Regresi Bab 9](evidence/CH09/captures/regression.png)

#### RTL9-001: Instruction-Class Control Unit

**Result: PASS.** Semua 65.536 kombinasi input, 524.288 pemeriksaan.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH09/defects.csv|defect,before,with_defect,repaired|exercise=RTL9-001}}

![OP-IMM memilih rs2: sinyal b bernilai 0](evidence/CH09/waves/RTL9-001_defect1.png)

#### RTL9-002: Control Legality and Status Assertions

**Result: PASS.** 131.072 word melalui decoder yang sebenarnya. Untuk setiap cacat, sebuah assertion aktif.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH09/defects.csv|defect,before,with_defect,repaired|exercise=RTL9-002}}

#### RTL9-003: Control + Chapter 8 Datapath Integration

**Result: PASS.** 3.027 instruksi: setiap fungsi OP dan OP-IMM, LUI, AUIPC, serta rd sama dengan rs1, rs2, atau x0. Semua register dibandingkan setelah setiap instruksi (evidence/CH09/route_control_trace.csv).

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH09/defects.csv|defect,before,with_defect,repaired|exercise=RTL9-003}}

![OP-IMM memilih rs2 pada core](evidence/CH09/waves/RTL9-003_defect1.png)

#### RTL9-004: Control + Chapter 7 Control-Flow Integration

**Result: PASS.** 3.019 instruksi: keenam branch dalam kondisi taken dan not taken, JAL, dan JALR (evidence/CH09/branch_jump_trace.csv).

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH09/defects.csv|defect,before,with_defect,repaired|exercise=RTL9-004}}

![BRANCH menulis register](evidence/CH09/waves/RTL9-004_defect1.png)

#### RTL9-005: Non-Memory Execution Slice

**Result: PASS.** Program acak berisi 3.062 instruksi, diambil berdasarkan PC, dengan 409 jump mundur. 54.521 pemeriksaan.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH09/defects.csv|defect,before,with_defect,repaired|exercise=RTL9-005}}

Program pada 9.7 dijalankan dengan cara yang sama:

{{csv evidence/CH09/defects.csv|defect,before,with_defect,repaired|exercise=RTL9-005 Program}}

![LOAD digolongkan sebagai ilegal: st bernilai 1, bukan 2](evidence/CH09/waves/RTL9-005 Program_defect1.png)

### 9.8.3 ISA Exercise Track: Decode Meaning into Decisions

![Pemeriksaan silang dengan assembler dan Spike](evidence/CH09/captures/assembler_spike.png)

#### ISA9-001: ADD vs ADDI

**Result: PASS.** add x7, x5, x12 dan addi x7, x5, 12 berbeda pada satu kontrol: selektor ALU-B bernilai 0 untuk ADD dan 1 untuk ADDI. Dengan x5 = 7 dan x12 = 11, hasilnya 18 dan 19.

#### ISA9-002: LUI vs AUIPC

**Result: PASS.** PC = 0x100, immediate 0x12345000. LUI menulis 0x12345000 (WB = 2). AUIPC menulis 0x12345100 (A = 1, B = 1, WB = 0).

#### ISA9-003: JAL vs JALR

**Result: PASS.**

| Instruksi di PC 0x100 | Word | Immediate | Basis | Next PC | Link |
|---|---|---|---|---|---|
| jal x1, +32 | 020000EF | J | PC | 0x120 | 0x104 |
| jalr x1, 8(x5), x5 = 0x1001 | 008280E7 | I | rs1 | 0x1008 | 0x104 |

#### ISA9-004: Branch Has Bits in rd Position but No rd

**Result: PASS.** beq x5, x12, +16, word 00C28863: bit [11:7] = 16, tetapi x16 tidak ditulis, karena write enable bernilai 0 untuk BRANCH.

#### ISA9-005: LOAD Is Valid but Deferred

**Result: PASS.** lw x10, 12(x5), word 00C2A503, adalah RV32I yang sah. Statusnya deferred dan tidak ada yang berubah. Bab 10 harus menambahkan permintaan memori, ukuran akses, perluasan, aturan alignment, dan jalur write-back.

## 9.9 AI Companion: Ask for Control Decisions, Not a Monolithic CPU

### 9.9.1 Engineering Decisions for the Chapter 9 Baseline

| Catatan | Keputusan | Status |
|---|---|---|
| ADR-CH09-001 | Hanya instruksi supported yang di-commit. Instruksi deferred atau ilegal mempertahankan register dan PC. | Accepted |

## 9.10 Functional Evidence Package

### 9.10.1 EduRV-32 Processor Progress

| Dari bab sebelumnya | Baru | Belum ada |
|---|---|---|
| Semua blok Bab 4 sampai 8, tidak berubah | Unit kontrol; 29 instruksi berjalan dari machine word-nya | Delapan instruksi load dan store |

### 9.10.2 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 5 of 18 Yes, 13 Not yet (CH09/confidence_check.md).
