# Bab 4 - Arithmetic Logic Unit (PR-D1.04)

**Tujuan.** Membuat ALU 32-bit untuk EduRV-32 dan menunjukkan bahwa pengujiannya dapat menolak kesalahan aritmetika yang realistis.

## 4.1 Pekerjaan yang diselesaikan

| Latihan | Pekerjaan | Hasil |
|---|---|---|
| NB4-001 | Penjumlahan dan pengurangan, semua pasangan untuk lebar 2 sampai 8 | PASS |
| NB4-002 | Model ALU independen, 21 unit test | PASS |
| NB4-003 | Rantai carry 4-bit yang benar dan yang rusak | PASS |
| NB4-004 | Kelompok carry dan overflow | PASS |
| RTL4-001 | Full adder, semua 8 input | PASS |
| RTL4-002 | Ripple adder, semua pasangan 4-bit dan 8-bit | PASS |
| RTL4-003 | Unit tambah/kurang bersama | PASS |
| RTL4-004 | Unit geser dan banding | PASS |
| RTL4-005 | ALU lengkap, 5.360 vektor model | PASS |
| ISA4-001 sampai 004 | Pemetaan, SLT/SLTU, jumlah geser, jejak | PASS |
| Mini-project | Kandidat rilis ALU yang terverifikasi | PASS |

## 4.2 Spesifikasi dan diagram logika ALU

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

Carry adalah carry keluar dari adder; untuk SUB, 1 berarti tidak ada borrow. Carry dan overflow bernilai 0 untuk semua operasi lain.

![Diagram logika ALU: ADD dan SUB memakai satu adder bersama](evidence/CH04/captures/logic_diagram.png)

## 4.3 Prediksi dan pengamatan

| Kasus | Hasil prediksi dan pengamatan | Carry | Overflow |
|---|---|---|---|
| FFFFFFFF + 1 | 00000000 | 1 | 0 |
| 7FFFFFFF + 1 | 80000000 | 0 | 1 |
| 80000000 - 1 | 7FFFFFFF | 1 | 1 |
| 0 - 1 | FFFFFFFF | 0 | 0 |

Prediksi lain juga sesuai: SLT dan SLTU dari FFFFFFFF dan 1 menghasilkan 1 dan 0, dan rantai carry yang terputus gagal pada 96 dari 256 pasangan, pertama pada a=1, b=3, selalu kurang 4.

## 4.4 Carry dibandingkan overflow (penjumlahan 4-bit)

| Carry | Overflow | Pasangan dari 256 | Contoh |
|---|---|---|---|
| 0 | 0 | 108 | 4 + 2 = 6 |
| 0 | 1 | 28 | 5 + 7 = 12, bertanda -4 |
| 1 | 0 | 84 | 12 + 6 = 2, bertanda -4 + 6 = 2 |
| 1 | 1 | 36 | 10 + 11 = 5, bertanda -6 + -5 = 5 |

Setiap flag dapat bernilai 1 tanpa yang lain, sehingga keduanya tidak dapat saling menggantikan.

## 4.5 Jejak ALU (ISA4-004)

| Langkah | A | B | Hasil |
|---|---|---|---|
| ADD | 00000005 | 00000007 | 0000000C |
| SUB | 0000000C | 00000002 | 0000000A |
| XOR | 0000000A | FFFFFFFF | FFFFFFF5 |
| SLTU | FFFFFFF5 | 00000010 | 00000000 |

## 4.6 Regresi

Perintah: `python3 common/scripts/run.py CH04`. Seed: 20261229, 200 pasangan acak per kode operasi ditambah semua nilai batas.

![Regresi Bab 4](evidence/CH04/captures/regression.png)

Sintesis dengan Yosys: 1.319 sel generik untuk ALU, 0 latch.

## 4.7 PASS-FAIL-PASS

{{csv evidence/CH04/defects.csv|exercise,defect,before,with_defect,repaired}}

Kedelapan cacat yang diminta buku ada pada baris RTL4-005.

![ALU dengan carry terputus di bit 16: 1 + 7FFFFFFF menghasilkan 7FFF0000](evidence/CH04/waves/RTL4-005 ALU_defect1.png)

![SRA yang mengisi dengan nol, bukan bit tanda](evidence/CH04/waves/RTL4-004_defect1.png)

## 4.8 Kandidat rilis

| Hal | Status |
|---|---|
| Spesifikasi, model, RTL, pengujian, assertion, cacat, sintesis | Lengkap, tercantum di CH04/ip_manifest.md |
| Catatan keputusan | ADR-CH04-001: adder hasil inferensi |
| Pengulangan dari salinan bersih | Lihat bagian penutup Hari 1 |
| Peninjauan oleh orang kedua | TERBUKA |

**Batasan.** Input 32-bit tidak dapat diuji seluruhnya. Tidak ada hasil timing, FPGA, atau ASIC yang diklaim.
