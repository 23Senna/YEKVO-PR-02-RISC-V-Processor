# Chapter 12: Understanding BIBC for Microprocessor Design (PR-D3.12)

## 12.1 Opening Engineering Question: Where Does Processor Truth Live?

### 12.1.3 Step 1 - Need: Begin with the Engineering Problem

Kebutuhan ditulis tanpa solusi. Contoh dari paket lab: "One wrong instruction word shall not damage the stored results." Kalimat ini tidak menyebut caranya.

## 12.3 Step 6 - Representation: Convert Prose into Something Engineers Can Test

### 12.3.2 Step 8 - From Architecture to HDS and Verification Obligation

Kebutuhan "start in a known way" menjadi lima kebutuhan yang dapat diuji. Lihat DOC12-002 pada 12.9.2.

## 12.4 The Five Layers of Engineering Truth

| Layer | File proyek ini | Pertanyaan |
|---|---|---|
| 1 Normative | ISA RISC-V, data proses dari pembuat chip | Aturan luar mana yang mengikat? |
| 2 Project | HDS, tabel interface, catatan keputusan | Apa yang kita putuskan? |
| 3 Executable | Model Python, test vector, assertion | Hasil apa yang diharapkan? |
| 4 Implementation | RTL | Bagaimana dibuat? |
| 5 Evidence | Log, trace, coverage, waveform | Apa yang teramati? |

### 12.4.2 Document Authority Is Not the Same as Document Detail

Lapisan bawah tidak pernah mengoreksi lapisan atas. Di dalam lapisan 2, perubahan yang disetujui atau revisi yang lebih baru berlaku. Catatan: ADR-CH12-001, Status: Accepted.

## 12.6 Traceability Is a Causal Graph, Not a Spreadsheet Ritual

### 12.6.1 Contradictions, Gaps, and Stale Documents Are Engineering Findings

Temuan dalam dokumen kami sendiri. Tidak ada yang disembunyikan atau dikarang.

| Temuan | Keadaan |
|---|---|
| Tidak ada kebutuhan pengguna tertulis untuk EduRV-32 | OPEN |
| Edisi dokumen ISA RISC-V tidak pernah dicatat | OPEN |
| Bagian buku 11.4.2 mencetak empat lebar port yang salah | Proyek memakai 11.5.3 |
| 269 port pada tabel interface Bab 2 sampai 11 dibandingkan dengan RTL | 0 perbedaan |

### 12.6.2 Document-to-Signal BIBC: Turn a Claim into an Observable Signature

Matriks kebutuhan ke waveform untuk HDS-CORE-001 sampai 040. Setiap aturan dicari pada 12.876 baris trace RTL. 25 kebutuhan terlihat pada waveform; 15 memerlukan bukti lain. Tabel lengkap: evidence/CH12/requirement_waveform_matrix.csv. Baris utama:

| HDS-CORE | Sinyal | Tanda yang diharapkan | Kasus | Pelanggaran |
|---|---|---|---|---|
| 003 | rst_n, PC | PC = 0 setelah reset | 433 | 0 |
| 014 | mem_read, rd_we | Load ke x0: 1 dan 0 | 83 | 0 |
| 015 | mem_write, rd_we | Store: rd_we = 0 | 945 | 0 |
| 017 | status | FENCE, ECALL, EBREAK: deferred | 417 | 0 |
| 018 | status | Encoding tidak dikenal: illegal | 15 | 0 |
| 021 | status, next_pc | Status lain: PC tetap | 459 | 0 |
| 022 | status, rd_we | Status lain: 0 | 459 | 0 |
| 023 | status, mem_write | Status lain: 0 | 459 | 0 |
| 024 | status | access_misaligned | 15 | 0 |
| 025 | status | target_misaligned | 9 | 0 |

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=SYS12-001 Matrix}}

## 12.8 BIBC Documentation Lab: Find the First Contradiction

### 12.8.3 Mini-Project: Build a Processor Documentation Baseline

**Result: PASS.** Baseline mencatat 906 file dari revisi Bab 11 dalam struktur folder Appendix C: CH12/BIBC_INPUT_PACK.

| Kelompok | Keadaan | File |
|---|---|---|
| 01 normative | Di luar repository; edisi ISA tidak dicatat | 0 |
| 02 product_system | Tidak tersedia | 0 |
| 03 architecture | Ada | 32 |
| 04 hds_interfaces | Ada | 21 |
| 05 models | Ada | 124 |
| 06 implementation | Ada | 53 |
| 07 verification | Ada | 581 |
| 08 firmware | Ditunda ke bab berikutnya | 0 |
| 09 asic, 10 prototype_silicon | Belum tersedia | 0 |
| 11 manufacturing_lifecycle | Tidak berlaku | 0 |
| 12 governance | Ada | 19 |
| 13 student_analysis | Ada | 76 |

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=CH12 Mini-project}}

