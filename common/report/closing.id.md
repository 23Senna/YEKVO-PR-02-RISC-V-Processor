# Day 1 Closing

## WBS checklist: core work and minimum evidence

| WBS | Yang diminta | Bagian dalam laporan ini | Status |
|---|---|---|---|
| PR-D1.00 | BIBC dan evidence ladder | 0.1.2, 0.3.1 | PASS |
| PR-D1.00 | Repository dan toolchain | 0.4.1, 0.4.2 | PASS |
| PR-D1.00 | Kontrak artefak | 0.7.1 | PASS |
| PR-D1.00 | Satu gerbang PASS-FAIL-PASS | 0.6 | PASS |
| PR-D1.00 | Notebook baseline, perintah, versi, manifest | 0.9.1, 0.4.1 | PASS |
| PR-D1.01 | Bit bertanda dan tanpa tanda | 1.5.1, 1.6 | PASS |
| PR-D1.01 | Tabel kebenaran, RTL, testbench yang memeriksa sendiri | 1.5.1, 1.6 | PASS |
| PR-D1.01 | Penalaran delay | 1.4 | PASS |
| PR-D1.01 | Bitfield Inspector | 1.7 | PASS |
| PR-D1.02 | Mux, decoder, encoder | 2.6.1 | PASS |
| PR-D1.02 | Field Router dengan diagram logika | 2.7 | PASS |
| PR-D1.02 | Golden model, pengujian menyeluruh dan terarah | 2.6, 2.6.1 | PASS |
| PR-D1.03 | Diagram state, RTL, jejak clock dan reset | 3.7, 3.7.2 | PASS |
| PR-D1.03 | Assertions | 3.6.1 | PASS |
| PR-D1.04 | Spesifikasi dan RTL ALU | 4.5, 4.6, 4.8.1 | PASS |
| PR-D1.04 | Model acuan | 4.8 | PASS |
| PR-D1.04 | ALU release candidate | 4.9 | PASS |
| PR-D1.05 | RTL register file, uji x0, jejak baca dan tulis | 5.8.2 | PASS |
| PR-D1.05 | Integrasi dengan ALU | 5.7.2, 5.9.1 | PASS |
| PR-D1.06 | RTL decoder dan tabel decode | 6.4.1, 6.4.2, 6.8.3 | PASS |
| PR-D1.06 | Jejak machine word ke ALU | 6.9.1 | PASS |
| Semua | Exercise track, 74 dari 74, dan mini-project, 7 dari 7 | Bab 0 sampai 6 | PASS |
| Semua | Confidence check: 27 of 146 Yes, 119 Not yet | 0.10.2, 1.9, 2.9, 3.9.1, 4.10.2, 5.11, 6.10.3 | OPEN |

WBS juga menyebut challenge. Bab 0 sampai 6 di buku tidak memiliki bagian dengan nama tersebut.

## Acceptance of BRAMANTIO-D01 (30-day WBS)

| Yang diminta | Bagian atau bukti | Status |
|---|---|---|
| Diagram logika | 0.5.2, 1.6, 1.7, 2.7, 3.7, 3.7.2, 4.5.1, 5.2.1, 6.3 | PASS |
| RTL dan testbench | Folder rtl dan tb di setiap bab | PASS |
| Model independen | Folder model di setiap bab | PASS |
| Gelombang (waveform) | Di setiap latihan RTL dan di evidence/CHxx/waves | PASS |
| manifest.json, pull request, dan pengulangan oleh reviewer | Dilakukan saat pekerjaan dikirim ke repository tim | OPEN |

## Open items

| Hal | Diperlukan dari |
|---|---|
| 119 pernyataan confidence masih Not yet, Bab 0 sampai 6 | Peserta |
| Menerima atau mengubah delapan catatan keputusan | Peserta |
| Catatan ai_review (0.9.1) | Peserta |
| Peninjauan dan pengulangan oleh orang kedua | Rekan |
| Gaya reset: Bab 3 memakai sinkron aktif-tinggi, Bab 7 memakai asinkron aktif-rendah | Keputusan sebelum integrasi Hari 2 |
| Board FPGA (pilihan utama Arty A7-100T) untuk Bab 18, siap paling lambat Hari 5 | Peserta |
