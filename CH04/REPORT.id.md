# Chapter 4: Arithmetic Logic Unit: Where Instructions Become Computation (PR-D1.04)

## 4.1 When Bits Must Become a Result

### 4.1.2 Notice and Predict: The Hidden Bit That Changes Everything

**Jawaban.**

| a | b | Jumlah | Carry out |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |

Hasilnya memerlukan dua bit: jumlah adalah a XOR b dan carry adalah a AND b.

## 4.5 The Controlled ALU Operation Map

| Kode | Operasi | Hasil |
|---|---|---|
| 0 | ADD | a + b |
| 1 | SUB | a - b |
| 2 | AND | a AND b |
| 3 | OR | a OR b |
| 4 | XOR | a XOR b |
| 5 | SLL | Geser kiri sebanyak b[4:0] |
| 6 | SRL | Geser kanan, diisi nol |
| 7 | SRA | Geser kanan, diisi bit tanda |
| 8 | SLT | 1 jika a < b, bertanda |
| 9 | SLTU | 1 jika a < b, tanpa tanda |
| A sampai F | Ilegal | Hasil 0, illegal = 1 |

### 4.5.1 Detailed Architecture of the EduRV-32 ALU

![Diagram logika ALU: ADD dan SUB memakai satu adder bersama](evidence/CH04/captures/logic_diagram.png)

## 4.6 Compact Hardware Design Specification for the ALU

| Hal | Aturan |
|---|---|
| Input | Dua operand 32-bit dan kode operasi 4-bit |
| Carry | Carry keluar dari adder; untuk SUB, 1 berarti tidak ada borrow; 0 untuk operasi lain |
| Overflow | Overflow bertanda untuk ADD dan SUB; 0 untuk operasi lain |
| Zero, negative | Diambil dari hasil akhir |
| Kode ilegal | Hasil, carry, dan overflow 0; illegal = 1 |
| Timing | Kombinasional, tanpa state |

HDS lengkap: requirements/hds/HDS-CH04.md.

### 4.6.2 Verification Plan: From Examples to Evidence

Diprediksi dan di-commit sebelum pengujian. 

| Kasus | Hasil prediksi dan pengamatan | Carry | Overflow |
|---|---|---|---|
| FFFFFFFF + 1 | 00000000 | 1 | 0 |
| 7FFFFFFF + 1 | 80000000 | 0 | 1 |
| 80000000 - 1 | 7FFFFFFF | 1 | 1 |
| 0 - 1 | FFFFFFFF | 0 | 0 |

## 4.7 Assertions and Invariants

| Assertion | Aturan |
|---|---|
| a_zero | zero = 1 hanya saat hasil 0 |
| a_negative | negative sama dengan bit 31 dari hasil |
| a_illegal | illegal = 1 hanya untuk kode A sampai F |
| a_safe | Kode ilegal menghasilkan hasil, carry, dan overflow 0 |
| a_nonarith | Carry dan overflow 0 kecuali untuk ADD dan SUB |
| a_compare01 | SLT dan SLTU hanya menghasilkan 0 atau 1 |

### 4.7.1 Defect Injection: Prove the Verification Can Fail

Kedelapan cacat yang diminta buku disuntikkan ke ALU lengkap.

{{csv evidence/CH04/defects.csv|defect,before,with_defect,repaired|exercise=RTL4-005 ALU}}

## 4.8 Notebook Exercise Track

#### NB4-001: Width-Bounded Arithmetic

**Result: PASS.** Semua pasangan input untuk penjumlahan dan pengurangan, lebar 2 sampai 8.

| Lebar | Pasangan | Carry | Borrow | Overflow, tambah | Overflow, kurang |
|---|---|---|---|---|---|
| 2 | 16 | 6 | 6 | 4 | 4 |
| 3 | 64 | 28 | 28 | 16 | 16 |
| 4 | 256 | 120 | 120 | 64 | 64 |
| 5 | 1024 | 496 | 496 | 256 | 256 |
| 6 | 4096 | 2016 | 2016 | 1024 | 1024 |
| 7 | 16384 | 8128 | 8128 | 4096 | 4096 |
| 8 | 65536 | 32640 | 32640 | 16384 | 16384 |

