# Chapter 6: Instruction Encoding and Decode (PR-D1.06)

## 6.1 A 32-Bit Word That Suddenly Means Something

### 6.1.2 Notice and Predict: Stable Register Positions

Diprediksi dan di-commit sebelum pengujian. 

| Word atau instruksi | Prediksi | Pengamatan |
|---|---|---|
| 0x00C283B3 | rd 7, rs1 5, rs2 12: add x7, x5, x12 | Sama |
| ADD menjadi SUB | Hanya bit 30 yang berubah: 0x40C283B3 | Sama |
| addi x5, x0, -2048 | 0x80000293, immediate FFFFF800 | Sama |

Posisi rs1 dan rs2 tetap sama pada format R, S, dan B, sehingga register file dapat dibaca sebelum decode selesai seluruhnya.

## 6.3 Current Component Architecture

![Diagram logika: field instruksi, decoder, register file, dan ALU](evidence/CH06/captures/logic_diagram.png)

### 6.3.1 Compact Hardware Design Specification

| Blok | Aturan |
|---|---|
| Pengambil field | Enam potongan tetap dari word |
| Pembentuk immediate | I, S, B, U, dan J; tanda berasal dari bit 31; B dan J memiliki bit 0 = 0 |
| Decoder aritmetika | OP dan OP-IMM yang sah menghasilkan valid = 1; yang salah bentuk menghasilkan illegal = 1; opcode lain menghasilkan 0 dan 0 |

Semua 15 kebutuhan beserta pengujian dan assertion: requirements/hds/HDS-CH06.md.

## 6.4 Arithmetic Decode Must Preserve the Frozen ALU Map

### 6.4.1 R-Type OP Decode

Opcode 0110011. Semua pasangan funct7 dan funct3 yang lain ilegal.

| funct7 | funct3 | Instruksi | Kode ALU |
|---|---|---|---|
| 0000000 | 000 | ADD | 0 |
| 0100000 | 000 | SUB | 1 |
| 0000000 | 001 | SLL | 5 |
| 0000000 | 010 | SLT | 8 |
| 0000000 | 011 | SLTU | 9 |
| 0000000 | 100 | XOR | 4 |
| 0000000 | 101 | SRL | 6 |
| 0100000 | 101 | SRA | 7 |
| 0000000 | 110 | OR | 3 |
| 0000000 | 111 | AND | 2 |

### 6.4.2 I-Type OP-IMM Decode

Opcode 0010011. Bit [31:25] hanya diperiksa untuk operasi geser; selain itu bit tersebut bagian dari immediate.

| [31:25] | funct3 | Instruksi | Kode ALU |
|---|---|---|---|
| Apa pun | 000 | ADDI | 0 |
| Apa pun | 010 | SLTI | 8 |
| Apa pun | 011 | SLTIU | 9 |
| Apa pun | 100 | XORI | 4 |
| Apa pun | 110 | ORI | 3 |
| Apa pun | 111 | ANDI | 2 |
| 0000000 | 001 | SLLI | 5 |
| 0000000 | 101 | SRLI | 6 |
| 0100000 | 101 | SRAI | 7 |

## 6.5 Independent Python Instruction Model

### 6.5.1 Reference Experiment: Decode the Anchor Word

| Output untuk 0x00C283B3 | Nilai |
|---|---|
| opcode | 0110011 |
| rd, rs1, rs2 | 7, 5, 12 |
| funct3, funct7 | 000, 0000000 |
| valid, illegal | 1, 0 |
| Operand B adalah immediate | 0 |
| Kode ALU | 0 (ADD) |

## 6.6 Randomized Round-Trip Thinking

700 instruksi acak dengan seed dibentuk dari field yang dipilih, dilewatkan ke RTL, lalu dibandingkan dengan field tersebut. Tidak ada perbedaan. Seed: 20261229.

### 6.6.1 Assertions and Decode Invariants

| Assertion | Aturan |
|---|---|
| a_opcode, a_rd, a_funct3, a_rs1, a_rs2, a_funct7 | Setiap field sama dengan potongan tetapnya |
| a_sign | Immediate I, S, B, dan J menyalin tanda dari bit 31 |
| a_aligned | Immediate B dan J berakhir dengan 0 |
| a_safe | Jenis immediate ilegal menghasilkan 0 |
| a_exclusive | valid dan illegal tidak pernah sama-sama 1 |
| a_other | Opcode lain tidak valid dan tidak illegal |
| a_no_subi | Instruksi immediate tidak pernah menghasilkan SUB |
| a_frozen | Kode ALU tetap di antara 0 sampai 9 |

