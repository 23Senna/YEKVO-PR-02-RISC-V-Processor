# Penutup Hari 1

## Daftar periksa WBS: pekerjaan inti dan bukti minimum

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
| Semua | Confidence check, 146 pernyataan | 0.10.2, 1.9, 2.9, 3.9.1, 4.10.2, 5.11, 6.10.3 | TERBUKA |

WBS juga menyebut challenge. Bab 0 sampai 6 di buku tidak memiliki bagian dengan nama tersebut.

## Folder yang harus diserahkan menurut WBS

| Folder | Yang diminta | Status |
|---|---|---|
| CHxx | Jawaban, prediksi, notebook, model, RTL, testbench yang memeriksa sendiri | PASS |
| CHxx | Confidence check | TERBUKA |
| requirements | Interface, HDS, catatan keputusan, change control, progress baseline | PASS |
| evidence | Perintah, versi, hash, gelombang, log, assertion, coverage, PASS, FAIL, dan PASS setelah perbaikan | PASS |
| final | Catatan P0 dan P1 | Diserahkan pada Hari 4 |

## Penerimaan BRAMANTIO-D01 (WBS 30 hari)

| Yang diminta | Bagian atau bukti | Status |
|---|---|---|
| Diagram logika | 0.5.2, 1.6, 1.7, 2.7, 3.7.2, 4.5.1, 5.2.1, 6.3 | PASS |
| RTL dan testbench | Folder rtl dan tb di setiap bab | PASS |
| Model independen | Folder model di setiap bab | PASS |
| Gelombang (waveform) | Di setiap latihan RTL dan di evidence/CHxx/waves | PASS |
| manifest.json, pull request, dan pengulangan oleh reviewer | Dilakukan saat pekerjaan dikirim ke repository tim | TERBUKA |

## Gate Hari 1

| Syarat | Bukti | Status |
|---|---|---|
| Komponen diturunkan dari spesifikasinya | HDS dan tabel interface di-commit sebelum pengujian pertama Bab 2 sampai 6 | PASS |
| Machine word mengaktifkan operasi ALU yang benar | 0x00C283B3 memilih ADD dan menghasilkan 18 | PASS |
| Setiap blok memiliki oracle dan pengujian yang dapat menemukan cacat | 75 dari 75 cacat yang disuntikkan ditemukan | PASS |
| Peserta dapat menjelaskan dan mengulang pekerjaan | Confidence check | TERBUKA |

## Pengulangan akhir dari salinan bersih

Dua container baru hanya mengambil file yang sudah di-commit (revisi 3faaa27) dan menjalankan semua bab. Commit setelahnya hanya mengubah laporan, diagram, dan dokumen pendukungnya. Ini adalah lingkungan kedua pada PC yang sama, bukan orang kedua.

| Hal | Hasil |
|---|---|
| Pemeriksaan bersih (dua simulator, lint, sintesis) | 132 dari 132 PASS |
| Cacat yang ditemukan, lalu diperbaiki | 75 dari 75 |
| Notebook yang dijalankan | 29 dari 29 PASS |
| Pemeriksaan silang assembler | 610 dari 610 sama |

Log lengkap: evidence/DAY1/clean_reproduction.log.

## Hal yang masih terbuka

| Hal | Diperlukan dari |
|---|---|
| Confidence check Bab 0 sampai 6 | Peserta |
| Menerima atau mengubah delapan catatan keputusan | Peserta |
| Catatan ai_review (0.9.1) | Peserta |
| Peninjauan dan pengulangan oleh orang kedua | Rekan |
| Gaya reset: Bab 3 memakai sinkron aktif-tinggi, Bab 7 memakai asinkron aktif-rendah | Keputusan sebelum integrasi Hari 2 |
| Board FPGA (pilihan utama Arty A7-100T) untuk Bab 18, siap paling lambat Hari 5 | Peserta |

## Yang tidak dibuktikan oleh Hari 1

- Tidak ada hasil timing, FPGA, ASIC, atau silikon.
- Belum ada eksekusi instruksi lengkap: belum ada program counter, akses memori, atau write-back.
- Pengujian acak dan nilai batas tidak dapat mencakup setiap input 32-bit.
