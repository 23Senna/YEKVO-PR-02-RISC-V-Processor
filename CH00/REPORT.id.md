# Bab 0 - Dasar Kerja yang Dapat Diulang (PR-D1.00)

**Tujuan.** Menunjukkan bahwa lingkungan kerja dapat melakukan kompilasi, menjalankan simulasi, gagal saat seharusnya gagal, dan pulih kembali.

## 0.1 Pekerjaan yang diselesaikan

| Tugas dari buku | Hasil | Bukti |
|---|---|---|
| Memasang tool dan mencatat versinya | PASS | evidence/CH00/tool_versions.txt |
| Membuat repository dan commit awal yang bersih | PASS | Commit Git "Clean environment baseline" |
| Gerbang AND, PASS-FAIL-PASS | PASS | evidence/CH00/pass_fail_pass.log |
| Model independen gerbang, dibandingkan dengan RTL | PASS | CH00/model/and_model.py |
| README berisi cara pemasangan dan perintah | PASS | README.md |
| Catatan engineering satu halaman | PASS | CH00/engineering_notebook.md |
| Daftar keterbatasan | PASS | CH00/open_limitations.md |
| Mengulang dari salinan bersih | PASS | evidence/DAY1/clean_reproduction.log |

## 0.2 Versi tool

![Versi tool yang dicetak di dalam container](evidence/CH00/captures/tool_versions.png)

Vivado 2025.2.1 juga terpasang di Windows dan lulus pemeriksaan simulasi dan sintesis kecil (evidence/ENVIRONMENT.md).

## 0.3 Percobaan gerbang AND

![Diagram logika: gerbang dan model acuan menerima input yang sama](evidence/CH00/captures/logic_diagram.png)

Prediksi: dengan cacat OR, kegagalan pertama terjadi pada a=0, b=1. Pengamatan: sama.

| Langkah | Desain | Hasil |
|---|---|---|
| 1 | y = a AND b | PASS |
| 2 | Cacat: y = a OR b | FAIL pada a=0, b=1, y=1, seharusnya 0 |
| 3 | Diperbaiki, sama persis dengan aslinya | PASS |

![Pengujian PASS-FAIL-PASS dengan perintah dari buku](evidence/CH00/captures/pass_fail_pass.png)

![Tangkapan GTKWave gerbang yang benar: y bernilai 1 hanya saat a dan b bernilai 1](evidence/CH00/captures/gtkwave_clean.png)

![Tangkapan GTKWave gerbang yang cacat](evidence/CH00/captures/gtkwave_defect.png)

![Gelombang gerbang yang cacat dengan keterangan](evidence/CH00/waves/CH00 AND gate_defect1.png)

## 0.4 Pemeriksaan lain

{{csv evidence/CH00/results.csv}}

## 0.5 Pengulangan dari salinan bersih

Sebuah container baru hanya mengambil file yang sudah di-commit, menjalankan perintah README, dan mendapat hasil yang sama: 8 dari 8 pemeriksaan lulus, dan cacat ditemukan oleh kedua testbench lalu diperbaiki. Ini adalah lingkungan kedua pada PC yang sama, bukan orang kedua.

## 0.6 Batasan

Hasil ini membuktikan perilaku satu gerbang dalam simulasi. Hasil ini tidak membuktikan timing, perilaku FPGA, atau fungsi prosesor.