### 6.6.2 Functional Coverage Thinking

{{csv evidence/CH06/decode_coverage.csv}}

### 6.6.3 Defect Injection: Make Decode Lie, Then Catch It

Kesembilan cacat yang diminta buku disuntikkan dan ditemukan. Hasil PASS-FAIL-PASS masing-masing tercantum di latihan RTL terkait pada 6.8.3.

| Cacat yang diminta | Ditemukan di |
|---|---|
| rs1 dari [24:20]; rd dari potongan yang salah | RTL6-001 |
| Immediate B kehilangan bit 7; nol terendah hilang; perluasan tanda hilang | RTL6-002 |
| SUB menjadi ADD; SRA menjadi SRL; LOAD ditandai ilegal | RTL6-003 |
| SLLI yang salah bentuk diterima | RTL6-004 |

## 6.7 A Representative Root-Cause Record

| Hal | SUB didecode sebagai ADD |
|---|---|
| Teramati | rd, rs1, dan rs2 benar, kode ALU ADD |
| Seharusnya | Kode ALU SUB |
| Pemicu | 0x40C283B3 |
| Akar masalah | funct7 diabaikan saat funct3 = 000 |
| Kebutuhan yang dilanggar | HDS-DEC-011 |
| Perbaikan | Decode setiap pasangan funct7 dan funct3 yang sah |
| Regresi | PASS |

### 6.7.1 Integrating One Decoded Instruction with Chapters 5 and 4

Dengan x5 = 7 dan x12 = 11, word 0x00C283B3 membaca 7 dan 11, lalu ALU menghasilkan 18. rd = 7 hanya berupa informasi: belum ada penulisan kembali. File Bab 4 dan 5 tidak diubah.

## 6.8 Exercise Execution Standard: From Instruction Bits to Evidence

### 6.8.2 Notebook Exercise Track

#### NB6-001: Field Explorer

**Result: PASS.** 12 word dipecah menjadi field. Mengubah satu field hanya mengubah field tersebut (evidence/CH06/nb6_001_fields.csv).

| Word | Format | opcode | rd | funct3 | rs1 | rs2 | funct7 |
|---|---|---|---|---|---|---|---|
| 0x00C283B3 | R (add) | 51 | 7 | 0 | 5 | 12 | 0 |
| 0x40C283B3 | R (sub) | 51 | 7 | 0 | 5 | 12 | 32 |
| 0xFFF30293 | I (addi) | 19 | 5 | 0 | 6 | 31 | 127 |
| 0x00C2A423 | S (sw) | 35 | 8 | 2 | 5 | 12 | 0 |
| 0x00C28863 | B (beq) | 99 | 16 | 0 | 5 | 12 | 0 |
| 0x123453B7 | U (lui) | 55 | 7 | 5 | 8 | 3 | 9 |
| 0x001000EF | J (jal) | 111 | 1 | 0 | 0 | 1 | 0 |

Untuk format yang tidak memiliki suatu field, angkanya hanya bagian dari immediate dan tidak berarti register.

#### NB6-002: Immediate Reconstruction

**Result: PASS.** 25 kasus batas, lima untuk setiap format. Nilai terendah dan tertinggi:

| Format | Terendah | Tertinggi |
|---|---|---|
| I | -2048 = FFFFF800 | 2047 = 000007FF |
| S | -2048 = FFFFF800 | 2047 = 000007FF |
| B | -4096 = FFFFF000 | 4094 = 00000FFE |
| U | 00000000 | FFFFF000 |
| J | -1048576 = FFF00000 | 1048574 = 000FFFFE |

#### NB6-003: Arithmetic Oracle

**Result: PASS.** Oracle menulis satu baris untuk setiap pasangan funct7 dan funct3 (1.024 pasangan) dari OP dan OP-IMM.

| Keluarga | Sah | Ilegal |
|---|---|---|
| OP | 10 | 1014 |
| OP-IMM | 771 | 253 |
| Sembilan keluarga lain | 0 | 0 |

#### NB6-004: Mutation Signatures

**Result: PASS.** Word terkecil yang menunjukkan setiap cacat:

| Cacat | Word | Benar | Yang cacat | Diperbaiki |
|---|---|---|---|---|
| rs1 dari [24:20] | 00008033 | 00000001 | 00000000 | PASS |
| Bit immediate B tertukar | 000000E3 | 00000800 | 00000400 | PASS |
| SUB didecode sebagai ADD | 40000033 | 00000001 | 00000000 | PASS |
| Perluasan tanda I hilang | 80000013 | FFFFF800 | 00000800 | PASS |