## 12.9 AI Companion: Use AI to Accelerate Reading, Not Transfer Authority

### 12.9.2 Chapter 12 Exercise Tracks

Paket lab: 20 dokumen dengan nama D01 sampai D20. Sebagian adalah file proyek asli; sebagian ditulis untuk latihan ini dengan masalah yang sengaja ditanam. Asalnya ada di CH12/lab_pack_key.csv. Semua jawaban yang diharapkan ditulis dengan tangan sebelum pengujian pertama.

Perintah: `python3 common/scripts/run.py CH12`.

![Regresi Bab 12](evidence/CH12/captures/regression.png)

#### NB12-001: Build a Document Inventory

**Result: PASS.** Setiap file memiliki satu ID, ukuran, dan SHA-256. 12 dari 20 dokumen tidak menyebut revisi, dan tidak satu pun disebut current. Prediksi tangan: 13. Hitungan tangan salah; tabel tangan benar.

| Kebaruan | Dokumen |
|---|---|
| current | D01, D02, D04, D05, D15 |
| superseded | D03 |
| candidate | D18 |
| salinan D04 | D19 |
| unknown | 12 lainnya |

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=NB12-001}}

#### NB12-002: Authority-Layer Classifier

**Result: PASS.** 20 dari 20 sesuai prediksi. Program hanya membaca isi dokumen.

{{csv evidence/CH12/authority_map.csv|file,name,family,confidence}}

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=NB12-002}}

#### NB12-003: Traceability Graph Builder

**Result: PASS.** Fitur: instruksi yang tidak ditangani tidak pernah menulis memori. 8 jalur lengkap dari kebutuhan ke bukti. Garis penuh = tertulis di file; garis putus = kesimpulan kami; titik-titik = belum ada.

![Graf traceability untuk HDS-CORE-023](evidence/CH12/captures/trace_graph.png)

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=NB12-003}}

#### NB12-004: Contradiction Detector

**Result: PASS.** 16 pasangan berbeda tentang alamat reset, sesuai prediksi. Lebar store strobe tidak memiliki konflik. Program menyebut kedua sumber dan tidak memilih.

| Alamat reset | Dokumen |
|---|---|
| 00000000 | D02 (arsitektur), D04 (kebutuhan 1.1), D15 (permintaan perubahan), D19 (salinan) |
| 00000080 | D03 (kebutuhan 1.0), D06 (gambar), D09 (RTL), D10 (pengujian) |

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=NB12-004}}

#### DOC12-001: Document Card for an Unknown Artifact

**Result: PASS.** File tanpa nama itu adalah timing library dari sebuah makro SRAM. Kartu lengkap: CH12/docs/DOC12-001_document_card.md.

| Kolom | Isi |
|---|---|
| Lapisan | 1 Normative. Pembuat chip memberikan nilai ini; kita harus menerimanya. |
| Revision, tanggal | 1.0.0, 21 Agustus 2025 |
| Klaim | Output berubah setelah tepi clock; alamat harus stabil sebelumnya; luas 140.182,69 mikrometer persegi |
| Tidak dapat mendukung | Bahwa memori menyimpan data dengan benar, atau kecepatan prosesor |
| Terbuka | Status; apakah ada rilis yang lebih baru |

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=DOC12-001}}

#### DOC12-002: Requirement to HDS

**Result: PASS.** Sumber: "After power-up the unit shall start in a known way."

| ID | Kebutuhan |
|---|---|
| HDS-RST-001 | Selama rst_ni = 0, PC harus 00000000, juga tanpa tepi clock |
| HDS-RST-002 | Selama rst_ni = 0 tidak boleh ada commit, permintaan memori, atau strobe |
| HDS-RST-003 | Instruksi di alamat 0 harus commit pada tepi naik pertama dengan rst_ni = 1 |
| HDS-RST-004 | Jika reset datang sebelum tepi clock, instruksi pada siklus itu tidak boleh mengubah apa pun |
| HDS-RST-005 | Register x1 sampai x31 dan memori harus mempertahankan nilainya |

Terbuka: akhir reset yang aman, waktu reset terpendek, output status selama reset.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=DOC12-002}}

