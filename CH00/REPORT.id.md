# Chapter 0: Before We Build a Processor (PR-D1.00)

## 0.1 Why This Book Is Built, Not Read

### 0.1.2 Build Intuition Before Concept

Siklus BIBC yang diterapkan pada gerbang pertama:

| Langkah | Gerbang AND |
|---|---|
| Notice | Output bernilai 1 hanya saat kedua input bernilai 1 |
| Predict | Jika AND diganti OR, kegagalan pertama terjadi pada a=0, b=1 |
| Observe | Pengujian gagal pada a=0, b=1 |
| Signature | y = 1, seharusnya 0 |
| Intuition | OR cukup satu input aktif; AND memerlukan keduanya |
| Formalize | y = a AND b |
| Implement | CH00/rtl/and_gate.sv |
| Verify | Dua testbench dan satu model independen |
| Decision | Gerbang diterima setelah PASS-FAIL-PASS |
| Reflection | Pengujian yang hanya memakai 00 dan 11 akan menerima gerbang yang salah |

## 0.3 From AI Assistance to an Engineering Knowledge Base

### 0.3.1 The Evidence Ladder

| Tingkat | Bukti | Status Hari 1 |
|---|---|---|
| V0 | Peninjauan kebutuhan dan interface | Written; review by a second person OPEN |
| V1 | Model acuan independen | PASS |
| V2 | Kompilasi dan lint bersih | PASS |
| V3 | Pengujian terarah yang memeriksa sendiri | PASS |
| V4 | Perbandingan acak dan model | PASS |
| V5 | Assertion dan pemeriksaan formal | Assertions PASS; formal NOT RUN |
| V6 | Peninjauan coverage | Reported in 5.6.2 and 6.6.2 |
| V7 | Peninjauan sintesis dan timing | Synthesis PASS; timing NOT RUN |
| V8 | Validasi FPGA | NOT RUN |

Model acuan dan RTL berasal dari alur kerja yang sama. Buku menganggap kecocokan seperti ini lebih lemah daripada peninjauan oleh orang kedua, sehingga peninjauan itu masih terbuka.

## 0.4 The EduRV-32 Growth Model

### 0.4.1 Toolchain: Start Open, Keep the Flow Reproducible

![Versi tool yang dicetak di dalam container](evidence/CH00/captures/tool_versions.png)

Vivado 2025.2.1 juga terpasang di Windows dan lulus pemeriksaan simulasi dan sintesis kecil (evidence/ENVIRONMENT.md).

### 0.4.2 Repository Structure: A Learning Workspace and an Engineering Record

| Folder | Isi |
|---|---|
| CHxx | Jawaban, prediksi, notebook, model, RTL, pengujian, confidence check |
| requirements | Interface, HDS, catatan keputusan, change control, progress baseline |
| evidence | Perintah, versi, hash, log, gelombang, screenshot |
| final | Catatan P0 dan P1, dipakai pada Hari 4 |
| common | Skrip bersama |

## 0.5 The Document Hierarchy You Will Learn to Use

### 0.5.2 First Experiment: One Gate, End to End

![Diagram logika: gerbang dan model acuan menerima input yang sama](evidence/CH00/captures/logic_diagram.png)

| a | b | y yang diharapkan | y yang diamati |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 1 | 0 | 0 |
| 1 | 0 | 0 | 0 |
| 1 | 1 | 1 | 1 |

Rantai: kebutuhan, tabel, RTL, testbench, model, simulasi, hasil. Model (CH00/model/and_model.py) tidak menyalin RTL.

## 0.6 PASS-FAIL-PASS: Prove That the Test Can Detect a Defect

| Langkah | Desain | Hasil |
|---|---|---|
| 1 | y = a AND b | PASS |
| 2 | Cacat: y = a OR b | FAIL pada a=0, b=1, y=1, seharusnya 0 |
| 3 | Diperbaiki, sama persis dengan aslinya | PASS |

![Pengujian PASS-FAIL-PASS dengan perintah dari buku](evidence/CH00/captures/pass_fail_pass.png)

### 0.6.1 Waveforms Are for Diagnosis, Not for Declaring Correctness

