# Chapter 1: Bits Become Hardware (PR-D1.01)

## 1.1 A Processor Does Not Begin with an Instruction

### 1.1.1 Notice and Predict: When Is a Voltage a Bit?

Diprediksi dan di-commit sebelum pengujian. VIL = 0.8 V, VIH = 2.0 V.

| Tegangan input | 0.1 V | 0.7 V | 1.4 V | 2.0 V | 3.2 V |
|---|---|---|---|---|---|
| Prediksi | 0 | 0 | Tidak dijamin | 1 | 1 |
| Alasan | Di bawah VIL | Di bawah VIL | Di antara kedua batas | Tepat di VIH | Di atas VIH |

## 1.4 Propagation Delay: Correct Logic Can Still Arrive Late

**Penalaran delay.** Setiap output unit logika kira-kira satu delay gerbang. Pada unit mask, jalur paling lambat adalah satu gerbang ditambah pemilih operasi. Semua 32 bit bekerja paralel, sehingga lebar data tidak menambah kedalaman logika. Tidak ada tool timing yang dijalankan.

## 1.5 Verification: Evidence Before Confidence

### 1.5.1 Notebook Exercise Track

#### NB01-001: Number Representation Explorer

**Result: PASS.** Semua prediksi sesuai.

| Kasus | Prediksi dan pengamatan |
|---|---|
| -13 dalam 8 bit | 11110011 |
| 15 + 1 dalam 4 bit | 0000, kembali ke 0 |
| 7 + 1 dalam 4 bit | 1000: tanpa tanda 8, bertanda -8 |
| Batas tanda yang salah | Hanya gagal pada 1000 (menghasilkan 8, yang benar -8) |

| Pola | Tanpa tanda | Bertanda | Pola | Tanpa tanda | Bertanda |
|---|---|---|---|---|---|
| 0000 | 0 | 0 | 1000 | 8 | -8 |
| 0001 | 1 | 1 | 1001 | 9 | -7 |
| 0010 | 2 | 2 | 1010 | 10 | -6 |
| 0011 | 3 | 3 | 1011 | 11 | -5 |
| 0100 | 4 | 4 | 1100 | 12 | -4 |
| 0101 | 5 | 5 | 1101 | 13 | -3 |
| 0110 | 6 | 6 | 1110 | 14 | -2 |
| 0111 | 7 | 7 | 1111 | 15 | -1 |

Bit yang tersimpan sama untuk kedua pembacaan. Hanya aturan yang dipilih yang memberi bit teratas bobot +8 atau -8, sehingga bit saja tidak membawa tanda.

#### NB01-002: Truth-Table Generator

**Result: PASS.** AND, OR, XOR, dan execute_allowed berhasil dibuat. Jumlah input yang salah (3 dinyatakan, 2 dipakai) ditolak.

| enable | reset | illegal | execute_allowed |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 0 |
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 0 | 1 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 0 |
| 1 | 1 | 1 | 0 |

## 1.6 RTL Exercise Track

Perintah: `python3 common/scripts/run.py CH01`. Seed: 20261229.

![Regresi Bab 1](evidence/CH01/captures/regression.png)

#### RTL01-001: Complete the Logic Unit

**Result: PASS.** Semua 4 pasangan input diperiksa. Port tercantum di requirements/interfaces/CH01_interfaces.md.

![Diagram logika unit logika](evidence/CH01/captures/logic_diagram.png)

| a | b | AND | OR | XOR | NOT a | NAND | NOR | XNOR |
|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 |
| 0 | 1 | 0 | 1 | 1 | 1 | 1 | 0 | 0 |
| 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 |
| 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 |

![Unit logika yang benar: keempat pasangan input sesuai dengan tabel kebenaran](evidence/CH01/waves/RTL01-001_clean.png)

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH01/defects.csv|defect,before,with_defect,repaired|exercise=RTL01-001}}

![XOR diganti OR: perbedaan pertama pada a=1, b=1, sesuai prediksi](evidence/CH01/waves/RTL01-001_defect1.png)

#### RTL01-002: Build a 32-bit Mask Unit

**Result: PASS.** 1.120 pemeriksaan: operand semua nol, semua satu, berselang-seling, one-hot, dan acak dengan seed untuk keempat operasi.

| op_i | result_o |
|---|---|
| 00 | a AND b |
| 01 | a OR b |
| 10 | a XOR b |
| 11 | NOT a |

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH01/defects.csv|defect,before,with_defect,repaired|exercise=RTL01-002}}

![Operasi yang salah terpilih: kode 10 menghasilkan OR](evidence/CH01/waves/RTL01-002_defect1.png)

#### RTL01-003: Width and Signedness Review

**Result: PASS.** Semua 65.536 pasangan input 8-bit diperiksa untuk kelima kasus yang sudah diperbaiki.