#### DOC12-003: Interface Contract Reconstruction

**Result: PASS.** Port memori data dari core Bab 11. Setiap sifat menyebut file sumbernya.

| Sifat | Nilai | Sumber |
|---|---|---|
| mem_addr_o, mem_wdata_o | 32 bit, core ke memori | CH11_interfaces.md, RTL |
| mem_read_o, mem_write_o | 1 bit, core ke memori | CH11_interfaces.md, RTL |
| mem_wstrb_o | 4 bit, strobe 0 = byte terendah | CH11_interfaces.md, RTL |
| mem_rdata_i | 32 bit, siklus yang sama | ADR-CH11-001 |
| Penulisan | Tepi naik clock | Model memori |
| Selama reset | Tidak ada permintaan | ADR-CH11-002 |
| Sinyal tunggu, error memori | Tidak didefinisikan | Kosong |

Konflik dengan bagian buku 11.4.2:

| Port | Buku | RTL |
|---|---|---|
| mem_write_o | out 32 | out 1 |
| mem_wdata_o | out 4 | out 32 |
| mem_wstrb_o | out 32 | out 4 |
| mem_rdata_i | in 1 | in 32 |

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=DOC12-003*}}

#### DOC12-004: First Contradiction and Authority Resolution

**Result: PASS.**

| Langkah | Pernyataan | Alamat reset |
|---|---|---|
| 1 | Kebutuhan D01 | Tidak disebut |
| 2 | Arsitektur D02 | 00000000 |
| 3 | Kebutuhan 1.1 D04 | 00000000 |
| 4 | **Konflik pertama:** RTL D09 | 00000080 |
| 5 | Pengujian D10 | 00000080 |

Kebutuhan 1.1 berlaku, karena permintaan perubahan CR-07 disetujui dan menggantikan 1.0. Ubah RTL, pengujian, dan gambar. Jangan ubah kebutuhan. RTL dan pengujian saling setuju, sehingga pengujian lama memberi PASS walaupun keduanya salah.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=DOC12-004}}

#### DOC12-005: Controlled Change-Impact Analysis

**Result: PASS.** Usulan: memakai kode write-back 3 untuk data load. Pemindaian menemukan setiap file proyek yang memakai selektor itu.

| Tindakan | File | Contoh |
|---|---|---|
| Ubah | 28 | RTL Bab 8 sampai 11, assertion, model, HDS, tabel interface |
| Uji ulang | 9 | Testbench dan notebook |
| Catatan baru | 2 | Prediksi yang dibekukan |

Keputusan yang diusulkan: tolak. Core berfungsi, dan manfaat timing tidak diukur.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=DOC12-005*}}

#### SYS12-001: Requirement to Waveform

**Result: PASS.** Waveform ditulis dari HDS-RST-001 sampai 005 dan HDS-CORE-023 sebelum pengujian. Semua 12 siklus cocok. Program: addi x1, x0, 0x40; sw x1, 0(x1); sebuah store ilegal.

![Prediksi, digambar dari tabel yang ditulis tangan](evidence/CH12/captures/predicted_waveform.png)

![Pengamatan: core. Reset pada 77 ns datang saat store menunggu tepi clock, dan tidak ada yang ditulis.](evidence/CH12/captures/observed_waveform.png)

Pada pengujian pertama, decoder store yang rusak tidak terlihat, karena pemeriksaan keselarasan juga menahan store. Cacat diperkuat lalu ditemukan.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=SYS12-001}}

![Core melakukan commit selama reset](evidence/CH12/waves/SYS12-001_defect1.png)

#### SYS12-002: Evidence Boundary Challenge

**Result: PASS.**

| Artifact | Menunjukkan | Tidak menunjukkan |
|---|---|---|
| Log regresi | 27 pemeriksaan dan 34 cacat berakhir sesuai harapan | Tidak ada error pada program yang tidak dijalankan |
| Tabel coverage | 37 dari 37 instruksi dijalankan | Bahwa titik coverage sudah tepat |
| Hasil sintesis | Tanpa latch, 6.284 sel generik | Kecepatan clock atau luas chip |
| Trace RTL | Store misaligned ini tidak menulis | Bahwa store tidak akan pernah salah menulis |
| Log Spike | 60 program memberi hasil yang sama | Kebijakan henti; itu keputusan kami sendiri |
| Diagram logika | Koneksi yang dimaksud | Bahwa RTL terhubung seperti itu |

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=SYS12-002}}

#### SYS12-003: Reproducibility Record

