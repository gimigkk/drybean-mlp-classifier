# Klasifikasi Jenis Kacang Kering Menggunakan Artificial Neural Network (MLP)

Proyek Akhir **KOM1327 Kecerdasan Buatan** — Topik 7 (Program Studi Ilmu Komputer, Sekolah Sains Data, Matematika, dan Informatika, IPB University, 2026/2027).

Klasifikasi 7 varietas kacang kering (`DERMASON`, `SIRA`, `SEKER`, `HOROZ`, `CALI`, `BARBUNYA`, `BOMBAY`) berbasis 16 fitur morfologi tabular pada **UCI Dry Bean Dataset (ID 602)** menggunakan **Multilayer Perceptron (`MLPClassifier`)** dengan baseline **`DecisionTreeClassifier`**, penanganan *imbalance* via **SMOTE**, dan interpretabilitas **SHAP + LIME**.

## Anggota Kelompok (Kelompok 35)

| Peran | Nama | NIM | Fokus Utama |
|---|---|---|---|
| Anggota A | Naufal Indra Rizky | `M0403241171` | Formulasi masalah, tinjauan metode, perancangan eksperimen |
| Anggota B | Zidny Ilman Nafi | `M0403241068` | Pengumpulan/audit data, preprocessing anti-leakage |
| Anggota C | Gilang Muhamad Widiagung | `M0403241117` | Implementasi MLP, pengujian, reproduksibilitas (`seed=42`) |
| Anggota D | Daffa Nasywan Islamy | `M0403241037` | Evaluasi, visualisasi, analisis kesalahan, integrasi dokumen |

## Ringkasan Hasil Utama

- **Dataset**: 13.611 baris, 16 fitur numerik, 7 kelas, 0 *missing values*, 68 duplikat persis dihapus sebelum *split* (tersisa 13.543 sampel unik -> Train 9.480 / Validation 2.031 / Test 2.032).
- **Model Terpilih (`MLP (32,) + ReLU + Adam + L2 alpha=0,01 + SMOTE Train-only`)**:
  - **Test Accuracy**: **0,9237** (vs Baseline Decision Tree `max_depth=10`: `0,8976`, selisih `+2,61%`)
  - **Test Macro-F1**: **0,9368** (vs Baseline Decision Tree `max_depth=10`: `0,9119`, selisih `+2,49%`)
- **Temuan Kunci**:
  - Menghapus `StandardScaler` menjatuhkan Val Macro-F1 dari `0,9390` menjadi `0,3327`.
  - 51,0% misklasifikasi Test Set (79 dari 155 error) terjadi dua arah antara `DERMASON` dan `SIRA` tepat pada zona tumpang tindih morfologinya; `BOMBAY` mencapai `F1 = 1,0000`.
  - Peringkat fitur global SHAP (MLP) vs Gini (DT) berkorelasi sangat rendah (`Spearman rho = 0,057`, `p = 0,8328`) akibat 15 pasangan fitur kolinear (`|r| >= 0,95`). Memangkas 4 fitur redundan (`|r| > 0,98`) menjaga Val Macro-F1 di `0,9370`.

## Reproduksi Eksperimen

Notebook `notebook.ipynb` dapat dijalankan ulang secara deterministik dari awal hingga akhir (`RANDOM_SEED = 42`):

```bash
pip install numpy pandas scikit-learn imbalanced-learn shap lime matplotlib seaborn scipy jupyter
jupyter nbconvert --to notebook --execute --inplace notebook.ipynb
```

## Struktur Repositori

```text
.
├── data/
│   └── DryBeanDataset/          # Dataset asli UCI Dry Bean (.arff, .xlsx, .txt)
├── docs/
│   ├── Panduan_Proyek_Akhir_KOM1327.pdf
│   ├── Project.md               # Master plan, audit data, & rancangan eksperimen
│   └── log_kontribusi.md        # Log tugas, bukti kerja, & pengungkapan AI generatif
├── figures/                     # 8 grafik hasil eksperimen & XAI (300 DPI)
├── slides/
│   ├── progrep.pdf              # Slide progress report (9 halaman, 16:9)
│   ├── progrep.html             # Sumber HTML progress report
│   ├── progrep.md               # Naskah konten progress report
│   ├── presentasi.pdf           # Slide presentasi final (12 halaman, 16:9)
│   ├── presentasi.pptx          # Slide presentasi final dengan animasi training GIF (16:9)
│   └── scripts/                 # Skrip pembangun slide HTML/PDF & GIF training PPTX
├── scripts/
│   └── build_laporan.py         # Skrip HTML/CSS -> WeasyPrint untuk membangun & mengedit laporan.pdf
├── laporan.pdf                  # Laporan akhir proyek (format PPKI IPB)
├── notebook.ipynb               # Notebook eksperimen end-to-end (runnable top-to-bottom)
└── README.md
```

## Referensi Sumber Data

- Koklu M, Ozkan IA. 2020. *Multiclass classification of dry beans using computer vision and machine learning techniques*. Computers and Electronics in Agriculture. 174:105507. doi:10.1016/j.compag.2020.105507.
- UCI Machine Learning Repository: Dry Bean Dataset (ID 602) — https://archive.ics.uci.edu/dataset/602/dry+bean+dataset.
