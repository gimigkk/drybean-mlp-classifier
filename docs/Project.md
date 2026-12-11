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

## 5. Desain Eksperimen Terkunci (Implementasi Final)

Semua eksperimen dievaluasi pada 5 benih acak (`SEEDS = [42, 7, 123, 2024, 31337]`, split data tetap pada `RANDOM_SEED = 42`). Konfigurasi dasar MLP: `solver='adam'`, `max_iter=500` hingga konvergen penuh.

### 5.1 Baseline
- **`DT-Default`**: `DecisionTreeClassifier` tanpa batasan kedalaman.
- **`DT (max_depth=10)`**: pembanding pohon pangkas tetap.
- **`DT-Tuned`**: penyetelan 5-fold CV pada data latih (`max_depth` × `min_samples_leaf`) -> terpilih `max_depth=14, min_samples_leaf=20`.

### 5.2 Eksperimen 1–3, Penyetelan Terpadu CV, & Seleksi Model Final
- **E1 (Arsitektur Hidden Layer):** `(32,)`, `(128,)`, `(64, 32)`, dan `(256, 128, 64)` dengan `activation='relu'`, `learning_rate_init=0.001`.
- **E2a–E2b (Parameter Pembelajaran):** `learning_rate_init ∈ {0.0001, 0.001, 0.01}` dan regularisasi L2 `alpha ∈ {0.0001, 0.01, 0.1, 1.0}`.
- **A1 (Ablasi Scaling):** melatih konfigurasi terbaik E2 tanpa `StandardScaler` pada fitur mentah.
- **E3 (Penanganan Imbalance SMOTE):** menguji `SMOTE` di dalam `imblearn.pipeline.Pipeline` (eksklusif di data latih) pada MLP dan DT tertala.
- **Tuning Gabungan 5-Fold CV (`GridSearchCV`):** pencarian serentak `hidden × alpha × {tanpa, dengan SMOTE}` pada data latih (`CV Macro-F1` terbaik: `(32,), alpha=0.001, tanpa SMOTE`).
- **Seleksi Kandidat & Ensemble (Validation Set):** membandingkan model bertahap, pemenang CV-grid, `lr=0.003`, aktivasi `tanh`, `early_stopping=True`, `PowerTransformer`, serta *soft-voting ensemble* `5×MLP` -> terpilih **`Ensemble 5×MLP (32,) + tanh + Adam (lr=0.001) + L2 (alpha=0.001)`** tanpa SMOTE (`Val Macro-F1 = 0.9407`).

### 5.3 Metrik, Uji Statistik, Interpretabilitas, & Grafik
- **Metrik & Uji Statistik:** `Accuracy`, `Macro-F1`, `Confusion Matrix` (jumlah & ternormalisasi), waktu latih, waktu inferensi (`ms/1000 sampel`), *Bootstrap 95% CI* (1.000 ulangan), dan uji eksak **McNemar** (`MLP` vs `DT-Tuned`).
- **Grafik (`figures/01`–`14`):** EDA distribusi & korelasi (`01`–`02`), *loss curve* 3 konfigurasi & *learning curve* (`03`), *confusion matrix* (`04`, `13`), analisis overlap `DERMASON` vs `SIRA` (`05`), *Permutation Importance* setara MLP vs DT (`06`), LIME lokal (`07`), ablasi subset fitur (`08`), kurva tuning DT (`09`), heatmap CV-grid (`10`), ringkasan multi-seed (`11`), *bootstrap CI* (`12`), dan SHAP global per kelas (`14`).
- **Demo Forward Pass Manual:** verifikasi perhitungan NumPy lapisan demi lapisan pada 1 sampel uji dibandingkan dengan `predict_proba` (`selisih = 0.0`).

---

## 6. Struktur Repositori & Deliverables (Panduan Hal. 8)

```text
.
├── data/DryBeanDataset/        # Dataset asli UCI Dry Bean (ID 602, lisensi CC BY 4.0)
├── docs/
│   ├── Panduan_Proyek_Akhir_KOM1327.pdf
│   ├── Project.md              # Master plan ini
│   └── log_kontribusi.md       # Log tugas, bukti kerja, & pengungkapan AI generatif
├── slides/
│   ├── progrep.pdf             # Slide progress report (9 halaman)
│   ├── progrep.html            # Sumber HTML progress report
│   ├── progrep.md              # Bahan presentasi progress report
│   ├── presentasi.pdf          # Slide final 12 halaman (diperbarui rekan tim)
│   └── presentasi.pptx         # Slide final beranimasi PPTX
├── figures/                    # 14 grafik hasil eksperimen & XAI (300 DPI)
├── results/                    # 22 tabel CSV hasil & results_summary.json
├── notebook.ipynb              # Notebook utama (45 sel, 5 seed)
├── requirements.txt            # Daftar dependensi Python
├── laporan.docx                # Laporan akhir format PPTA IPB 2026
├── laporan.pdf                 # Ekspor PDF laporan akhir (10 halaman isi Bab I–V)
└── README.md                   # Ringkasan repositori
```

### Checklist 10 Bagian Laporan (6–10 Halaman di Luar Lampiran, Hal. 8)
- [x] 1. Latar belakang dan tujuan
- [x] 2. Problem formulation (input, output, ruang lingkup, batasan)
- [x] 3. Data dan preprocessing (sumber, lisensi CC BY 4.0, audit, deduplikasi, split, `Pipeline` anti-leakage)
- [x] 4. Metode dan alasan pemilihan (MLP vs DT, arsitektur, aktivasi, loss, konsep backprop, SMOTE, XAI)
- [x] 5. Rancangan eksperimen (baseline DT tertala, E1–E3, A1, CV-grid, 5 seed, uji McNemar & bootstrap CI)
- [x] 6. Hasil eksperimen (tabel validasi 5 seed, hasil final test set `0,9252` / `0,9388`, grafik loss & learning curve)
- [x] 7. Analisis kesalahan dan keterbatasan (confusion matrix, `DERMASON ↔ SIRA` 52,6%, `Permutation Importance` vs SHAP vs DT, ablasi fitur)
- [x] 8. Etika (penggunaan akademik, lisensi CC BY 4.0, sitasi CSE ed. 9, transparansi AI generatif)
- [x] 9. Kesimpulan
- [x] 10. Referensi

