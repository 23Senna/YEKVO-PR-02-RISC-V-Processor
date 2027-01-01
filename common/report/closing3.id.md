# Day 3 Closing

## WBS checklist: core work and minimum evidence

| WBS | Yang diminta | Bagian dalam laporan ini | Status |
|---|---|---|---|
| PR-D3.11 | RTL core | 11.3.3, 11.8.3 | PASS |
| PR-D3.11 | Trace arsitektural | 11.6, 11.8.3 | PASS |
| PR-D3.11 | Regresi kumulatif | evidence/DAY3/clean_reproduction.log | PASS |
| PR-D3.12 | Baseline dokumentasi | 12.8.3 | PASS |
| PR-D3.12 | Matriks kebutuhan ke waveform | 12.6.2 | PASS |
| PR-D3.12 | Kontradiksi pertama | 12.6.1, 12.9.2 | PASS |
| PR-D3.13 | RTL multi-cycle, trace state dan commit, perbandingan dua oracle | 13.3.1, 13.6.3, 13.9.3 | PASS |
| PR-D3.14 | RTL pipeline, diagram stage, oracle jadwal dan commit | 14.3.1, 14.6.3, 14.6.4, 14.8.3 | PASS |
| Semua | Exercise track, 57 dari 57, dan mini-project, 2 dari 2 | Bab 11 sampai 14 | PASS |
| Semua | Confidence check, 55 pernyataan | 11.10.2, 12.9.3, 13.10.4, 14.12.1 | OPEN |

## Gate Day 3

| Syarat | Bukti | Status |
|---|---|---|
| Single-cycle, multi-cycle, dan pipeline dibandingkan dengan efek arsitektural yang sama | 14.9.4 | PASS |
| Pipeline dasar tidak disebut hazard-complete | 14.2.4, 14.12.2 | PASS |
| Klaim tetap dalam dukungan dan pengujian Bab 14 | 14.8.2, 14.8.3, 14.11.3 | PASS |

## Acceptance of BRAMANTIO-D03 (30-day WBS)

| Yang diminta | Bagian atau bukti | Status |
|---|---|---|
| Model core | 11.4.3, 13.6.3, 14.6.3, 14.6.4 | PASS |
| Trace commit | 11.6, 13.9.3, 14.11 | PASS |
| Pengujian Bab 11 sampai 14 | 11.8, 12.9.2, 13.9.2, 14.8 | PASS |
| manifest.json | evidence/bramantio/day-03/manifest.json | OPEN |

Manifest sudah diisi. Statusnya tetap OPEN karena WBS mengizinkan PASS hanya setelah reviewer mengulang pengujian.

## Open items

| Hal | Diperlukan dari |
|---|---|
| Confidence check Bab 11 sampai 14, 55 pernyataan | Peserta |
| Penerimaan delapan decision record ADR-CH11 sampai ADR-CH14 | Peserta |
| Pembelaan lisan, 12.9.2 | Peserta |
| Pull request ke repository tim | Peserta |
| Peninjauan dan pengulangan pengujian oleh orang kedua | Rekan |
| Ketergantungan antar-instruksi, dan penghapusan instruksi di jalur yang salah | Bab 15 dan 16 |
