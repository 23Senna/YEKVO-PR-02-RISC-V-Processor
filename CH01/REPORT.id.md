# Bab 1 - Dari Bit Menjadi Hardware (PR-D1.01)

**Tujuan.** Mengubah tegangan menjadi bit, bit menjadi angka, dan tabel kebenaran menjadi hardware yang teruji.

## 1.1 Pekerjaan yang diselesaikan

| Latihan | Pekerjaan | Hasil |
|---|---|---|
| NB01-001 | Penjelajah representasi angka | PASS |
| NB01-002 | Pembuat tabel kebenaran | PASS |
| RTL01-001 | Unit logika, semua pasangan input | PASS |
| RTL01-002 | Unit mask 32-bit | PASS |
| RTL01-003 | Lima kasus lebar dan tanda, semua 65.536 pasangan input | PASS |
| ISA01-001 sampai 003 | Penguraian word, field, perluasan tanda | PASS |
| Mini-project | Bitfield Inspector, 208 pasangan notebook/RTL | PASS |

## 1.2 Prediksi dan pengamatan

| Prediksi | Pengamatan |
|---|---|
| 1,4 V tidak dijamin; 0,1 dan 0,7 V adalah 0; 2,0 dan 3,2 V adalah 1 | Sesuai dengan batas VIL dan VIH |
| -13 dalam 8 bit adalah 11110011 | Sama |
| 15 + 1 menghasilkan 0; 7 + 1 menghasilkan -8 (empat bit) | Sama |
| Batas tanda yang salah hanya gagal pada 1000 | Sama |
| XOR yang diganti OR hanya gagal pada a=1, b=1 | Sama |
| Cacat mask hanya gagal saat bit atas dipilih | Kegagalan pertama pada word dan mask FFFFFFFF |

## 1.3 Tabel kebenaran dan diagram logika

| a | b | AND | OR | XOR | NOT a | NAND | NOR | XNOR |
|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 |
| 0 | 1 | 0 | 1 | 1 | 1 | 1 | 0 | 0 |
| 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 |
| 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 |

`execute_allowed` bernilai 1 hanya saat enable = 1, reset = 0, dan illegal = 0.

![Diagram logika: Bitfield Inspector (atas) dan unit logika (bawah)](evidence/CH01/captures/logic_diagram.png)

**Penalaran delay.** Setiap output unit logika kira-kira satu delay gerbang. Unit mask adalah satu gerbang ditambah pemilih operasi. Semua 32 bit bekerja paralel, sehingga lebar data tidak menambah kedalaman logika. Tidak ada tool timing yang dijalankan.

## 1.4 Word instruksi

| Word | [6:0] | [11:7] | [19:15] | [24:20] | [31:25] |
|---|---|---|---|---|---|
| 0x003100B3 | 0110011 | 00001 | 00010 | 00011 | 0000000 |
| 0xFFF28293 | 0010011 | 00101 | 00101 | 11111 | 1111111 |
| 0x00000013 | 0010011 | 00000 | 00000 | 00000 | 0000000 |

Nilai 12-bit 1111 1111 1101 adalah 4093 tanpa tanda, -3 bertanda, dan 0xFFFFFFFD setelah perluasan tanda.

## 1.5 Regresi

Perintah: `python3 common/scripts/run.py CH01`. Seed: 20261229.

![Regresi Bab 1](evidence/CH01/captures/regression.png)

## 1.6 PASS-FAIL-PASS

{{csv evidence/CH01/defects.csv|exercise,defect,before,with_defect,repaired}}

![XOR diganti OR pada unit logika](evidence/CH01/waves/RTL01-001_defect1.png)

![Cacat lebar mask pada Bitfield Inspector](evidence/CH01/waves/Bitfield Inspector_defect1.png)

## 1.7 Keputusan dan batasan

ADR-CH01-001: word disimpan sebagai pola 32-bit tanpa tanda, dan pembacaan bertanda hanya dipakai saat diperlukan.

Saat peninjauan, `execute_allowed` ternyata memakai nama input yang berbeda dari buku. Bagian ini sudah diperbaiki dan notebook dijalankan ulang.

Pengujian ini membuktikan fungsi yang tercantum dalam simulasi. Pengujian ini tidak membuktikan timing atau eksekusi instruksi.
