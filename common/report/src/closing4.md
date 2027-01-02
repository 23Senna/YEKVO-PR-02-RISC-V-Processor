# Day 4 Closing

## WBS checklist: core work and minimum evidence

| WBS | <<Required~Yang diminta>> | <<Section in this report~Bagian dalam laporan ini>> | Status |
|---|---|---|---|
| PR-D4.15 | <<Dependency oracle~Oracle ketergantungan>> | 15.2.1, 15.5.3, 15.7.1 | PASS |
| PR-D4.15 | <<Hazard RTL, directed tests and repair~RTL hazard, pengujian terarah, dan perbaikan>> | 15.7.2, 15.8.1, 15.10.1 | PASS |
| PR-D4.16 | <<Wrong-path side-effect tests, token trace~Pengujian efek samping jalur salah, trace token>> | 16.6, 16.7, 16.9.3 | PASS |
| PR-D4.16 | <<Cumulative regression~Regresi kumulatif>> | evidence/DAY4/clean_reproduction.log | PASS |
| PR-D4.17 | <<Frozen core boundary, RTL hierarchy~Batas core yang dibekukan, hierarki RTL>> | 17.4, 17.5.2 | PASS |
| PR-D4.17 | <<Connection matrix, HDS-PI-001 to 050, golden program~Matriks sambungan, HDS-PI-001 sampai 050, program golden>> | 17.3, 17.9.3 | PASS |
| PR-D4.17 | <<P0 evidence package~Paket bukti P0>> | 17.10 | PASS |
| PR-D4.18 | <<Integration tests, UART decode mutation~Pengujian integrasi, mutasi decode UART>> | 18.10.1 | PASS |
| PR-D4.18 | <<Synthesis, timing, bitstream~Sintesis, timing, bitstream>> | 18.10.1 | <<PASS for ULX3S; Arty: synthesis only~PASS untuk ULX3S; Arty: hanya sintesis>> |
| PR-D4.18 | <<Board evidence~Bukti board>> | 18.11 | OPEN |
| <<All~Semua>> | <<Exercise tracks, 45 of 46 (EVID17-001 needs a second person)~Exercise track, 45 dari 46 (EVID17-001 memerlukan orang kedua)>> | <<Chapters 15 to 18~Bab 15 sampai 18>> | OPEN |
| <<All~Semua>> | Confidence checks | 15.11.3, 16.11, 17.10.3, 18.12 | OPEN |

## P0 - Processor Integration

| <<Group~Kelompok>> | <<Evidence~Bukti>> | Status |
|---|---|---|
| <<Contracts and connections~Kontrak dan sambungan>> | 17.1.2, 17.2, 17.3, 17.4 | PASS |
| <<RTL and behaviour~RTL dan perilaku>> | 17.5, 17.6, 17.9.3 | PASS |
| <<Verification~Verifikasi>> | 17.7, 17.8 | PASS |
| <<Provenance~Asal-usul bukti>> | 17.9.2, CH17/docs/package_manifest.csv | PASS |
| <<Second-person review~Review orang kedua>> | CH17/docs/review_checklist.md | OPEN |

## P1 - FPGA SoC Integration

| <<Group~Kelompok>> | <<Evidence~Bukti>> | Status |
|---|---|---|
| <<SoC contracts~Kontrak SoC>> | 18.3, 18.4, 18.6, 18.10.1 | PASS |
| <<FPGA implementation~Implementasi FPGA>> | 18.8, 18.10.1 | <<PASS for ULX3S; OPEN for Arty A7-100T~PASS untuk ULX3S; OPEN untuk Arty A7-100T>> |
| <<Physical observation~Observasi fisik>> | 18.11 | OPEN |

<<P1 stays OPEN because no board was used. All conditions: final/P0_ledger.csv and final/P1_ledger.csv.~P1 tetap OPEN karena tidak ada board yang dipakai. Semua syarat: final/P0_ledger.csv dan final/P1_ledger.csv.>>

## Gate Day 4

| <<Condition~Syarat>> | <<Evidence~Bukti>> | Status |
|---|---|---|
| <<P0 is finished if all integration conditions are met~P0 diselesaikan jika semua syarat integrasi terpenuhi>> | 17.10.4 | <<PASS, second-person review OPEN~PASS, review orang kedua OPEN>> |
| <<P1 is PASS only with all physical FPGA evidence~P1 hanya PASS dengan semua bukti FPGA fisik>> | 18.11 | OPEN |
| <<Claims without proof are listed as OPEN~Klaim tanpa bukti dicatat OPEN>> | 18.11 | PASS |

## Acceptance of BRAMANTIO-D04 (30-day WBS)

| <<Required~Yang diminta>> | <<Section or evidence~Bagian atau bukti>> | Status |
|---|---|---|
| <<Evidence for core and FPGA separated~Bukti core dan FPGA terpisah>> | evidence/CH17, evidence/CH18/fpga | PASS |
| <<New test cases, Chapters 15 to 18~Kasus uji baru, Bab 15 sampai 18>> | 15.10.1, 16.9.3, 17.7.2, 18.10.1 | PASS |
| <<Exam G1: knowledge, skill, defense~Ujian G1: knowledge, skill, defense>> | - | OPEN |
| manifest.json | evidence/bramantio/day-04/manifest.json | OPEN |

<<The manifest stays OPEN until a reviewer has repeated the tests.~Manifest tetap OPEN sampai reviewer mengulang pengujian.>>

## Open items

| <<Item~Hal>> | <<Needed from~Diperlukan dari>> |
|---|---|
| <<Confidence checks, Chapters 15 to 18~Confidence check, Bab 15 sampai 18>> | <<Participant~Peserta>> |
| <<Exam G1~Ujian G1>> | <<Participant, mentor~Peserta, mentor>> |
| <<Board, and the Vivado build for the Arty A7-100T~Board, dan build Vivado untuk Arty A7-100T>> | <<Participant, team~Peserta, tim>> |
| <<Pull request to the team repository~Pull request ke repository tim>> | <<Participant~Peserta>> |
| <<Review and replay of the tests by a second person~Peninjauan dan pengulangan pengujian oleh orang kedua>> | <<Peer~Rekan>> |
| <<Events from outside the program, traps and interrupts~Peristiwa dari luar program, trap, dan interrupt>> | <<Chapter 19~Bab 19>> |
