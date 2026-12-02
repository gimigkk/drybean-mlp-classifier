# Project Plan — KOM1327 Proyek Akhir (Topik 7)
**Klasifikasi Jenis Kacang Menggunakan Artificial Neural Network (MLP)**

Dokumen ini menjadi *single source of truth* tim dari awal hingga pengumpulan final. Seluruh keputusan teknis, pembagian kerja, dan jadwal merujuk pada `Panduan_Proyek_Akhir_KOM1327.pdf` (Ilmu Komputer IPB University, 2026/2027).

---

## 1. Identitas & Pembagian Peran (Panduan Hal. 8)

- **Topik**: Topik 7 — Klasifikasi Jenis Kacang Menggunakan Artificial Neural Network (CLO5, CLO6)
- **Target Selesai Internal**: **Kamis, 10 Desember 2026** *(buffer ujian mulai 11 Des)*
- **Batas Akhir Resmi**: **Sabtu, 12 Desember 2026, pukul 23.59 WIB**

| Kode | Nama | NIM | Peran Utama | Fokus Deliverable |
| :--- | :--- | :--- | :--- | :--- |
| **Anggota A** | Naufal Indra Rizky | M0403241171 | Formulasi masalah, tinjauan metode, perancangan eksperimen | Proposal/progrep, Bab 1–2 & 4–5 laporan, desain eksperimen |
| **Anggota B** | Zidny Ilman Nafi | M0403241068 | Pengumpulan/persiapan data & representasi input | Audit data, EDA, pipeline cleaning/split/scaling, Bab 3 laporan |
| **Anggota C** | Gilang Muhamad Widiagung | M0403241117 | Implementasi algoritme utama, pengujian, reproduksibilitas | `notebook.ipynb` end-to-end, eksperimen DT & MLP, seed & waktu latih |
| **Anggota D** | Daffa Nasywan Islamy | M0403241037 | Evaluasi, visualisasi, analisis hasil, integrasi dokumentasi | Grafik evaluasi, analisis error, Bab 6–9 laporan, slide final, log kontribusi |

> **Aturan Kolaborasi**: Semua anggota wajib memahami alur kode, perhitungan metrik, dan konsep *backpropagation* (dosen dapat menguji individu).

---

## 2. Batasan & Aturan Wajib (Panduan Hal. 1 & 7)

1. **Library diperbolehkan penuh** untuk Topik 7: `scikit-learn` (`MLPClassifier`, `DecisionTreeClassifier`, `StandardScaler`), `pandas`, `numpy`, `matplotlib`/`seaborn`. Tidak wajib menulis *backpropagation* dari nol, tetapi wajib mampu menjelaskan mekanismenya secara konseptual.
2. **Hanya fitur numerik tabular**: Dilarang/tidak perlu memproses citra mentah atau melatih CNN.
3. **Tidak perlu aplikasi web/mobile**: 1 Jupyter Notebook/Colab yang berjalan mulus dari awal sampai akhir (`Restart & Run All`) sudah memenuhi syarat.
4. **Reproduksibilitas**: Kunci `RANDOM_SEED = 42` pada split data dan seluruh model.
5. **Penggunaan akademik & pengungkapan AI**: Cantumkan sitasi sumber dataset dan ungkapkan pemanfaatan AI generatif secara transparan di laporan & log kontribusi.

---

## 3. Audit Dataset Asli (`data/DryBeanDataset/`)

- **Sumber**: UCI Machine Learning Repository — *Dry Bean Dataset* (ID 602)
- **Tautan**: `https://archive.ics.uci.edu/dataset/602/dry+bean+dataset`
- **File lokal**: `data/DryBeanDataset/Dry_Bean_Dataset.xlsx` / `.arff`
- **Dimensi**: **13.611** baris × **17** kolom (**16** fitur numerik + **1** label `Class`)
- **Missing values**: **0**
- **Duplikasi persis**: **68 baris** -> **wajib dihapus sebelum split** (tersisa **13.543** sampel unik) untuk mencegah *data leakage* antar split.
- **Rentang skala fitur**: Timpang > 5 orde magnitudo (contoh: `Area` `20.420`–`254.616` vs `ShapeFactor4` `0,9477`–`0,9997`) -> `StandardScaler` wajib bagi MLP.
- **Distribusi Kelas (7 varietas, rasio imbalance ≈ `6,8 : 1`)**:
  - `DERMASON`: 3.546 (26,05%)
  - `SIRA`: 2.636 (19,37%)
  - `SEKER`: 2.027 (14,89%)
  - `HOROZ`: 1.928 (14,17%)
  - `CALI`: 1.630 (11,98%)
  - `BARBUNYA`: 1.322 (9,71%)
  - `BOMBAY`: 522 (3,84%)