| Kasus | Maksud | Kontrak sebenarnya | Risiko | Perbaikan | Uji batas |
|---|---|---|---|---|---|
| 1 Pemotongan tersirat | Jumlah 9-bit | Jumlah dibuat dalam 8 bit | 255 + 1 menghasilkan 0 | Perluas kedua operand dulu | 1 + 255 = 256 |
| 2 Perluasan yang tidak disengaja | Byte bertanda ke 32 bit | Bit atas menjadi 0 | -128 menjadi 128 | Salin bit tanda | 0x80 menghasilkan 0xFFFFFF80 |
| 3 Tanda bercampur | Perbandingan bertanda | Satu operand tanpa tanda membuatnya tanpa tanda | 0 < -128 menjadi benar | Jadikan keduanya bertanda | 0 dengan -128 |
| 4 Konstanta tanpa ukuran | Mendeteksi kembali ke 0 | 1 berukuran 32 bit, jadi 255 + 1 = 256 | Tidak pernah terdeteksi | Pakai konstanta 8-bit | a = 255 |
| 5 Tujuan terlalu sempit | Rata-rata | Jumlah dibatasi 8 bit dulu | (1 + 255) / 2 menghasilkan 0 | Pakai nilai antara 9-bit | 1 dan 255 |

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH01/defects.csv|defect,before,with_defect,repaired|exercise=RTL01-003}}

![Kasus 1: carry hilang pada 1 + 255](evidence/CH01/waves/RTL01-003_defect1.png)

### 1.6.1 ISA Exercise Track: Preparing to Read RISC-V

#### ISA01-001: Read a 32-bit Machine Word

**Result: PASS.** Setiap bit dengan label posisinya ada di evidence/CH01/isa01_001_bits.csv.

| Word | [31:24] | [23:16] | [15:8] | [7:0] |
|---|---|---|---|---|
| 0x003100B3 | 00000000 | 00110001 | 00000000 | 10110011 |
| 0xFFF28293 | 11111111 | 11110010 | 10000010 | 10010011 |
| 0x00000013 | 00000000 | 00000000 | 00000000 | 00010011 |

#### ISA01-002: Masks and Fields

**Result: PASS.** Kelima field tidak mencakup bit [14:12], sehingga word dapat disusun ulang dengan tepat hanya jika [14:12] ditambahkan.

| Word | [6:0] | [11:7] | [19:15] | [24:20] | [31:25] |
|---|---|---|---|---|---|
| 0x003100B3 | 0110011 | 00001 | 00010 | 00011 | 0000000 |
| 0xFFF28293 | 0010011 | 00101 | 00101 | 11111 | 1111111 |
| 0x00000013 | 0010011 | 00000 | 00000 | 00000 | 0000000 |

#### ISA01-003: Sign Extension Preview

**Result: PASS.**

| Pembacaan 1111 1111 1101 | Nilai |
|---|---|
| Tanpa tanda, 12 bit | 4093 |
| Bertanda, 12 bit | -3 |
| Diperluas ke 32 bit | 0xFFFFFFFD, -3 |

Nilainya tetap karena bit tanda yang disalin berjumlah sama dengan bobot bit tanda yang lama: untuk 12 bit, -2048 = -4096 + 2048, dan seterusnya untuk setiap bit baru.

## 1.7 Integrated Mini Project: Bitfield Inspector

**Result: PASS.**

| Komponen | Hasil |
|---|---|
| Notebook | Heksadesimal, biner, tanpa tanda, bertanda, field, dan word yang disusun ulang untuk tiga word |
| RTL | masked = word AND mask; nonzero = OR dari semua bit masked |
| ISA | Tujuh bit terendah dipisahkan dengan mask 0000007F: 33, 13, 13 (heksadesimal) |
| Verification | 208 pasangan notebook dan RTL, 0 perbedaan, seed 20261229 (evidence/CH01/bitfield_crosscheck.csv) |

![Diagram logika Bitfield Inspector](evidence/CH01/captures/bitfield_diagram.png)

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH01/defects.csv|defect,before,with_defect,repaired|exercise=Bitfield Inspector}}

![Cacat lebar mask: kegagalan pertama dengan word dan mask FFFFFFFF](evidence/CH01/waves/Bitfield Inspector_defect1.png)

**Keputusan engineering ADR-CH01-001:** word disimpan sebagai pola 32-bit tanpa tanda, dan pembacaan bertanda hanya dipakai saat diperlukan. Status: proposed.

## 1.8 Common Misconceptions and Repairs

### 1.8.1 EduRV-32 Processor Progress

| Dari bab sebelumnya | Baru | Belum ada |
|---|---|---|
| Tool dan metode PASS-FAIL-PASS | Unit logika, unit mask, bit mask | Pemilihan, decode, penyimpanan |

## 1.9 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 4 of 17 Yes, 13 Not yet (CH01/confidence_check.md). Bab 1 membuktikan fungsi yang tercantum dalam simulasi, bukan timing atau eksekusi instruksi.
