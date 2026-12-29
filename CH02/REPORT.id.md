# Bab 2 - Logika Kombinasional (PR-D1.02)

**Tujuan.** Membuat blok pemilihan, decode, prioritas, dan perbandingan yang dibutuhkan prosesor, tanpa memori.

## 2.1 Pekerjaan yang diselesaikan

| Latihan | Pekerjaan | Hasil |
|---|---|---|
| NB02-001 | Penjelajah mux dan decoder, vektor diekspor | PASS |
| NB02-002 | Pemeriksa kesetaraan Boolean | PASS |
| NB02-003 | Penaksir jalur kritis | PASS |
| RTL02-001 | Mux berparameter dengan 2, 3, dan 4 sumber | PASS |
| RTL02-002 | Decoder 5-ke-32, semua 32 indeks | PASS |
| RTL02-003 | Priority encoder 8 input, semua 256 pola | PASS |
| RTL02-004 | Pembanding bertanda dan tanpa tanda, 345 pasangan | PASS |
| ISA02-001 sampai 003 | Pola opcode, penyaluran field, pilihan perluasan | PASS |
| Mini-project | Instruction Field Router, 384 pasangan notebook/RTL | PASS |

## 2.2 Prediksi dan pengamatan

| Prediksi | Pengamatan |
|---|---|
| Decoder yang bergeser satu gagal pertama pada indeks 0, dan pada semua indeks | Sama |
| Prioritas terbalik gagal pertama pada request 00000011 | Sama |
| Perbandingan bertanda yang hilang gagal pertama pada a = 0, b = 80000000 | Sama |
| Alias decoder hanya gagal pada indeks 31 | Sama |
| AND empat input secara seri perlu 3 delay gerbang, pohon seimbang 2 | Sama |
| Penyederhanaan salah a + c berbeda dari ab + c pada a=1, b=0, c=0 | Sama |

## 2.3 Diagram logika field router

![Diagram logika field router](evidence/CH02/captures/field_router.png)

## 2.4 Kontrak

| Blok | Aturan untuk input ilegal atau kosong |
|---|---|
| Mux | Selektor tanpa sumber menghasilkan 0 dan sebuah tanda. Parameter yang salah menghentikan elaborasi. |
| Decoder | Jika dinonaktifkan, semua output nol |
| Priority encoder | Request 7 paling tinggi. Tanpa request, valid = 0 |
| Field router | Selektor 11 menghasilkan field 0, tanpa jalur decode, dan illegal = 1 |

## 2.5 Pola opcode

| Word | Bit [6:0] |
|---|---|
| 0x003100B3 | 0110011 |
| 0x00012083 | 0000011 |
| 0x00112223 | 0100011 |
| 0x00000013 | 0010011 |

Keempat pola berbeda, sehingga decoder dapat mengubah masing-masing menjadi jalur kontrol sendiri.

## 2.6 Regresi

Perintah: `python3 common/scripts/run.py CH02`. Seed: 20261229.

![Regresi Bab 2](evidence/CH02/captures/regression.png)

## 2.7 PASS-FAIL-PASS

{{csv evidence/CH02/defects.csv|exercise,defect,before,with_defect,repaired}}

![Prioritas terbalik: request 00000011 menghasilkan indeks 0, bukan 1](evidence/CH02/waves/RTL02-003_defect1.png)

![rs1 dan rs2 tertukar pada field router](evidence/CH02/waves/Field Router_defect1.png)

## 2.8 Keputusan dan batasan

ADR-CH02-001: selektor ilegal memaksa output nol dan menyalakan tanda kesalahan, karena indeks 0 sendiri adalah register yang sah.

Angka delay adalah nilai satuan untuk belajar. Tidak ada tool timing yang dijalankan, dan router tidak mengeksekusi instruksi apa pun.