![Screenshot GTKWave gerbang yang benar: y bernilai 1 hanya saat a dan b bernilai 1](evidence/CH00/captures/gtkwave_clean.png)

![Screenshot GTKWave gerbang yang cacat](evidence/CH00/captures/gtkwave_defect.png)

![Gelombang gerbang yang cacat dengan keterangan](evidence/CH00/waves/CH00 AND gate_defect1.png)

## 0.7 Exercises Without a Single Correct Output

### 0.7.1 The Chapter Artifact Contract

| Artefak | Lokasi |
|---|---|
| Notebook konsep | Folder notebook, Bab 1 sampai 6 |
| Tabel interface | requirements/interfaces |
| RTL dan testbench yang memeriksa sendiri | Folder rtl dan tb di setiap bab |
| Assertions | Folder sva, Bab 2 sampai 6 |
| Pengujian cacat | evidence/CHxx/defects.csv |
| Latihan ISA | answers.md, Bab 1 sampai 6 |
| Keputusan engineering | requirements/adr |
| Catatan kemajuan | requirements/progress_baseline.md |
| Manifest bukti | ip_manifest.md di setiap bab |
| Confidence check | confidence_check.md di setiap bab (OPEN) |

### 0.7.2 Interface Freeze and Change Control

| Interface yang dibekukan | Dipakai tanpa perubahan oleh |
|---|---|
| Port dan kode operasi ALU (Bab 4) | Bab 5 dan 6 |
| Port dan timing register file (Bab 5) | Bab 6 |

Perubahan pada pengujian, model, dan desain pada Hari 1 tercantum di requirements/change_control.md.

## 0.9 Chapter-by-Chapter Roadmap

### 0.9.1 Chapter 0 Mini-Project: Reproducible Engineering Baseline

| Bagian | Tugas | Hasil | Bukti |
|---|---|---|---|
| Environment | Memasang tool dan mencatat versinya | PASS | evidence/CH00/tool_versions.txt |
| Environment | Membuat repository dan commit awal yang bersih | PASS | Commit Git 05c0bed |
| Executable evidence | Gerbang AND PASS, cacat OR FAIL, perbaikan PASS | PASS | evidence/CH00/pass_fail_pass.log |
| Documentation | README berisi cara pemasangan dan perintah | PASS | README.md |
| Documentation | Log | PASS | evidence/CH00/regression.log |
| Documentation | Catatan engineering satu halaman | PASS | CH00/engineering_notebook.md |
| Documentation | Catatan ai_review, jika dipakai | PASS | ai_review/day1.md |
| Documentation | Daftar keterbatasan lingkungan | PASS | CH00/open_limitations.md |
| Independent reproduction | Mengulang dari salinan bersih hanya dengan README | PASS | evidence/DAY1/clean_reproduction.log |

Pemeriksaan Bab 0 (dua simulator, lint, dan sintesis): 8 of 8 PASS, tercantum di evidence/CH00/results.csv.

Seluruh pekerjaan Hari 1 juga diulang dari salinan bersih (revisi 3faaa27) di dua container baru pada PC yang sama, bukan oleh orang kedua. Commit setelahnya hanya mengubah laporan, gambar, dan dokumen pendukungnya.

| Salinan bersih, Bab 0 sampai 6 | Hasil |
|---|---|
| Pemeriksaan bersih (dua simulator, lint, sintesis) | 132 of 132 PASS |
| Cacat yang ditemukan, lalu diperbaiki | 75 of 75 |
| Notebook yang dijalankan | 29 of 29 PASS |
| Pemeriksaan silang assembler | 610 of 610 equal |

## 0.10 Engineering Decision: What Counts as Done?

Sebuah blok selesai jika interface sudah ditulis, model tersedia, RTL dapat dikompilasi dan lulus lint, pengujian dan assertion lulus, cacat yang diminta ditemukan, sintesis tanpa peringatan yang tidak dijelaskan, dan batasannya dicatat. Bab 0 hanya membuktikan satu gerbang dalam simulasi, bukan timing, FPGA, atau fungsi prosesor.

### 0.10.2 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 4 of 16 Yes, 12 Not yet (CH00/confidence_check.md).
