# Chapter 3: Sequential Logic: Giving Hardware a Memory (PR-D1.03)

## 3.1 When Present Inputs Are Not Enough

### 3.1.1 Notice and Predict: Why Did the Output Stay the Same?

**Jawaban.** Dengan input d pada Figure 3.1 di buku dan q = 0 di awal:

| Tepi naik | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| d pada tepi clock | 1 | 1 | 0 | 1 |
| q setelah tepi clock | 1 | 1 | 0 | 1 |
| q yang digambar di buku | 1 | 0 | 1 | 1 |

Di antara tepi clock, output mempertahankan nilainya, apa pun yang terjadi pada d. Garis q yang dicetak di buku tidak sesuai dengan garis d pada tepi 2 dan 3, sehingga tampaknya ada kesalahan gambar.

## 3.6 A Compact HDS for a Sequential Block

Semua blok memakai tepi naik clock dan nonblocking assignment. HDS lengkap ada di requirements/hds/HDS-CH03.md.

| Blok | Reset | Prioritas |
|---|---|---|
| D flip-flop | Tidak ada | - |
| Register, up-counter | 0 | Reset, lalu enable |
| Up/down counter | 0 | Reset, lalu enable, lalu arah |
| Controller tiga state, sequencer | IDLE | Reset, lalu transisi |
| Synchronizer | 0 | Reset, lalu geser |

### 3.6.1 Verification: State Requires Temporal Evidence

| Blok | Assertion temporal |
|---|---|
| D flip-flop | Output sama dengan input sebelumnya |
| Register | Reset, menangkap, menahan |
| Up-counter | Reset, menahan, kembali ke nol |
| Up/down counter | Reset, menahan, underflow |
| Controller tiga state | Reset, pemulihan, busy dan done tidak pernah bersamaan |
| Synchronizer | Latensi dua tepi clock |
| Sequencer | Reset, paling banyak satu output, pemulihan, done selama satu siklus |

Masalah yang ditemukan dan diperbaiki: pada pengujian pertama, Verilator melaporkan kegagalan assertion reset di dua pengujian. Pengujiannya yang salah, bukan desainnya: state ilegal disuntikkan tepat setelah reset. Sekarang penyuntikan berjarak satu siklus dari reset, dan assertion tetap seketat sebelumnya.

### 3.6.2 Notebook Exercise Track

#### NB3-001: Edge-Sampling Model

**Result: PASS.** Tepi clock pada 5, 15, 25, dan 35 menangkap 1, 1, 0, dan 0, sesuai prediksi. Pulsa tambahan di antara dua tepi tidak mengubah apa pun.

![Model sampling pada tepi clock: clock, input data, dan output hasil sampling](evidence/CH03/captures/nb3_001.png)

- Setup dan hold: model menganggap data selalu stabil di sekitar setiap tepi clock.
- Metastabilitas: setiap sampel tepat 0 atau 1, sehingga keadaan yang belum pasti tidak dapat muncul.
- Perubahan di antara tepi tidak berpengaruh, karena state hanya diperbarui pada tepi clock.

#### NB3-002: Register enable model

**Result: PASS.** Menangkap dan menahan sesuai prediksi. Jika enable diabaikan, perbedaan pertama ada pada siklus 2.

| Siklus | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| d | 5 | 6 | 7 | 8 | 9 |
| enable | 1 | 0 | 0 | 1 | 0 |
| q | 5 | 5 | 5 | 8 | 8 |

#### NB3-003: Counter Boundary Campaign

**Result: PASS.**

| Lebar | Periode | Maksimum ke berikutnya | Menahan di maksimum | Menahan di 0 | Reset dekat maksimum |
|---|---|---|---|---|---|
| 2 | 4 | 3 ke 0 | 3 | 0 | 0 |
| 3 | 8 | 7 ke 0 | 7 | 0 | 0 |
| 4 | 16 | 15 ke 0 | 15 | 0 | 0 |
| 5 | 32 | 31 ke 0 | 31 | 0 | 0 |
| 6 | 64 | 63 ke 0 | 63 | 0 | 0 |
| 7 | 128 | 127 ke 0 | 127 | 0 | 0 |
| 8 | 256 | 255 ke 0 | 255 | 0 | 0 |

#### NB3-004: FSM trace

**Result: PASS.**

| Kasus | Urutan state |
|---|---|
| Normal | IDLE, WORK, DONE, IDLE |
| Complete tertunda | IDLE, WORK, WORK, WORK, DONE, IDLE |
| Start berulang | IDLE, WORK, WORK, DONE, DONE, IDLE |
| Pemulihan dari state ilegal | ILLEGAL, IDLE, WORK |