- **16 Fitur Numerik**:
  - *12 Dimensi*: `Area`, `Perimeter`, `MajorAxisLength`, `MinorAxisLength`, `AspectRation`, `Eccentricity`, `ConvexArea`, `EquivDiameter`, `Extent`, `Solidity`, `roundness`, `Compactness`
  - *4 Bentuk*: `ShapeFactor1`, `ShapeFactor2`, `ShapeFactor3`, `ShapeFactor4`

---

## 4. Kontrak Preprocessing (Anti-Data Leakage)

Urutan eksekusi **tidak boleh dibalik**:
1. **Deduplikasi**: Hapus 68 baris duplikat persis (sisa 13.543 sampel).
2. **Encoding Target**: `LabelEncoder` pada `Class` (`0..6`), simpan mapping kelas untuk confusion matrix.
3. **Stratified Split (`random_state=42`)**:
   - **Train (70%)**: Pelatihan bobot & bias.
   - **Validation (15%)**: Pemilihan arsitektur & hiperparameter serta pantau overfitting.
   - **Test (15%)**: Evaluasi akhir **satu kali saja** pada model terpilih & baseline. **Dilarang tuning di Test set.**
4. **Standardisasi (`StandardScaler`)**:
   - `scaler.fit(X_train)` **hanya pada `X_train`**.
   - Terapkan `scaler.transform(...)` pada `X_train`, `X_val`, dan `X_test`.

---

## 5. Desain Eksperimen Terkunci

Semua model memakai `random_state=42`. Untuk MLP, konfigurasi dasar: `activation='relu'`, `solver='adam'`, `learning_rate_init=0.001`, `max_iter=300`.

### 5.1 Baseline
- **`DT-Default`**: `DecisionTreeClassifier(random_state=42)` (tanpa batasan kedalaman, untuk melihat perilaku standar + kecenderungan overfitting).
- **`DT-Pruned`** *(pembanding tambahan opsional)*: `DecisionTreeClassifier(max_depth=10, random_state=42)`.

### 5.2 Eksperimen 1 — Variasi Arsitektur Hidden Layer (Wajib >= 3)
- **`MLP-Small`**: `hidden_layer_sizes=(32,)` — 1 hidden layer kecil
- **`MLP-Wide`**: `hidden_layer_sizes=(128,)` — 1 hidden layer besar
- **`MLP-Deep`**: `hidden_layer_sizes=(64, 32)` — 2 hidden layer
- **`MLP-Overcap`** *(opsional jika ingin kontras overfitting kuat)*: `hidden_layer_sizes=(256, 128, 64)`

### 5.3 Eksperimen 2 — Variasi 1 Parameter Pembelajaran (Wajib >= 1)
- Pilih arsitektur terbaik dari Eksperimen 1 berdasarkan **Validation Macro-F1**.
- Variasikan **regularisasi L2 (`alpha`)**: `0.0001` (default), `0.01`, `0.1`, `1.0` untuk mengkaji dampak langsung terhadap *underfitting* dan *overfitting*.

### 5.4 Ablasi Tambahan (Nilai Plus Rubrik)
- **`MLP-NoScale`**: Jalankan arsitektur terbaik pada fitur mentah tanpa `StandardScaler` untuk membuktikan secara empiris urgensi standardisasi.

