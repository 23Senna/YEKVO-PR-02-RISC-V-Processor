# Bab 3 - Logika Sekuensial (PR-D1.03)

**Tujuan.** Menyimpan nilai, menghitung, dan berpindah antar-state yang terkendali dengan kontrak clock dan reset yang jelas.

**Acuan.** Tepi naik clock, reset sinkron aktif-tinggi, nonblocking assignment.

## 3.1 Pekerjaan yang diselesaikan

| Latihan | Pekerjaan | Hasil |
|---|---|---|
| NB3-001 sampai 006 | Sampling, enable, counter, FSM, anggaran waktu, synchronizer | PASS |
| RTL3-001 | D flip-flop | PASS |
| RTL3-002 | Register berparameter, lebar 1, 8, 32 | PASS |
| RTL3-003 | Counter naik dengan enable, lebar 2 sampai 8 | PASS |
| RTL3-004 | Counter naik/turun | PASS |
| RTL3-005 | Controller tiga state dengan state ilegal yang dipaksakan | PASS |
| RTL3-006 | Synchronizer dua flip-flop | PASS |
| ISA3-001 sampai 004 | Jejak PC, ketahanan nilai, counter retirement, daftar state | PASS |
| Mini-project | Control Sequencer yang terverifikasi | PASS |

## 3.2 Prediksi dan pengamatan

| Prediksi | Pengamatan |
|---|---|
| Perubahan di antara tepi clock diabaikan | Sama |
| 15 + 1 menjadi 0 dan 0 - 1 menjadi 15 dalam empat bit | Sama |
| Reset lebih kuat daripada enable | Sama |
| State ilegal kembali ke IDLE setelah satu tepi clock | Sama |
| Blocking assignment membuat synchronizer lebih cepat satu tepi clock | Sama |
| Periode minimum 2,16 ns, sekitar 463 MHz | Sama. Ini perhitungan untuk belajar, bukan kemampuan silikon. |

![Model sampling pada tepi clock: clock, input data, dan output hasil sampling](evidence/CH03/captures/nb3_001.png)

## 3.3 Diagram state Control Sequencer

![Diagram state Control Sequencer](evidence/CH03/captures/state_diagram.png)

| State | load_enable | execute_enable | done |
|---|---|---|---|
| IDLE | 0 | 0 | 0 |
| LOAD | 1 | 0 | 0 |
| EXECUTE | 0 | 1 | 0 |
| DONE | 0 | 0 | 1 |
| Ilegal (4 sampai 7) | 0 | 0 | 0 |

Output-nya bertipe Moore, sehingga hanya bergantung pada state yang tersimpan (ADR-CH03-001).

## 3.4 Jejak clock dan reset

![Tangkapan GTKWave Control Sequencer yang benar](evidence/CH03/captures/gtkwave_sequencer.png)

Kesepuluh urutan yang diminta sudah tercakup: reset, start, load tertunda, EXECUTE, execute tertunda, DONE, kembali ke IDLE, start berulang, pemulihan dari state ilegal, dan reset dari setiap state aktif.

## 3.5 Assertion

| Blok | Assertion |
|---|---|
| Flip-flop | Output sama dengan input sebelumnya |
| Register | Reset, menangkap, menahan |
| Counter naik | Reset, menahan, kembali ke nol |
| Counter naik/turun | Reset, menahan, underflow |
| Controller | Reset, pemulihan, busy dan done tidak pernah bersamaan |
| Synchronizer | Latensi dua tepi clock |
| Sequencer | Reset, paling banyak satu output, pemulihan, done selama satu siklus |

## 3.6 Regresi

Perintah: `python3 common/scripts/run.py CH03`. Seed: 20261229.

![Regresi Bab 3](evidence/CH03/captures/regression.png)

## 3.7 PASS-FAIL-PASS

{{csv evidence/CH03/defects.csv|exercise,defect,before,with_defect,repaired}}

![Transisi LOAD ke EXECUTE dihapus: state tetap di 1](evidence/CH03/waves/Control Sequencer_defect1.png)

![Synchronizer dengan blocking assignment: output lebih cepat satu tepi clock](evidence/CH03/waves/RTL3-006_defect1.png)

![Counter turun yang berhenti di nol](evidence/CH03/waves/RTL3-004_defect1.png)

## 3.8 Masalah yang ditemukan dan diperbaiki

Pada pengujian pertama, Verilator melaporkan kegagalan assertion reset di dua pengujian. Penyebabnya adalah pengujian, bukan desain: state ilegal disuntikkan pada siklus tepat setelah reset. Sekarang penyuntikan diberi jarak satu siklus dari reset, dan assertion tetap seketat sebelumnya.

## 3.9 Hal terbuka dan batasan

- Bab 7 memakai reset asinkron aktif-rendah. Gaya reset harus diputuskan sebelum integrasi Hari 2 (ADR-CH03-002).
- Simulasi tidak dapat membuktikan perilaku metastabilitas, MTBF, setup, atau hold.