#### NB3-005: Timing Budget

**Result: PASS.** Perhitungan waktu untuk belajar, bukan kemampuan silikon sebenarnya.

| Delay kombinasional | Periode minimum | Frekuensi |
|---|---|---|
| 900 ps | 1260 ps | 794 MHz |
| 1800 ps (nilai dari buku) | 2160 ps | 463 MHz |
| 3600 ps | 3960 ps | 253 MHz |

Nilai dari buku: 120 + 1800 + 90 + 150 = 2160 ps. Sisa 360 ps adalah biaya tetap.

#### NB3-006: Synchronizer Intuition

**Result: PASS.** Konstanta dinormalisasi. MTBF sebenarnya bergantung pada teknologi yang sudah dikarakterisasi dan asumsi analisis yang disetujui.

| Perubahan | Laju kegagalan relatif | MTBF relatif |
|---|---|---|
| Acuan | 1 | 1 |
| Clock tujuan digandakan | 2 | 0.5 |
| Laju kejadian digandakan | 2 | 0.5 |
| Waktu resolusi + 1 konstanta waktu | 0.368 | 2.7 |
| Waktu resolusi + 5 | 0.0067 | 148.4 |

## 3.7 RTL Exercise Track

Perintah: `python3 common/scripts/run.py CH03`. Seed: 20261229.

![Regresi Bab 3](evidence/CH03/captures/regression.png)

#### RTL3-001: One-bit D flip-flop

**Result: PASS.** 160 pemeriksaan. Input juga berubah di antara tepi clock dan setelah tepi turun.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH03/defects.csv|defect,before,with_defect,repaired|exercise=RTL3-001}}

![Tepi aktif salah: output berubah pada tepi turun](evidence/CH03/waves/RTL3-001_defect1.png)

#### RTL3-002: Parameterized register

**Result: PASS.** 618 pemeriksaan dengan lebar 1, 8, dan 32: reset, menangkap, dan menahan.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH03/defects.csv|defect,before,with_defect,repaired|exercise=RTL3-002}}

![Enable hilang: register tidak menahan nilainya](evidence/CH03/waves/RTL3-002_defect1.png)

#### RTL3-003: Up-counter with enable

**Result: PASS.** 3.360 pemeriksaan dengan lebar 2 sampai 8: reset, menahan saat nonaktif, dan kembali ke nol.

![Diagram logika up-counter: reset lebih prioritas daripada enable](evidence/CH03/captures/logic_diagram.png)

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH03/defects.csv|defect,before,with_defect,repaired|exercise=RTL3-003}}

![Counter berhenti di nilai maksimum, tidak kembali ke nol](evidence/CH03/waves/RTL3-003_defect1.png)

#### RTL3-004: Up/Down Counter

**Result: PASS.** 347 pemeriksaan. Prioritas: reset, lalu enable, lalu arah. Yang diuji: turun dari nol, naik dari maksimum, perubahan arah pada siklus berurutan, siklus nonaktif saat arah berubah, dan reset saat enable aktif.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH03/defects.csv|defect,before,with_defect,repaired|exercise=RTL3-004}}

![Counter turun yang berhenti di nol](evidence/CH03/waves/RTL3-004_defect1.png)

#### RTL3-005: FSM Recovery

**Result: PASS.** 336 pemeriksaan. Setiap transisi yang sah diuji. State ilegal yang dipaksakan menghasilkan output nonaktif dan kembali ke IDLE setelah satu tepi clock.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH03/defects.csv|defect,before,with_defect,repaired|exercise=RTL3-005}}

![Pemulihan dari state ilegal dihapus](evidence/CH03/waves/RTL3-005_defect1.png)

#### RTL3-006: Two-flop synchronizer

**Result: PASS.** 122 pemeriksaan latensi dua tepi clock. Simulasi tidak dapat membuktikan perilaku metastabilitas, MTBF, setup, atau hold.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH03/defects.csv|defect,before,with_defect,repaired|exercise=RTL3-006}}

![Blocking assignment: output lebih cepat satu tepi clock](evidence/CH03/waves/RTL3-006_defect1.png)

### 3.7.1 ISA Exercise Track: State Behind Instruction Execution

#### ISA3-001: Program-Counter State Trace

**Result: PASS.**