---

## 7. Timeline Eksekusi (Batas Akhir 12 Desember 2026, 23.59 WIB)

| Tanggal | Milestone | PJ | Status |
| :--- | :--- | :--- | :--- |
| **2 Des** | Download dataset, audit awal, finalisasi `Project.md` & `progrep.md` | Semua | Selesai |
| **3 Des** | **Progress Report** + finalisasi section EDA & preprocessing pipeline | Semua -> **B** | Selesai |
| **4–6 Des** | Implementasi awal `notebook.ipynb`, eksperimen DT & MLP, analisis awal | **C, D, A** | Selesai |
| **7–10 Des** | Penyusunan laporan & slide presentasi awal | **A, B, C, D** | Selesai |
| **11 Des** | Peningkatan `notebook.ipynb` (5 seed, CV-grid, `tanh`, ensemble, McNemar, demo manual), `log_kontribusi.md`, `requirements.txt`, & `laporan.docx`/`laporan.pdf` (PPTA IPB 2026) | **Semua** | Selesai |
| **11–12 Des** | Sinkronisasi akhir slide presentasi & `git push` ke GitHub sebelum 23.59 WIB | **Semua** | Dalam proses |

---

## 8. Bekal Q&A Individu (Wajib Dipahami Keempat Anggota)

1. **Aliran MLP & Verifikasi Manual:** Input `16` fitur terstandarisasi -> `z = W*x + b` -> aktivasi `tanh` (model final `(32,)`, 775 parameter) -> output `7` neuron dengan `Softmax` -> probabilitas kelas (total = `1`). Terverifikasi dengan hitungan NumPy manual pada sampel uji #5 (`selisih = 0,0` terhadap `predict_proba`).
2. **Loss & Backpropagation:** *Categorical Cross-Entropy* + penalti L2 (`alpha=0,001`) mengukur selisih prediksi vs label asli -> *backpropagation* menghitung gradien loss terhadap tiap bobot dari output mundur ke input memakai aturan rantai (*chain rule*) -> optimizer Adam memperbarui bobot memakai momen pertama dan kedua gradien (`lr=0,001`).
3. **Kenapa `StandardScaler` hanya `fit` di Train?** Jika `fit` memakai data val/test, rata-rata dan standar deviasi data uji bocor ke pelatihan (*data leakage*). Tanpa scaling (`A1`), `Val Macro-F1` runtuh ke `0,3318 ± 0,0711`.
4. **Kenapa pakai `Macro-F1` selain `Accuracy` & bagaimana hasil SMOTE?** Kelas `BOMBAY` hanya 3,84% vs `DERMASON` 26,05%. Setelah pembersihan dan scaling, `SMOTE` justru tidak meningkatkan skor 5-fold CV maupun *ensemble* (titik sintetis memperbanyak tumpang tindih batas `DERMASON`–`SIRA`), sehingga model final dipilih **tanpa SMOTE** secara objektif.
5. **Kenapa membandingkan dengan Decision Tree tertala & mengapa peringkat fiturnya beda?** `DT` di-tuning adil lewat 5-fold CV (`depth=14, leaf=20`), tetap kalah signifikan dari `Ensemble 5×MLP` (`Test Macro-F1` `0,9388` vs `0,9116`, `+2,72 pp`, McNemar `p = 3,14 × 10⁻⁶`). Peringkat fitur berbeda (`Permutation Importance` Spearman `ρ = -0,187`) karena 15 pasangan fitur multikolinear (`|r| >= 0,95`): DT memilih satu wakil split terkuat, sedangkan MLP menyebar bobot.

---

## 9. Referensi Utama

- Chawla NV, Bowyer KW, Hall LO, Kegelmeyer WP. 2002. SMOTE: Synthetic minority over-sampling technique. *J Artif Intell Res*. 16:321–357. doi:10.1613/jair.953.
- IPB. 2026. *Panduan Proyek Akhir Mata Kuliah Kecerdasan Buatan (KOM1327) Tahun Akademik 2026/2027*. Bogor: Program Studi Ilmu Komputer IPB University.
- Kingma DP, Ba J. 2015. Adam: A method for stochastic optimization. ICLR 2015.
- Koklu M, Ozkan IA. 2020. Multiclass classification of dry beans using computer vision and machine learning techniques. *Comput Electron Agric*. 174:105507. doi:10.1016/j.compag.2020.105507.
- Lemaître G, Nogueira F, Aridas CK. 2017. Imbalanced-learn: A Python toolbox to tackle the curse of imbalanced datasets in machine learning. *J Mach Learn Res*. 18(17):1–5.
- Lundberg SM, Lee SI. 2017. A unified approach to interpreting model predictions. NeurIPS 2017. hlm 4765–4774.
- Ribeiro MT, Singh S, Guestrin C. 2016. "Why should I trust you?": Explaining the predictions of any classifier. ACM SIGKDD 2016. hlm 1135–1144. doi:10.1145/2939672.2939778.
- UCI. 2020. Dry Bean Dataset (ID 602). https://archive.ics.uci.edu/dataset/602/dry+bean+dataset.
