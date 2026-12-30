# Penutup Hari 1

## Bukti minimum yang diminta WBS

| WBS | Yang diminta | Lokasi |
|---|---|---|
| PR-D1.00 | Notebook, perintah, versi, manifest | CH00, evidence/CH00, README.md |
| PR-D1.01 | Tabel kebenaran, RTL, testbench yang memeriksa sendiri, penalaran delay | CH01, bagian 1.3 sampai 1.6 |
| PR-D1.02 | Diagram logika, RTL, golden model, pengujian menyeluruh dan terarah | CH02, bagian 2.3 sampai 2.7 |
| PR-D1.03 | Diagram state, RTL, jejak clock dan reset, assertion | CH03, bagian 3.3 sampai 3.7 |
| PR-D1.04 | Spesifikasi ALU, RTL, model acuan, kandidat rilis | CH04, bagian 4.2 sampai 4.8 |
| PR-D1.05 | RTL register file, uji x0, jejak baca dan tulis, integrasi | CH05, bagian 5.2 sampai 5.8 |
| PR-D1.06 | RTL decoder, tabel decode, jejak machine word ke ALU | CH06, bagian 6.3 sampai 6.9 |

## Penerimaan BRAMANTIO-D01 (WBS 30 hari)

| Yang diminta | Bukti | Status |
|---|---|---|
| Semua latihan Bab 0 sampai 6 | 74 dari 74 | PASS |
| Diagram logika | Bagian 0.3, 1.3, 2.3, 3.3, 4.2, 5.2, dan 6.3 | PASS |
| RTL dan testbench | Folder rtl dan tb di setiap bab | PASS |
| Model independen | Folder model di setiap bab | PASS |
| Gelombang (waveform) | evidence/CHxx/waves dan tangkapan GTKWave | PASS |
| Manifest, pull request, dan pengulangan oleh reviewer | Dilakukan saat pekerjaan dikirim ke repository tim | TERBUKA |

## Gate Hari 1

| Syarat | Bukti | Status |
|---|---|---|
| Komponen diturunkan dari spesifikasinya | HDS dan tabel interface di-commit sebelum pengujian pertama Bab 2 sampai 6 | PASS |
| Machine word mengaktifkan operasi ALU yang benar | 0x00C283B3 memilih ADD dan menghasilkan 18 | PASS |
| Setiap blok memiliki oracle dan pengujian yang dapat menemukan cacat | 75 dari 75 cacat yang disuntikkan ditemukan | PASS |
| Peserta dapat menjelaskan dan mengulang pekerjaan | Confidence check, 146 pernyataan | TERBUKA |

## Pengulangan akhir dari salinan bersih

Dua container baru hanya mengambil file yang sudah di-commit (revisi 3faaa27) dan menjalankan semua bab. Commit setelahnya hanya mengubah laporan dan diagramnya. Ini adalah lingkungan kedua pada PC yang sama, bukan orang kedua.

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
| Peninjauan dan pengulangan oleh orang kedua | Rekan |
| Gaya reset: Bab 3 memakai sinkron aktif-tinggi, Bab 7 memakai asinkron aktif-rendah | Keputusan sebelum integrasi Hari 2 |
| Board FPGA (pilihan utama Arty A7-100T) untuk Bab 18, siap paling lambat Hari 5 | Peserta |

## Yang tidak dibuktikan oleh Hari 1

- Tidak ada hasil timing, FPGA, ASIC, atau silikon.
- Belum ada eksekusi instruksi lengkap: belum ada program counter, akses memori, atau write-back.
- Pengujian acak dan nilai batas tidak dapat mencakup setiap input 32-bit.