### 5.5 Metrik & Grafik Wajib
- **Metrik**: `Accuracy`, `Macro-F1` (utama karena imbalance 6,8:1), `Confusion Matrix`, dan `Training Time (s)`.
- **Grafik**:
  1. Distribusi kelas dataset (EDA).
  2. **Train vs Validation Loss Curve per epoch** (pakai loop `partial_fit` agar kedua kurva terekam bersih — default `MLPClassifier.loss_curve_` hanya mencatat training loss).
  3. **Learning Curve** (ukuran data latih vs skor Train/Val) untuk analisis *underfitting*/*overfitting*.
  4. **Confusion Matrix** model MLP terbaik vs Baseline DT pada Test set.
- **Analisis Error**: Identifikasi pasangan kelas yang paling sering tertukar (mis. `DERMASON` vs `SIRA`, `CALI` vs `BARBUNYA`) dan kaitkan dengan kemiripan fitur morfologinya.

---

## 6. Struktur Repositori & Deliverables (Panduan Hal. 8)

```text
.
├── data/DryBeanDataset/        # Dataset asli UCI Dry Bean (ID 602)
├── docs/
│   ├── Panduan_Proyek_Akhir_KOM1327.pdf
│   ├── Project.md              # Master plan ini
│   └── log_kontribusi.md       # Log tugas, bukti kerja, & pengungkapan AI generatif
├── slides/
│   ├── progrep.pdf             # Slide progress report (9 halaman)
│   ├── progrep.html            # Sumber HTML progress report
│   ├── progrep.md              # Bahan presentasi progress report
│   └── presentasi.pdf          # Slide final 8–12 halaman
├── figures/                    # Export PNG semua grafik (300 dpi)
├── notebook.ipynb              # Notebook utama, runnable top-to-bottom
├── laporan.pdf                 # Laporan akhir 6–10 halaman (di luar lampiran)
└── README.md                   # Ringkasan repositori
```

### Checklist 10 Bagian Laporan (6–10 Halaman, Hal. 8)
- [ ] 1. Latar belakang dan tujuan
- [ ] 2. Problem formulation (input, output, ruang lingkup, batasan)
- [ ] 3. Data dan preprocessing (sumber, audit, deduplikasi, split, scaling anti-leakage)
- [ ] 4. Metode dan alasan pemilihan (MLP vs DT, arsitektur, aktivasi, loss, konsep backprop)
- [ ] 5. Rancangan eksperimen (baseline, variasi hidden layer, variasi `alpha`, seed, metrik)
- [ ] 6. Hasil eksperimen (tabel validasi, hasil final test set, grafik loss & learning curve)
- [ ] 7. Analisis kesalahan dan keterbatasan (confusion matrix, pasangan kelas tertukar, limitasi data tabular)
- [ ] 8. Etika (penggunaan akademik, sitasi, transparansi AI generatif)
- [ ] 9. Kesimpulan
- [ ] 10. Referensi

---

## 7. Timeline Eksekusi Padat (Target Selesai 10 Desember)

| Tanggal | Milestone | PJ | Status |
| :--- | :--- | :--- | :--- |
| **2 Des** | Download dataset, audit awal, finalisasi `Project.md` & `progrep.md` | Semua | Selesai |
| **3 Des** | **Progress Report** + finalisasi section EDA & preprocessing pipeline | Semua -> **B** | Pending |
| **4–5 Des** | Implementasi penuh `notebook.ipynb` (DT, MLP configs, variasi `alpha`, ablasi scaling, loss/learning curves) + export `figures/` | **C** | Pending |
| **6 Des** | Analisis hasil, confusion matrix, error analysis -> **CODE FREEZE malam** | **D + A** | Pending |
| **7–8 Des** | Penulisan paralel laporan (A: Bab 1–2, 4–5; B: Bab 3; C: teknis & repro; D: Bab 6–9) | **A, B, C, D** | Pending |
| **9 Des** | Finalisasi `laporan.pdf`, buat `presentasi.pdf` (8–12 slide), lengkapi `log_kontribusi.md` | **D + A** | Pending |
| **10 Des** | **QA & Submit Awal**: `Restart & Run All` notebook dari nol, latihan Q&A backprop 4 anggota, submit repo/folder | **Semua** | Pending |
| **11–12 Des** | Fokus ujian (buffer darurat sebelum deadline 12 Des 23.59 WIB) | — | Buffer |

---

## 8. Bekal Q&A Individu (Wajib Dipahami Keempat Anggota)

1. **Aliran MLP**: Input `16` fitur -> `z = W*x + b` -> aktivasi `ReLU` (`max(0, z)`) di hidden layer -> output `7` neuron dengan `Softmax` -> probabilitas kelas (total = `1`).
2. **Loss & Backpropagation**: *Categorical Cross-Entropy* mengukur selisih prediksi vs label asli -> *backpropagation* menghitung gradien loss terhadap tiap bobot dari output mundur ke input memakai aturan rantai (*chain rule*) -> optimizer Adam memperbarui bobot `W_baru = W_lama - lr * gradien`.
3. **Kenapa `StandardScaler` hanya `fit` di Train?** Jika `fit` memakai data val/test, rata-rata dan standar deviasi data uji bocor ke pelatihan (*data leakage*), membuat skor evaluasi bias/terlalu optimistis.
4. **Kenapa pakai `Macro-F1` selain `Accuracy`?** Kelas `BOMBAY` hanya 3,84% vs `DERMASON` 26,05%. Model yang buruk di kelas minoritas masih bisa dapat *accuracy* tinggi, sedangkan *Macro-F1* memberi bobot setara pada ketujuh kelas.
5. **Kenapa membandingkan dengan Decision Tree?** Untuk membandingkan batas keputusan non-linear halus (MLP) vs partisi *axis-aligned* (pohon) dan menguji apakah kompleksitas MLP memberi peningkatan nyata.

---

## 9. Referensi Utama

- Koklu, M., & Ozkan, I. A. (2020). *Multiclass Classification of Dry Beans Using Computer Vision and Machine Learning Techniques*. Computers and Electronics in Agriculture, 174, 105507. DOI: `10.1016/j.compag.2020.105507`.
- UCI Machine Learning Repository: Dry Bean Dataset (`https://archive.ics.uci.edu/dataset/602/dry+bean+dataset`).
- Panduan Proyek Akhir KOM1327 Kecerdasan Buatan, Program Studi Ilmu Komputer, IPB University, 2026/2027.
