# <<Day 1 Closing~Penutup Hari 1>>

## <<WBS checklist: core work and minimum evidence~Daftar periksa WBS: pekerjaan inti dan bukti minimum>>

| WBS | <<Required~Yang diminta>> | <<Section in this report~Bagian dalam laporan ini>> | Status |
|---|---|---|---|
| PR-D1.00 | <<BIBC and evidence ladder~BIBC dan evidence ladder>> | 0.1.2, 0.3.1 | PASS |
| PR-D1.00 | <<Repository and toolchain~Repository dan toolchain>> | 0.4.1, 0.4.2 | PASS |
| PR-D1.00 | <<Artifact contract~Kontrak artefak>> | 0.7.1 | PASS |
| PR-D1.00 | <<One gate PASS-FAIL-PASS~Satu gerbang PASS-FAIL-PASS>> | 0.6 | PASS |
| PR-D1.00 | <<Baseline notebook, command, version, manifest~Notebook baseline, perintah, versi, manifest>> | 0.9.1, 0.4.1 | PASS |
| PR-D1.01 | <<Signed and unsigned bits~Bit bertanda dan tanpa tanda>> | 1.5.1, 1.6 | PASS |
| PR-D1.01 | <<Truth table, RTL, self-checking test~Tabel kebenaran, RTL, testbench yang memeriksa sendiri>> | 1.5.1, 1.6 | PASS |
| PR-D1.01 | <<Delay reasoning~Penalaran delay>> | 1.4 | PASS |
| PR-D1.01 | Bitfield Inspector | 1.7 | PASS |
| PR-D1.02 | <<Mux, decoder, encoder~Mux, decoder, encoder>> | 2.6.1 | PASS |
| PR-D1.02 | <<Field Router with logic diagram~Field Router dengan diagram logika>> | 2.7 | PASS |
| PR-D1.02 | <<Golden model, exhaustive and directed tests~Golden model, pengujian menyeluruh dan terarah>> | 2.6, 2.6.1 | PASS |
| PR-D1.03 | <<State diagram, RTL, clock and reset trace~Diagram state, RTL, jejak clock dan reset>> | 3.7, 3.7.2 | PASS |
| PR-D1.03 | Assertions | 3.6.1 | PASS |
| PR-D1.04 | <<ALU specification and RTL~Spesifikasi dan RTL ALU>> | 4.5, 4.6, 4.8.1 | PASS |
| PR-D1.04 | <<Reference model~Model acuan>> | 4.8 | PASS |
| PR-D1.04 | ALU release candidate | 4.9 | PASS |
| PR-D1.05 | <<Register file RTL, x0 test, read and write trace~RTL register file, uji x0, jejak baca dan tulis>> | 5.8.2 | PASS |
| PR-D1.05 | <<Integration with the ALU~Integrasi dengan ALU>> | 5.7.2, 5.9.1 | PASS |
| PR-D1.06 | <<Decoder RTL and decode table~RTL decoder dan tabel decode>> | 6.4.1, 6.4.2, 6.8.3 | PASS |
| PR-D1.06 | <<Machine-word-to-ALU trace~Jejak machine word ke ALU>> | 6.9.1 | PASS |
| <<All~Semua>> | <<Exercise tracks, 74 of 74, and mini-projects, 7 of 7~Exercise track, 74 dari 74, dan mini-project, 7 dari 7>> | <<Chapters 0 to 6~Bab 0 sampai 6>> | PASS |
| <<All~Semua>> | <<Confidence checks, 146 statements~Confidence check, 146 pernyataan>> | 0.10.2, 1.9, 2.9, 3.9.1, 4.10.2, 5.11, 6.10.3 | <<OPEN~TERBUKA>> |

<<The WBS also names a challenge. Chapters 0 to 6 of the book have no item with that name.~WBS juga menyebut challenge. Bab 0 sampai 6 di buku tidak memiliki bagian dengan nama tersebut.>>

## <<WBS deliverable folders~Folder yang harus diserahkan menurut WBS>>

| Folder | <<Required~Yang diminta>> | Status |
|---|---|---|
| CHxx | <<Answers, predictions, notebooks, models, RTL, self-checking tests~Jawaban, prediksi, notebook, model, RTL, testbench yang memeriksa sendiri>> | PASS |
| CHxx | Confidence check | <<OPEN~TERBUKA>> |
| requirements | <<Interfaces, HDS, decision records, change control, progress baseline~Interface, HDS, catatan keputusan, change control, progress baseline>> | PASS |
| evidence | <<Commands, versions, hashes, waveforms, logs, assertions, coverage, PASS, FAIL and repair PASS~Perintah, versi, hash, gelombang, log, assertion, coverage, PASS, FAIL, dan PASS setelah perbaikan>> | PASS |
| final | <<P0 and P1 ledger~Catatan P0 dan P1>> | <<Due on Day 4~Diserahkan pada Hari 4>> |

## <<Acceptance of BRAMANTIO-D01 (30-day WBS)~Penerimaan BRAMANTIO-D01 (WBS 30 hari)>>

