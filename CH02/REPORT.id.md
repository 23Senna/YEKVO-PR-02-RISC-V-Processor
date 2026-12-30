# Chapter 2: Combinational Logic: Building Paths Without Memory (PR-D1.02)

## 2.1 From Primitive Gates to Processor Paths

### 2.1.1 Notice and Predict: Which Input Reaches the Output?

Diprediksi dan di-commit sebelum pengujian. 

| Register | Immediate | Pemilihan | Output yang diprediksi |
|---|---|---|---|
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 1 |
| Nilai sama | Nilai sama | Apa pun | Nilai yang sama; pemilihan tidak terlihat |
| Berbeda | Berbeda | Berubah | Berpindah ke nilai lain setelah delay dan dapat glitch |

## 2.5 Combinational Block HDS: What Must Be Explicit

HDS lengkap ada di requirements/hds/HDS-CH02.md. Perilaku untuk input ilegal atau kosong:

| Blok | Aturan |
|---|---|
| Mux | Selektor tanpa sumber menghasilkan 0 dan sebuah tanda; parameter yang salah menghentikan elaborasi |
| Decoder | Jika dinonaktifkan, semua output nol |
| Priority encoder | Request 7 paling tinggi; tanpa request, valid = 0 |
| Field router | Selektor 11 menghasilkan field 0, tanpa jalur decode, dan illegal = 1 |

## 2.6 Notebook Exercise Track

#### NB02-001: Multiplexer and Decoder Explorer

**Result: PASS.** Selektor 0, 1, 2, 3 mengembalikan sumber 0, 1, 2, 3 sesuai prediksi.

| Pemeriksaan | Hasil |
|---|---|
| Decoder aktif selalu one-hot, N = 1 sampai 5 | Terpenuhi |
| Decoder nonaktif selalu nol, N = 1 sampai 5 | Terpenuhi |
| Cacat: bergeser satu | Kegagalan pertama pada indeks 0; semua 32 indeks gagal |
| Vektor yang diekspor untuk RTL | 384 vektor router dan 345 vektor pembanding, seed 20261229 |

#### NB02-002: Boolean Simplification Checker

**Result: PASS.**

| Perbandingan dengan bentuk kanonik | Hasil |
|---|---|
| ab + c | Setara untuk semua 8 input |
| a + c (sengaja salah) | Contoh penyangkal a=1, b=0, c=0: kanonik 0, bentuk salah 1 |

#### NB02-003: Critical-Path Estimator

**Result: PASS.** Delay adalah nilai satuan untuk belajar, bukan data gerbang nyata.

| Rangkaian | Total delay | Jalur kritis |
|---|---|---|
| AND empat input secara seri | 3 | a, g1, g2, g3 |
| Pohon seimbang | 2 | a, g1, g3 |
| Field router (ilustrasi) | 7 | sel, compare, and-or, decode |

### 2.6.1 RTL Exercise Track

Perintah: `python3 common/scripts/run.py CH02`. Seed: 20261229.

![Regresi Bab 2](evidence/CH02/captures/regression.png)

#### RTL02-001: Parameterized Multiplexer

**Result: PASS.** 2.460 pemeriksaan dengan 2, 3, dan 4 sumber. Pengaturan yang tidak didukung (1 atau 17 sumber, lebar 0) berhenti saat elaborasi.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH02/defects.csv|defect,before,with_defect,repaired|exercise=RTL02-001}}

![Pemetaan selektor terbalik](evidence/CH02/waves/RTL02-001_defect1.png)

#### RTL02-002: Register-Select Decoder

**Result: PASS.** 2.368 pemeriksaan: semua 32 indeks, aktif dan nonaktif. Dua assertion memeriksa nol saat nonaktif dan one-hot saat aktif.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH02/defects.csv|defect,before,with_defect,repaired|exercise=RTL02-002}}

![Alias decoder: indeks 31 mengaktifkan jalur 30](evidence/CH02/waves/RTL02-002_defect1.png)

#### RTL02-003: Eight-Input Priority Encoder

**Result: PASS.** Semua 256 pola request diperiksa. Bit 7 memiliki prioritas tertinggi.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH02/defects.csv|defect,before,with_defect,repaired|exercise=RTL02-003}}

![Prioritas terbalik: request 00000011 menghasilkan indeks 0, bukan 1](evidence/CH02/waves/RTL02-003_defect1.png)