**Result: PASS.** Regresi Bab 11 diulang dari salinan bersih dalam container baru. Kriteria, ditetapkan sebelum pengujian: tabel hasil, hash sumber, dan trace RTL harus sama.

| Hal | Catatan |
|---|---|
| Perintah | `bash CH12/toolchain/reproduce.sh` |
| Alat | Icarus 14.0, Verilator 5.054, Yosys 0.71 |
| Seed | 20270101 |
| File dibandingkan | 10, semua sama |
| Cacat yang disengaja | Satu angka diubah pada tabel yang dicatat: FAIL. Diperbaiki: PASS. |
| Boleh berbeda | Waktu jalan, nama host, folder |
| Log | evidence/CH12/reproducibility.log |

#### SYS12-004: Ten-Document Engineering Defense

**Result: PASS.** Pembelaan tertulis. Pembelaan lisan: NOT RUN. Klaim: instruksi yang tidak diterima core tidak pernah mengubah nilai yang disimpan.

| No | Dokumen | Lapisan |
|---|---|---|
| 1 | HDS-CH11.md, HDS-CORE-023 | 2 |
| 2 | ADR-CH11-001.md | 2 |
| 3 | CH11_interfaces.md | 2 |
| 4 | CH11/predictions.md | 2 |
| 5 | step_model.py | 3 |
| 6 | core_sva.sv, a_no_bad_memory | 3 |
| 7 | edurv32_singlecycle_core.sv | 4 |
| 8 | results.csv | 5 |
| 9 | defects.csv | 5 |
| 10 | trace_stops_rtl.csv | 5 |

| Yang diminta | Jawaban |
|---|---|
| Kontradiksi | Lebar port pada bagian buku 11.4.2 |
| Hubungan yang hilang | Tidak ada kebutuhan pengguna tertulis; tidak ada review orang kedua |
| Klaim yang ditolak | "Core tidak akan pernah salah menulis." Tidak ada bukti formal. |

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=SYS12-004}}

#### SYS12-005: Independent Document-to-Design Transfer

**Result: PASS.** Paket yang belum dikenal: makro SRAM dari proses terbuka IHP SG13G2 (244 file, Apache License 2.0). Makro: 1024 word x 32 bit. Hanya datasheet yang dibaca sebelum prediksi.

| Operasi | Output sebelum tepi | Output setelah tepi |
|---|---|---|
| Baca word 5 | tidak diketahui | 11223344 |
| Baca word 6 | 11223344 | AABBCCDD |
| Tulis byte 1 dari word 5 | AABBCCDD | AABBCCDD |
| Baca word 5 | AABBCCDD | 1122EE44 |

| Jenis | Pernyataan |
|---|---|
| Fakta | Lebar, luas, dan delay sama pada semua file yang menyebutkannya. Clock ke data adalah 7,32 ns pada corner lambat. |
| Fakta | Data datang satu siklus kemudian. Core Bab 11 mengharapkannya pada siklus yang sama. |
| Kosong | Isi setelah daya menyala; pengukuran silikon; cara satu port melayani pengambilan dan load |
| Rekomendasi | Buat core multi-cycle (Bab 13) dan model memori dengan delay satu siklus. Lalu bandingkan trace arsitektural yang sama. |

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH12/defects.csv|defect,before,with_defect,repaired|exercise=SYS12-005*}}

### 12.9.3 Chapter 12 Readiness Gate

| Yang diminta | Bukti | Status |
|---|---|---|
| Inventaris dan lapisan | NB12-001, NB12-002 | PASS |
| Tinjauan revisi | NB12-001 | PASS |
| Kebutuhan ke arsitektur | NB12-003 | PASS |
| Arsitektur ke HDS | DOC12-002 | PASS |
| HDS ke tanda | 12.6.2 | PASS |
| Kontradiksi | NB12-004, DOC12-004 | PASS |
| Bukti yang kurang | 12.6.1, 12.8.3 | PASS |
| Dokumen ke waveform | SYS12-001 | PASS |
| Dampak perubahan | DOC12-005 | PASS |
| Reproduksibilitas | SYS12-003 | PASS |
| Pembelaan tertulis | SYS12-002, SYS12-004 | PASS |
| Jawaban peserta sendiri | CH12/confidence_check.md: 5 of 10 Yes, 5 Not yet | OPEN |

## 12.10 Bridge to Chapter 13: Change Timing Without Losing Meaning

Core berikutnya boleh memakai lebih banyak siklus clock. Core itu harus mempertahankan hasil PC, register, dan memori yang sama untuk setiap instruksi.