| Empat bit | Hasil bilangan bulat | Tersimpan | Carry | Overflow |
|---|---|---|---|---|
| 15 + 1 | 16 | 0 | 1 | 0 |
| 7 + 1 | 8 | 8 | 0 | 1 |
| 0 - 1 | -1 | 15 | 0 | 0 |
| 8 - 1 | 7 | 7 | 1 | 1 |

#### NB4-002: Independent ALU Model

**Result: PASS.** Model CH04/model/alu_model.py mencakup sepuluh operasi dan enam kode ilegal. Semua 21 unit test lulus.

#### NB4-003: Exhaustive Small-Width Adder

**Result: PASS.**

| Hal | Rantai yang benar | Carry ke bit 2 diputus |
|---|---|---|
| Perbedaan dalam 256 pasangan | 0 | 96 |
| Perbedaan pertama | - | a=1, b=3 |
| Besar kesalahan | - | Selalu kurang 4 |
| Aktif saat | - | Dua bit terendah a dan b berjumlah 4 atau lebih |

#### NB4-004: Carry vs Overflow Visualization

**Result: PASS.**

| Carry | Overflow | Pasangan dari 256 | Contoh |
|---|---|---|---|
| 0 | 0 | 108 | 4 + 2 = 6 |
| 0 | 1 | 28 | 5 + 7 = 12, bertanda -4 |
| 1 | 0 | 84 | 12 + 6 = 2, bertanda -4 + 6 = 2 |
| 1 | 1 | 36 | 10 + 11 = 5, bertanda -6 + -5 = 5 |

Carry berarti hasil tanpa tanda tidak muat. Overflow berarti hasil bertanda tidak muat. Masing-masing dapat bernilai 1 tanpa yang lain, sehingga keduanya tidak dapat saling menggantikan.

### 4.8.1 RTL Exercise Track

Perintah: `python3 common/scripts/run.py CH04`. Seed: 20261229.

![Regresi Bab 4](evidence/CH04/captures/regression.png)

#### RTL4-001: One-bit full adder

**Result: PASS.** Semua 8 input diperiksa.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH04/defects.csv|defect,before,with_defect,repaired|exercise=RTL4-001}}

![Carry mengabaikan carry masuk](evidence/CH04/waves/RTL4-001_defect1.png)

#### RTL4-002: Parameterized ripple adder

**Result: PASS.** 131.584 pemeriksaan: setiap pasangan 4-bit dan 8-bit dengan carry masuk 0 dan 1.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH04/defects.csv|defect,before,with_defect,repaired|exercise=RTL4-002}}

![Rantai carry terputus ke bit 2: kegagalan pertama pada a=1, b=3](evidence/CH04/waves/RTL4-002_defect1.png)

#### RTL4-003: Shared add/subtract unit

**Result: PASS.** 1.182 pemeriksaan nilai batas ADD dan SUB, carry, borrow, dan overflow.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH04/defects.csv|defect,before,with_defect,repaired|exercise=RTL4-003}}

![Pengurangan tanpa +1: setiap selisih kurang satu](evidence/CH04/waves/RTL4-003_defect1.png)

#### RTL4-004: Shift/compare unit

**Result: PASS.** 1.675 pemeriksaan pengisian geser dan batas tanda.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH04/defects.csv|defect,before,with_defect,repaired|exercise=RTL4-004}}

![SRA yang mengisi dengan nol, bukan bit tanda](evidence/CH04/waves/RTL4-004_defect1.png)

#### RTL4-005: Complete EduRV-32 ALU

**Result: PASS.** 5.360 vektor model: semua nilai batas, 200 pasangan acak dengan seed per kode operasi, dan semua kode ilegal. Sintesis: 1.319 sel generik, 0 latch. Kedelapan cacat tercantum di 4.7.1.

![ALU yang benar: 1 + 7FFFFFFF menghasilkan 80000000 dengan overflow; er adalah hasil yang diharapkan](evidence/CH04/waves/RTL4-005 ALU_clean.png)

![ALU dengan carry terputus di bit 16: 1 + 7FFFFFFF menghasilkan 7FFF0000](evidence/CH04/waves/RTL4-005 ALU_defect1.png)

### 4.8.2 ISA Exercise Track: Connecting the ALU to RV32I

#### ISA4-001: Operation Mapping

