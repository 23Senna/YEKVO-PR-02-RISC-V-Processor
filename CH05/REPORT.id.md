# Bab 5 - Register File (PR-D1.05)

**Tujuan.** Membuat 32 register RV32I dengan register nol yang tetap, lalu menghubungkannya ke ALU Bab 4 tanpa mengubah ALU.

## 5.1 Pekerjaan yang diselesaikan

| Latihan | Pekerjaan | Hasil |
|---|---|---|
| NB5-001 | Model state register, 35 unit test | PASS |
| NB5-002 | Garis waktu tabrakan baca-tulis | PASS |
| NB5-003 | Scoreboard acak, 1.000 siklus | PASS |
| NB5-004 | Urutan terpendek yang menemukan dua cacat | PASS |
| RTL5-001 | Bank satu tulis, satu baca | PASS |
| RTL5-002 | Dua port baca, semua 1.024 pasangan alamat | PASS |
| RTL5-003 | Perlindungan x0 | PASS |
| RTL5-004 | Register file lengkap, 43 siklus terarah dan 1.000 siklus acak | PASS |
| RTL5-005 | Register file dengan ALU, 661 siklus | PASS |
| ISA5-001 sampai 004 | Pemilihan register, x0, jejak, jembatan ke decode | PASS |
| Mini-project | Register-ALU Slice yang terverifikasi | PASS |

## 5.2 Kontrak dan diagram logika

| Aturan | Nilai |
|---|---|
| Register | 32 register berukuran 32 bit, dua port baca, satu port tulis |
| x0 | Selalu terbaca 0; penulisan diabaikan |
| Tulis | Tepi naik clock, hanya saat we = 1 |
| Baca | Kombinasional |
| Baca dan tulis pada alamat sama | Nilai lama sebelum tepi clock, nilai baru sesudahnya |
| Reset | Tidak ada; x1 sampai x31 tidak diketahui sampai ditulis |

![Diagram logika: register file terhubung ke ALU](evidence/CH05/captures/logic_diagram.png)

## 5.3 Uji x0 dan tabrakan baca-tulis

| Pengujian | Prediksi | Pengamatan |
|---|---|---|
| Tulis DEADBEEF ke x0, baca kedua port | 0 dan 0 | Sama |
| x5 = 7, tulis 9 sambil membaca | 7 sebelum, 9 sesudah | Sama |
| Penulisan dinonaktifkan | Nilai tetap | Sama |
| Alamat baca tidak diketahui | Data tidak diketahui, bukan nol | Sama (simulator four-state) |

## 5.4 Jejak baca dan tulis

![Tangkapan GTKWave: tulis, tulis dinonaktifkan, tulis ke x0, dan tabrakan alamat sama](evidence/CH05/captures/gtkwave_regfile.png)

Sebanyak 60 siklus pertama tercantum di evidence/CH05/regfile_trace.csv.

## 5.5 Integrasi dengan ALU

| Operasi | rs1 | rs2 | Hasil |
|---|---|---|---|
| ADD x5, x12 | 7 | 11 | 00000012 (18) |
| SUB x1, x2 | 5 | 3 | 00000002 |
| SUB x2, x1 | 3 | 5 | FFFFFFFE |
| AND, OR, XOR x1, x2 | 5 | 3 | 1, 7, 6 |
| SLL x1, x11 | 5 | 4 | 00000050 |
| SRL x4, x11 | 80000000 | 4 | 08000000 |
| SRA x4, x11 | 80000000 | 4 | F8000000 |
| SLT x3, x1 | FFFFFFFF | 5 | 1 |
| SLTU x3, x1 | FFFFFFFF | 5 | 0 |
| ADD x0, x1 | 0 | 5 | 5 |
| Kode ilegal A | 5 | 3 | 0, illegal = 1 |

x10 berisi 20 heksadesimal (32), sehingga geser sebanyak x10 berarti geser 0, karena hanya lima bit yang dipakai.

## 5.6 Coverage

{{csv evidence/CH05/regfile_coverage.csv}}

## 5.7 Regresi

Perintah: `python3 common/scripts/run.py CH05`. Seed: 20261229.

![Regresi Bab 5](evidence/CH05/captures/regression.png)

## 5.8 PASS-FAIL-PASS

{{csv evidence/CH05/defects.csv|exercise,defect,before,with_defect,repaired}}

![Perilaku tabrakan yang salah: nilai baru muncul sebelum tepi clock](evidence/CH05/waves/RTL5-004_defect1.png)

![Port 2 memakai alamat port 1 pada slice](evidence/CH05/waves/RTL5-005 Slice_defect1.png)

## 5.9 Keputusan dan batasan

- ADR-CH05-001: tidak ada reset untuk x1 sampai x31.
- ADR-CH05-002: tidak ada bypass di dalam register file. Pipeline nanti harus menangani kasus ini.
- Pemeriksaan nilai tidak diketahui memerlukan simulator four-state, sehingga hanya dijalankan di Icarus.
- Tidak ada hasil timing, FPGA, atau memory macro yang diklaim.