### 6.8.3 RTL Exercise Track

Perintah: `python3 common/scripts/run.py CH06`. Seed: 20261229.

![Regresi Bab 6](evidence/CH06/captures/regression.png)

#### RTL6-001: Field Extractor

**Result: PASS.** 4.032 pemeriksaan pada 672 word.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH06/defects.csv|defect,before,with_defect,repaired|exercise=RTL6-001}}

![rs1 diambil dari [24:20]: 12, bukan 5](evidence/CH06/waves/RTL6-001_defect1.png)

#### RTL6-002: Immediate Generator

**Result: PASS.** 767 immediate dari kelima format, dibandingkan dengan oracle notebook (evidence/CH06/imm_crosscheck.csv).

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH06/defects.csv|defect,before,with_defect,repaired|exercise=RTL6-002}}

![Immediate B tanpa bit 7 dari instruksi](evidence/CH06/waves/RTL6-002_defect1.png)

#### RTL6-003: OP Arithmetic Decoder

**Result: PASS.** 5.056 pemeriksaan: semua 1.024 kombinasi OP dan semua 126 opcode lain.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH06/defects.csv|defect,before,with_defect,repaired|exercise=RTL6-003}}

![SUB didecode sebagai ADD](evidence/CH06/waves/RTL6-003_defect1.png)

#### RTL6-004: OP-IMM Arithmetic Decoder

**Result: PASS.** Semua 1.024 kombinasi OP-IMM.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH06/defects.csv|defect,before,with_defect,repaired|exercise=RTL6-004}}

![SLLI yang salah bentuk diterima](evidence/CH06/waves/RTL6-004_defect1.png)

#### RTL6-005: Decode + Register File + ALU Slice

**Result: PASS.** 753 siklus, termasuk 700 instruksi acak.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH06/defects.csv|defect,before,with_defect,repaired|exercise=RTL6-005 Slice}}

![SUB didecode sebagai ADD pada slice](evidence/CH06/waves/RTL6-005 Slice_defect1.png)

## 6.9 ISA Exercise Track: Read the Bits, Not the Mnemonic

#### ISA6-001: Decode 0x00C283B3

**Result: PASS.**

| Field | Bit | Biner | Nilai |
|---|---|---|---|
| funct7 | [31:25] | 0000000 | 0 |
| rs2 | [24:20] | 01100 | x12 |
| rs1 | [19:15] | 00101 | x5 |
| funct3 | [14:12] | 000 | 0 |
| rd | [11:7] | 00111 | x7 |
| opcode | [6:0] | 0110011 | OP |

Arti: add x7, x5, x12.

#### ISA6-002: Make ADD Become SUB

**Result: PASS.** Hanya bit 30 yang berubah. rd, rs1, dan rs2 tetap sama.

| Word | funct7 | Arti |
|---|---|---|
| 0x00C283B3 | 0000000 | add x7, x5, x12 |
| 0x40C283B3 | 0100000 | sub x7, x5, x12 |

#### ISA6-003: Immediate Sign Boundary

**Result: PASS.**

| Instruksi | Word | Bit 31 | Immediate |
|---|---|---|---|
| addi x5, x0, 2047 | 7FF00293 | 0 | 000007FF |
| addi x5, x0, 2046 | 7FE00293 | 0 | 000007FE |
| addi x5, x0, -2047 | 80100293 | 1 | FFFFF801 |
| addi x5, x0, -2048 | 80000293 | 1 | FFFFF800 |

#### ISA6-004: R, I, S, B, U, J Field Sketch

**Result: PASS.**

| Format | Contoh | Word | Field dari bit 31 ke bit 0 |
|---|---|---|---|
| R | add x7, x5, x12 | 00C283B3 | funct7 0000000, rs2 01100, rs1 00101, funct3 000, rd 00111, opcode 0110011 |
| I | addi x5, x6, -1 | FFF30293 | imm[11:0] 111111111111, rs1 00110, funct3 000, rd 00101, opcode 0010011 |
| S | sw x12, 8(x5) | 00C2A423 | imm[11:5] 0000000, rs2 01100, rs1 00101, funct3 010, imm[4:0] 01000, opcode 0100011 |
| B | beq x5, x12, +16 | 00C28863 | imm[12] 0, imm[10:5] 000000, rs2 01100, rs1 00101, funct3 000, imm[4:1] 1000, imm[11] 0, opcode 1100011 |
| U | lui x7, 0x12345 | 123453B7 | imm[31:12] 00010010001101000101, rd 00111, opcode 0110111 |
| J | jal x1, +2048 | 001000EF | imm[20] 0, imm[10:1] 0000000000, imm[11] 1, imm[19:12] 00000000, rd 00001, opcode 1101111 |