#### RTL02-004: Signed and Unsigned Comparator

**Result: PASS.** 345 pasangan: semua kombinasi 00000000, 00000001, 7FFFFFFF, 80000000, dan FFFFFFFF, serta pasangan acak dengan seed.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH02/defects.csv|defect,before,with_defect,repaired|exercise=RTL02-004}}

![Perbandingan bertanda hilang: kegagalan pertama pada a = 00000000, b = 80000000](evidence/CH02/waves/RTL02-004_defect1.png)

### 2.6.2 ISA Exercise Track: Bits Become Routed Fields

#### ISA02-001: Opcode Pattern Preview

**Result: PASS.**

| Word | Bits [6:0] | Kategori one-hot |
|---|---|---|
| 0x003100B3 | 0110011 | 0001 |
| 0x00012083 | 0000011 | 1000 |
| 0x00112223 | 0100011 | 0010 |
| 0x00000013 | 0010011 | 0100 |

Keempat pola berbeda, tidak ada yang sama. Decoder membandingkan tujuh bit itu dengan setiap pola yang dikenal dan mengaktifkan satu jalur per kategori.

#### ISA02-002: Register-Field Routing

**Result: PASS.** Selektor menyalin satu field ke output. Word tetap sama untuk setiap pemilihan.

| Word | [19:15] | [24:20] | [11:7] | Word tidak berubah |
|---|---|---|---|---|
| 0x003100B3 | 2 | 3 | 1 | Ya |
| 0x00012083 | 2 | 0 | 1 | Ya |
| 0x00112223 | 2 | 1 | 4 | Ya |
| 0x00000013 | 0 | 0 | 0 | Ya |

#### ISA02-003: Immediate Source Selection Preview

**Result: PASS.**

| Pemilihan | Pembacaan FFD (12 bit) | Nilai 32-bit |
|---|---|---|
| 0 | Diperluas dengan nol | 00000FFD |
| 1 | Diperluas dengan tanda | FFFFFFFD |

Ke-12 bit yang tersimpan sama untuk keduanya. Jenis instruksi menentukan mana yang diperlukan, sehingga logika kontrol harus menggerakkan pemilihan ini.

## 2.7 Integrated Mini Project: Instruction Field Router

**Result: PASS.**

| Komponen | Hasil |
|---|---|
| Notebook | Field, output selektor, output one-hot, dan selektor ilegal dimodelkan; vektor diekspor |
| RTL | Tiga field 5-bit, selektor 2-bit, field terpilih, output one-hot 32-bit, tanda ilegal |
| ISA | Posisi rs1, rs2, dan rd dari word contoh dihubungkan ke router |
| Verification | 384 pasangan notebook dan RTL, semua selektor, semua 32 indeks, 0 perbedaan (evidence/CH02/router_crosscheck.csv) |

![Diagram logika field router](evidence/CH02/captures/field_router.png)

![Field router yang benar: selektor 0, 1, dan 2 menghasilkan rs1, rs2, dan rd; selektor 3 ilegal](evidence/CH02/waves/Field Router_clean.png)

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH02/defects.csv|defect,before,with_defect,repaired|exercise=Field Router}}

![rs1 dan rs2 tertukar pada field router](evidence/CH02/waves/Field Router_defect1.png)

**Keputusan engineering ADR-CH02-001:** selektor ilegal memaksa output nol dan menyalakan tanda kesalahan. Status: accepted.

### 2.7.1 Reusable-IP Package for the Chapter

CH02/ip_manifest.md mencantumkan revisi, parameter, hash, pengujian, assertion, cacat, status sintesis, dan batasan kelima blok.

## 2.8 Engineering Decision: Safe Default or Error Visibility?

Keduanya dipakai: output aman ditambah tanda kesalahan yang jelas. Nol saja tidak cukup, karena indeks 0 adalah register yang sah. Biayanya satu output tambahan.

### 2.8.2 EduRV-32 Processor Progress

| Dari bab sebelumnya | Baru | Belum ada |
|---|---|---|
| Gerbang dan field bit | Mux, decoder, priority encoder, pembanding, field router | Penyimpanan, aritmetika |

## 2.9 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 3 of 22 Yes, 19 Not yet (CH02/confidence_check.md). Angka delay adalah nilai untuk belajar, tidak ada tool timing yang dijalankan, dan router tidak mengeksekusi instruksi.