| <<Required~Yang diminta>> | <<Section or evidence~Bagian atau bukti>> | Status |
|---|---|---|
| <<Logic diagrams~Diagram logika>> | 0.5.2, 1.6, 1.7, 2.7, 3.7.2, 4.5.1, 5.2.1, 6.3 | PASS |
| <<RTL and testbenches~RTL dan testbench>> | <<rtl and tb folder of each chapter~Folder rtl dan tb di setiap bab>> | PASS |
| <<Independent models~Model independen>> | <<model folder of each chapter~Folder model di setiap bab>> | PASS |
| <<Waveforms~Gelombang (waveform)>> | <<Under every RTL exercise and in evidence/CHxx/waves~Di setiap latihan RTL dan di evidence/CHxx/waves>> | PASS |
| <<manifest.json, pull request and replay by a reviewer~manifest.json, pull request, dan pengulangan oleh reviewer>> | <<Done when the work is sent to the team repository~Dilakukan saat pekerjaan dikirim ke repository tim>> | <<OPEN~TERBUKA>> |

## <<Day 1 gate~Gate Hari 1>>

| <<Requirement~Syarat>> | <<Evidence~Bukti>> | Status |
|---|---|---|
| <<Components derived from their specification~Komponen diturunkan dari spesifikasinya>> | <<HDS and interface tables were committed before the first run of Chapters 2 to 6~HDS dan tabel interface di-commit sebelum pengujian pertama Bab 2 sampai 6>> | PASS |
| <<A machine word activates the correct ALU operation~Machine word mengaktifkan operasi ALU yang benar>> | <<0x00C283B3 selects ADD and gives 18~0x00C283B3 memilih ADD dan menghasilkan 18>> | PASS |
| <<Every block has an oracle and a test that can detect a defect~Setiap blok memiliki oracle dan pengujian yang dapat menemukan cacat>> | <<75 of 75 injected defects detected~75 dari 75 cacat yang disuntikkan ditemukan>> | PASS |
| <<Participant can explain and repeat the work~Peserta dapat menjelaskan dan mengulang pekerjaan>> | Confidence check | <<OPEN~TERBUKA>> |

## <<Final clean reproduction~Pengulangan akhir dari salinan bersih>>

<<Two new containers cloned only the committed files (revision 3faaa27) and ran every chapter. Later commits changed only the report, its diagrams and supporting documents. This was a second environment on the same PC, not a second person.~Dua container baru hanya mengambil file yang sudah di-commit (revisi 3faaa27) dan menjalankan semua bab. Commit setelahnya hanya mengubah laporan, diagram, dan dokumen pendukungnya. Ini adalah lingkungan kedua pada PC yang sama, bukan orang kedua.>>

| <<Item~Hal>> | <<Result~Hasil>> |
|---|---|
| <<Clean checks (two simulators, lint, synthesis)~Pemeriksaan bersih (dua simulator, lint, sintesis)>> | <<132 of 132 PASS~132 dari 132 PASS>> |
| <<Injected defects detected, then repaired~Cacat yang ditemukan, lalu diperbaiki>> | <<75 of 75~75 dari 75>> |
| <<Notebooks executed~Notebook yang dijalankan>> | <<29 of 29 PASS~29 dari 29 PASS>> |
| <<Assembler cross-check~Pemeriksaan silang assembler>> | <<610 of 610 equal~610 dari 610 sama>> |

<<Full log: evidence/DAY1/clean_reproduction.log.~Log lengkap: evidence/DAY1/clean_reproduction.log.>>

## <<Open items~Hal yang masih terbuka>>

| <<Item~Hal>> | <<Needed from~Diperlukan dari>> |
|---|---|
| <<Confidence checks for Chapters 0 to 6~Confidence check Bab 0 sampai 6>> | <<Participant~Peserta>> |
| <<Accept or change the eight decision records~Menerima atau mengubah delapan catatan keputusan>> | <<Participant~Peserta>> |
| <<ai_review record (0.9.1)~Catatan ai_review (0.9.1)>> | <<Participant~Peserta>> |
| <<Review and reproduction by a second person~Peninjauan dan pengulangan oleh orang kedua>> | <<Peer~Rekan>> |
| <<Reset style: Chapter 3 uses synchronous active-high, Chapter 7 uses asynchronous active-low~Gaya reset: Bab 3 memakai sinkron aktif-tinggi, Bab 7 memakai asinkron aktif-rendah>> | <<Decision before Day 2 integration~Keputusan sebelum integrasi Hari 2>> |
| <<FPGA board (main choice Arty A7-100T) for Chapter 18, ready by Day 5~Board FPGA (pilihan utama Arty A7-100T) untuk Bab 18, siap paling lambat Hari 5>> | <<Participant~Peserta>> |

## <<What Day 1 does not prove~Yang tidak dibuktikan oleh Hari 1>>

- <<No timing, FPGA, ASIC or silicon result.~Tidak ada hasil timing, FPGA, ASIC, atau silikon.>>
- <<No complete instruction execution: there is no program counter, memory access or write-back yet.~Belum ada eksekusi instruksi lengkap: belum ada program counter, akses memori, atau write-back.>>
- <<Random and boundary tests cannot cover every 32-bit input.~Pengujian acak dan nilai batas tidak dapat mencakup setiap input 32-bit.>>