#### ISA6-005: The Assembler Is a Cross-Check, Not the Oracle

**Result: PASS.** srai x10, x11, 4 diprediksi dengan tangan sebagai 0x4045D513, dan assembler memberikan word yang sama. Sebanyak 610 dari 610 instruksi hasil assembler juga cocok dengan oracle notebook.

![Pemeriksaan silang dengan assembler](evidence/CH06/captures/assembler.png)

### 6.9.1 Integrated Mini Project: Machine Word to ALU Evidence

**Result: PASS.** Jejak machine word ke ALU:

| Word | rs1, rs2 | Data rs1 | Data rs2 | Operasi ALU | Hasil | valid, illegal |
|---|---|---|---|---|---|---|
| 00C283B3 | x5, x12 | 00000007 | 0000000B | 0 (ADD) | 00000012 | 1, 0 |
| 40C283B3 | x5, x12 | 00000007 | 0000000B | 1 (SUB) | FFFFFFFC | 1, 0 |
| 00C2F3B3 | x5, x12 | 00000007 | 0000000B | 2 (AND) | 00000003 | 1, 0 |
| 00C2E3B3 | x5, x12 | 00000007 | 0000000B | 3 (OR) | 0000000F | 1, 0 |
| 00C2C3B3 | x5, x12 | 00000007 | 0000000B | 4 (XOR) | 0000000C | 1, 0 |
| 00C293B3 | x5, x12 | 00000007 | 0000000B | 5 (SLL) | 00003800 | 1, 0 |
| 00C2D3B3 | x5, x12 | 00000007 | 0000000B | 6 (SRL) | 00000000 | 1, 0 |
| 40C2D3B3 | x5, x12 | 00000007 | 0000000B | 7 (SRA) | 00000000 | 1, 0 |
| 00C2A3B3 | x5, x12 | 00000007 | 0000000B | 8 (SLT) | 00000001 | 1, 0 |
| 00C2B3B3 | x5, x12 | 00000007 | 0000000B | 9 (SLTU) | 00000001 | 1, 0 |
| 00B253B3 | x4, x11 | 80000000 | 00000004 | 6 (SRL) | 08000000 | 1, 0 |
| 40B253B3 | x4, x11 | 80000000 | 00000004 | 7 (SRA) | F8000000 | 1, 0 |
| 02C283B3 | x5, x12 | 00000007 | 0000000B | 0 | 00000012 | 0, 1 |

Semua 40 baris: evidence/CH06/word_to_alu_trace.csv. Hasil hanya dipakai jika valid = 1.

![GTKWave: machine word memilih operasi ALU](evidence/CH06/captures/gtkwave_word_to_alu.png)

| Yang harus diserahkan | Status | Bukti |
|---|---|---|
| Instruction oracle | PASS | CH06/model |
| Field extractor RTL | PASS | CH06/rtl/edurv32_instruction_fields.sv |
| Immediate generator RTL | PASS | CH06/rtl/edurv32_imm_gen.sv |
| Arithmetic decoder RTL | PASS | CH06/rtl/edurv32_alu_decode.sv |
| Register-file setup | PASS, written before use, no reset assumed | CH06/tb |
| R-type integration | PASS | CH06/rtl/edurv32_decode_slice.sv |
| Directed suite | PASS | evidence/CH06/word_to_alu_trace.csv |
| Mutation campaign | PASS, 13 of 13 detected | evidence/CH06/defects.csv |
| Evidence manifest | PASS | CH06/ip_manifest.md |
| Peer reproduction | PASS from a clean copy; second person OPEN | evidence/DAY1/clean_reproduction.log |

### 6.9.3 Engineering Decisions for the Decode Baseline

ADR-CH06-001: valid berarti instruksi OP atau OP-IMM yang sah, dan illegal berarti yang salah bentuk. Opcode lain menghasilkan 0 dan 0, karena mungkin sah untuk unit lain. Status: accepted.

## 6.10 Misconception Repair

### 6.10.2 EduRV-32 Processor Progress

| Dari bab sebelumnya | Baru | Belum ada |
|---|---|---|
| Register file dan ALU, tidak berubah | Pengambil field, pembentuk immediate, decoder aritmetika | Program counter, pemilih operand B, write-back, memori, unit kontrol |

### 6.10.3 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 4 of 22 Yes, 18 Not yet (CH06/confidence_check.md). Instruksi immediate sudah didecode, tetapi belum sampai ke ALU.