| Siklus | PC sebelum tepi clock | Kejadian | PC setelah tepi clock |
|---|---|---|---|
| 0 | 0x00000000 | Reset aktif | 0x00000000 |
| 1 | 0x00000000 | Maju normal | 0x00000004 |
| 2 | 0x00000004 | Maju normal | 0x00000008 |
| 3 | 0x00000008 | Branch dipilih | 0x00000020 |

#### ISA3-002: Register Persistence

**Result: PASS.**

| Siklus | Kejadian | x5 yang tersimpan | "Register" kombinasional |
|---|---|---|---|
| 1 | Tidak ada tulis | 7 | Tanpa nilai |
| 2 | Instruksi lain | 7 | Tanpa nilai |
| 3 | Tulis 42 | 42 | 42 |
| 4 | Baca x5 | 42 | Tanpa nilai |

Blok kombinasional hanya mengikuti input saat ini. Ketika data tulis hilang, nilainya ikut hilang, sehingga blok ini tidak dapat menyimpan state program.

#### ISA3-003: Retirement Counter

**Result: PASS.**

| Pertanyaan | Jawaban |
|---|---|
| Kapan bertambah? | Saat satu instruksi selesai pada siklus itu |
| Kapan menahan nilainya? | Saat stall, flush, atau siklus tanpa instruksi yang selesai |
| Apa arti kembali ke nol? | Hitungan adalah modulo 2^N; software melihat angka kecil setelah angka besar |
| Mengapa lebarnya masalah spesifikasi? | Software dapat melihatnya, dan lebar ini membatasi lamanya pengukuran |

#### ISA3-004: State Inventory

**Result: PASS.**

| Struktur | Kelompok |
|---|---|
| PC | Arsitektural |
| Register file umum | Arsitektural |
| CSR | Arsitektural (belum ada di profil saat ini) |
| Register pipeline | Mikroarsitektural |
| FSM permintaan memori | Interface |
| Bit interrupt pending | Belum ditentukan |
| Output kombinasional decoder | Bukan state; dihitung ulang setiap siklus |

### 3.7.2 Integrated Mini Project: A Verified Control Sequencer

**Result: PASS.** 358 pemeriksaan terhadap tabel transisi independen (evidence/CH03/sequencer_trace.csv).

![Diagram state Control Sequencer](evidence/CH03/captures/state_diagram.png)

| State | load_enable | execute_enable | done |
|---|---|---|---|
| IDLE | 0 | 0 | 0 |
| LOAD | 1 | 0 | 0 |
| EXECUTE | 0 | 1 | 0 |
| DONE | 0 | 0 | 1 |
| Ilegal (4 sampai 7) | 0 | 0 | 0 |

![Screenshot GTKWave Control Sequencer yang benar: jejak clock dan reset](evidence/CH03/captures/gtkwave_sequencer.png)

Kesepuluh urutan yang diminta sudah tercakup: reset ke IDLE, start ke LOAD, load tertunda, pindah ke EXECUTE, execute tertunda, DONE, kembali ke IDLE, start berulang, pemulihan dari state ilegal, dan reset dari setiap state aktif.

Cacat yang disengaja, lalu diperbaiki:

{{csv evidence/CH03/defects.csv|defect,before,with_defect,repaired|exercise=Control Sequencer}}

![Transisi LOAD ke EXECUTE dihapus: state tetap di 1](evidence/CH03/waves/Control Sequencer_defect1.png)

**Keputusan output ADR-CH03-001:** output Moore, sehingga hanya bergantung pada state yang tersimpan dan stabil selama satu siklus penuh. Status: accepted.

**Refleksi.** Prosesor multi-cycle memakai pola yang sama: fetch, decode, execute, dan write-back menggantikan LOAD dan EXECUTE, dan setiap state menunggu sinyal selesainya sendiri. Bus controller melakukan hal yang sama dengan request dan acknowledge.

## 3.8 AI Companion: Review Temporal Meaning, Not Just Syntax

### 3.8.1 Engineering Decision: Sequential Design Baseline

ADR-CH03-002: blok Bab 3 memakai reset sinkron aktif-tinggi, sesuai acuan buku. Bab 7 memakai reset asinkron aktif-rendah, sehingga blok baru mulai Hari 2 memakai gaya itu. ALU, register file, dan decoder tidak memiliki reset. Status: accepted.

## 3.9 EduRV-32 Processor Progress

| Dari bab sebelumnya | Baru | Belum ada |
|---|---|---|
| Blok kombinasional | Flip-flop, register, counter, state machine, synchronizer | Aritmetika, register file |

### 3.9.1 Engineering Confidence Check

OPEN. Dijawab oleh peserta: 4 of 24 Yes, 20 Not yet (CH03/confidence_check.md).
