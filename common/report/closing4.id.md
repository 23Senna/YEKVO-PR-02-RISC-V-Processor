# Day 4 Closing

## WBS checklist: core work and minimum evidence

| WBS | Yang diminta | Bagian dalam laporan ini | Status |
|---|---|---|---|
| PR-D4.15 | Oracle ketergantungan | 15.2.1, 15.5.3, 15.7.1 | PASS |
| PR-D4.15 | RTL hazard, pengujian terarah, dan perbaikan | 15.7.2, 15.8.1, 15.10.1 | PASS |
| PR-D4.16 | Pengujian efek samping jalur salah, trace token | 16.6, 16.7, 16.9.3 | PASS |
| PR-D4.16 | Regresi kumulatif | evidence/DAY4/clean_reproduction.log | PASS |
| PR-D4.17 | Batas core yang dibekukan, hierarki RTL | 17.4, 17.5.2 | PASS |
| PR-D4.17 | Matriks sambungan, HDS-PI-001 sampai 050, program golden | 17.3, 17.9.3 | PASS |
| PR-D4.17 | Paket bukti P0 | 17.10 | PASS |
| PR-D4.18 | Pengujian integrasi, mutasi decode UART | 18.10.1 | PASS |
| PR-D4.18 | Sintesis, timing, bitstream | 18.10.1 | PASS untuk ULX3S; Arty: hanya sintesis |
| PR-D4.18 | Bukti board | 18.11 | OPEN |
| Semua | Exercise track, 45 dari 46 (EVID17-001 memerlukan orang kedua) | Bab 15 sampai 18 | OPEN |
| Semua | Confidence checks | 15.11.3, 16.11, 17.10.3, 18.12 | OPEN |

## P0 - Processor Integration

| Kelompok | Bukti | Status |
|---|---|---|
| Kontrak dan sambungan | 17.1.2, 17.2, 17.3, 17.4 | PASS |
| RTL dan perilaku | 17.5, 17.6, 17.9.3 | PASS |
| Verifikasi | 17.7, 17.8 | PASS |
| Asal-usul bukti | 17.9.2, CH17/docs/package_manifest.csv | PASS |
| Review orang kedua | CH17/docs/review_checklist.md | OPEN |

## P1 - FPGA SoC Integration

| Kelompok | Bukti | Status |
|---|---|---|
| Kontrak SoC | 18.3, 18.4, 18.6, 18.10.1 | PASS |
| Implementasi FPGA | 18.8, 18.10.1 | PASS untuk ULX3S; OPEN untuk Arty A7-100T |
| Observasi fisik | 18.11 | OPEN |

P1 tetap OPEN karena tidak ada board yang dipakai. Semua syarat: final/P0_ledger.csv dan final/P1_ledger.csv.

## Gate Day 4

| Syarat | Bukti | Status |
|---|---|---|
| P0 diselesaikan jika semua syarat integrasi terpenuhi | 17.10.4 | PASS, review orang kedua OPEN |
| P1 hanya PASS dengan semua bukti FPGA fisik | 18.11 | OPEN |
| Klaim tanpa bukti dicatat OPEN | 18.11 | PASS |

## Acceptance of BRAMANTIO-D04 (30-day WBS)

| Yang diminta | Bagian atau bukti | Status |
|---|---|---|
| Bukti core dan FPGA terpisah | evidence/CH17, evidence/CH18/fpga | PASS |
| Kasus uji baru, Bab 15 sampai 18 | 15.10.1, 16.9.3, 17.7.2, 18.10.1 | PASS |
| Ujian G1: knowledge, skill, defense | - | OPEN |
| manifest.json | evidence/bramantio/day-04/manifest.json | OPEN |

Manifest tetap OPEN sampai reviewer mengulang pengujian.

## Open items

| Hal | Diperlukan dari |
|---|---|
| Confidence check, Bab 15 sampai 18 | Peserta |
| Ujian G1 | Peserta, mentor |
| Board, dan build Vivado untuk Arty A7-100T | Peserta, tim |
| Pull request ke repository tim | Peserta |
| Peninjauan dan pengulangan pengujian oleh orang kedua | Rekan |
| Peristiwa dari luar program, trap, dan interrupt | Bab 19 |
