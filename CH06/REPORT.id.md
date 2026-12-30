# Bab 6 - Encoding dan Decode Instruksi (PR-D1.06)

**Tujuan.** Mengubah machine word 32-bit menjadi alamat register, immediate, dan operasi ALU yang benar.

## 6.1 Pekerjaan yang diselesaikan

| Latihan | Pekerjaan | Hasil |
|---|---|---|
| NB6-001 | Penjelajah field, 12 word | PASS |
| NB6-002 | Penyusunan ulang immediate, 25 kasus batas | PASS |
| NB6-003 | Oracle aritmetika, 2.048 kombinasi | PASS |
| NB6-004 | Empat ciri mutasi | PASS |
| RTL6-001 | Pengambil field, 672 word | PASS |
| RTL6-002 | Pembuat immediate, 767 kasus | PASS |
| RTL6-003 | Decoder OP, semua 1.024 kombinasi dan 126 opcode lain | PASS |
| RTL6-004 | Decoder OP-IMM, semua 1.024 kombinasi | PASS |
| RTL6-005 | Decode, register file, dan ALU, 700 uji bolak-balik acak | PASS |
| ISA6-001 sampai 005 | Decode manual, ADD ke SUB, batas tanda, enam format, pemeriksaan assembler | PASS |
| Mini-project | Bukti Machine Word ke ALU | PASS |

## 6.2 Decode manual 0x00C283B3

| Field | Bit | Biner | Nilai |
|---|---|---|---|
| funct7 | [31:25] | 0000000 | 0 |
| rs2 | [24:20] | 01100 | x12 |
| rs1 | [19:15] | 00101 | x5 |
| funct3 | [14:12] | 000 | 0 |
| rd | [11:7] | 00111 | x7 |
| opcode | [6:0] | 0110011 | OP |

Arti: add x7, x5, x12. Mengubah hanya bit 30 menghasilkan 0x40C283B3, sub x7, x5, x12.

## 6.3 Tabel decode dan diagram logika

| funct3 | funct7 | OP (0110011) | OP-IMM (0010011) | Kode ALU |
|---|---|---|---|---|
| 000 | 0000000 | ADD | ADDI (funct7 bebas) | 0 |
| 000 | 0100000 | SUB | Tidak ada SUBI | 1 |
| 111 | 0000000 | AND | ANDI (funct7 bebas) | 2 |
| 110 | 0000000 | OR | ORI (funct7 bebas) | 3 |
| 100 | 0000000 | XOR | XORI (funct7 bebas) | 4 |
| 001 | 0000000 | SLL | SLLI | 5 |
| 101 | 0000000 | SRL | SRLI | 6 |
| 101 | 0100000 | SRA | SRAI | 7 |
| 010 | 0000000 | SLT | SLTI (funct7 bebas) | 8 |
| 011 | 0000000 | SLTU | SLTIU (funct7 bebas) | 9 |

Semua fungsi lain dari kedua opcode ini ilegal. Opcode lain di sini tidak dinyatakan valid maupun ilegal.

![Diagram logika: machine word ke register file, decoder, dan ALU](evidence/CH06/captures/logic_diagram.png)

## 6.4 Satu word untuk setiap format

| Format | Contoh | Word | Immediate |
|---|---|---|---|
| R | add x7, x5, x12 | 00C283B3 | Tidak ada |
| I | addi x5, x6, -1 | FFF30293 | FFFFFFFF |
| S | sw x12, 8(x5) | 00C2A423 | 00000008 |
| B | beq x5, x12, +16 | 00C28863 | 00000010 |
| U | lui x7, 0x12345 | 123453B7 | 12345000 |
| J | jal x1, +2048 | 001000EF | 00000800 |

Field bit dari setiap word ditandai di CH06/answers.md.

## 6.5 Pemeriksaan silang dengan assembler

Word diprediksi dan di-commit lebih dulu, lalu dirakit dengan `-march=rv32i`. GNU assembler cocok dengan semua 10 prediksi dan dengan 600 instruksi acak. Assembler tidak berbagi kode dengan proyek ini, sehingga menjadi pemeriksaan independen paling kuat pada Hari 1.

![Word hasil prediksi dibandingkan dengan GNU assembler](evidence/CH06/captures/assembler.png)

## 6.6 Jejak machine word ke ALU

| Word | Instruksi | Data rs1 | Data rs2 | Kode ALU | Hasil |
|---|---|---|---|---|---|
| 00C283B3 | add x7, x5, x12 | 7 | 11 | 0 | 00000012 (18) |
| 40C283B3 | sub x7, x5, x12 | 7 | 11 | 1 | FFFFFFFC |
| 00C2F3B3 | and x7, x5, x12 | 7 | 11 | 2 | 00000003 |
| 00C2E3B3 | or x7, x5, x12 | 7 | 11 | 3 | 0000000F |
| 00C2C3B3 | xor x7, x5, x12 | 7 | 11 | 4 | 0000000C |
| 00C293B3 | sll x7, x5, x12 | 7 | 11 | 5 | 00003800 |
| 00C2A3B3 | slt x7, x5, x12 | 7 | 11 | 8 | 00000001 |
| 00B253B3 | srl x7, x4, x11 | 80000000 | 4 | 6 | 08000000 |
| 40B253B3 | sra x7, x4, x11 | 80000000 | 4 | 7 | F8000000 |

![GTKWave: machine word memilih operasi ALU](evidence/CH06/captures/gtkwave_word_to_alu.png)

rd hanya informasi. Tidak ada yang ditulis kembali ke register pada bab ini.

## 6.7 Coverage

{{csv evidence/CH06/decode_coverage.csv}}

## 6.8 Regresi

Perintah: `python3 common/scripts/run.py CH06`. Seed: 20261229.

![Regresi Bab 6](evidence/CH06/captures/regression.png)

## 6.9 PASS-FAIL-PASS

{{csv evidence/CH06/defects.csv|exercise,defect,before,with_defect,repaired}}

![SUB di-decode sebagai ADD: word 40C283B3 menghasilkan kode 0](evidence/CH06/waves/RTL6-005 Slice_defect1.png)

![Immediate B tanpa bit instruksi 7](evidence/CH06/waves/RTL6-002_defect1.png)

## 6.10 Keputusan, temuan, dan batasan

- ADR-CH06-001: valid dan illegal hanya menjelaskan instruksi OP dan OP-IMM.
- Lint pertama memberi peringatan bahwa pembuat immediate tidak memakai bit [6:0]. Ini memang disengaja, karena opcode tidak pernah membawa bit immediate. Hal ini sekarang dijelaskan di RTL.
- Load, store, branch, jump, write-back, dan program counter belum diimplementasikan.