**Result: PASS.** RV32I tidak memiliki SUBI; ADDI dengan immediate negatif melakukan pekerjaan yang sama.

| Instruksi | ALU | Operand B | Tanda berpengaruh | Status yang berguna |
|---|---|---|---|---|
| ADD, ADDI | ADD | Register, immediate | Tidak untuk bit hasil | Carry, overflow |
| SUB | SUB | Register | Tidak untuk bit hasil | Zero, carry, overflow |
| AND, ANDI | AND | Register, immediate | Tidak | Zero |
| OR, ORI | OR | Register, immediate | Tidak | Zero |
| XOR, XORI | XOR | Register, immediate | Tidak | Zero |
| SLL, SLLI | SLL | Register, immediate 5-bit | Tidak | Negative |
| SRL, SRLI | SRL | Register, immediate 5-bit | Tidak, diisi nol | Negative |
| SRA, SRAI | SRA | Register, immediate 5-bit | Ya, diisi bit tanda | Negative |
| SLT, SLTI | SLT | Register, immediate | Ya | Zero |
| SLTU, SLTIU | SLTU | Register, immediate | Tanpa tanda | Zero |

#### ISA4-002: SLT vs SLTU

**Result: PASS.**

| a | b | SLT | SLTU |
|---|---|---|---|
| FFFFFFFF | 00000001 | 1 | 0 |

SLT membaca a sebagai -1. SLTU membaca a sebagai 4294967295. Bitnya sama; hanya aturan perbandingannya yang berubah.

#### ISA4-003: Shift Amount

**Result: PASS.** b = 12345621 berakhir dengan 00001 (bit [4:0]), sehingga jumlah geser adalah 1. Sebanyak 27 bit atas diabaikan.

| a | SLL | SRL | SRA |
|---|---|---|---|
| 80000001 | 00000002 | 40000000 | C0000000 |
| 0000000F | 0000001E | 00000007 | 00000007 |

#### ISA4-004: Short ALU Trace

**Result: PASS.**

| Langkah | A | B | Hasil | Zero | Negative | Carry | Overflow |
|---|---|---|---|---|---|---|---|
| ADD | 00000005 | 00000007 | 0000000C | 0 | 0 | 0 | 0 |
| SUB | 0000000C | 00000002 | 0000000A | 0 | 0 | 1 | 0 |
| XOR | 0000000A | FFFFFFFF | FFFFFFF5 | 0 | 1 | 0 | 0 |
| SLTU | FFFFFFF5 | 00000010 | 00000000 | 1 | 0 | 0 | 0 |

## 4.9 Integrated Mini Project: Verified ALU Release Candidate

| Yang harus diserahkan | Status | Bukti |
|---|---|---|
| HDS | PASS | requirements/hds/HDS-CH04.md |
| Reference model | PASS | CH04/model/alu_model.py |
| RTL | PASS | CH04/rtl/edurv32_alu.sv |
| Directed suite, random suite, illegal suite | PASS | evidence/CH04/results.csv |
| Assertions | PASS | CH04/sva/alu_sva.sv |
| Defect campaign | PASS, 8 of 8 detected | evidence/CH04/defects.csv |
| Synthesis | PASS, no latch | evidence/CH04/results.csv |
| Evidence manifest | PASS | CH04/ip_manifest.md |
| Peer reproduction | PASS from a clean copy; second person OPEN | evidence/DAY1/clean_reproduction.log |

### 4.9.2 Engineering Decisions for the ALU Baseline

ADR-CH04-001: ADD dan SUB memakai satu adder 33-bit hasil inferensi. Bentuk fisik adder dipilih oleh tool sintesis, sehingga jalur kritis tidak dikendalikan di RTL. Status: proposed.

## 4.10 Misconception Repair

### 4.10.1 EduRV-32 Processor Progress

| Dari bab sebelumnya | Baru | Belum ada |
|---|---|---|
| Aturan desain kombinasional dan sekuensial | ALU 32-bit dengan sepuluh operasi dan flag status | Register file, decode |

### 4.10.2 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 4 of 23 Yes, 19 Not yet (CH04/confidence_check.md). Input 32-bit tidak dapat diuji seluruhnya, dan tidak ada hasil timing, FPGA, atau ASIC yang diklaim.
