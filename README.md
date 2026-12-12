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
- **Model Terpilih (`Ensemble 5×MLP (32,) + tanh + Adam + lr=0,001 + L2 alpha=0,001`, tanpa SMOTE setelah seleksi 5-Fold CV & Validation)**:
  - **Test Accuracy**: **0,9252** `[95% CI 0,9139–0,9370]` (vs Baseline Decision Tree tertala `max_depth=14, min_samples_leaf=20`: `0,9006`, selisih **`+2,46 pp`**)
  - **Test Macro-F1**: **0,9388** `[95% CI 0,9287–0,9484]` (vs Baseline Decision Tree tertala: `0,9116`, selisih **`+2,72 pp`**, 95% CI `+1,73 s.d. +3,74 pp`; uji **McNemar exact `p = 3,14 × 10^-6`**)
- **Temuan Kunci**:
  - Menghapus `StandardScaler` (5 seed) menjatuhkan Val Macro-F1 ke `0,3318 ± 0,0711`.
  - 52,6% misklasifikasi Test Set (80 dari 152 error; total error 7,48%) terjadi dua arah antara `DERMASON` (41 -> `SIRA`) dan `SIRA` (39 -> `DERMASON`) tepat pada zona tumpang tindih morfologinya; `BOMBAY` mencapai `F1 = 1,0000` (78/78 benar).
  - Pada metrik setara **Permutation Importance (Val Macro-F1)**, peringkat fitur MLP vs DT berkorelasi sangat rendah (`Spearman rho = -0,187`, `p = 0,4888`) akibat 15 pasangan fitur kolinear (`|r| >= 0,95`), sementara **SHAP vs Permutation Importance** pada MLP sangat konsisten (`rho = 0,947`). Memangkas 4 fitur sangat redundan (`|r| > 0,98`) menjadi 12 fitur menjaga 5-fold CV Macro-F1 di `0,9451 ± 0,0017` (vs 16 fitur `0,9447 ± 0,0026`).

## Reproduksi Eksperimen

Notebook `notebook.ipynb` dapat dijalankan ulang secara deterministik dari awal hingga akhir (`RANDOM_SEED = 42`, evaluasi 5 seed):

- **Google Colab:** unggah `notebook.ipynb`, lalu klik **Runtime -> Run all**. Dataset diunduh otomatis dan seluruh grafik/tabel dikemas ke `hasil_colab.zip` (terunduh otomatis).
- **Lokal:**

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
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
├── figures/                     # 14 grafik hasil eksperimen & XAI (300 DPI)
├── results/                     # 22 tabel CSV hasil & results_summary.json
├── slides/
│   ├── progrep.pdf              # Slide progress report (9 halaman, 16:9)
│   ├── progrep.html             # Sumber HTML progress report
│   ├── progrep.md               # Naskah konten progress report
│   ├── presentasi.pdf           # Slide presentasi final (12 halaman, 16:9)
│   ├── presentasi.pptx          # Slide presentasi final dengan animasi training GIF (16:9)
│   └── scripts/                 # Skrip pembangun slide HTML/PDF & GIF training PPTX
├── laporan.docx                 # Laporan akhir proyek (format PPTA IPB 2026)
├── notebook.ipynb               # Notebook eksperimen end-to-end (45 sel, 5 seed)
├── Slide Presentasi_Proyek AI.pdf # Slide PPT Presentasi
├── requirements.txt             # Daftar dependensi Python untuk reproduksi
└── README.md
```

## Referensi & Ketentuan Pemanfaatan Data

- Koklu M, Ozkan IA. 2020. *Multiclass classification of dry beans using computer vision and machine learning techniques*. Computers and Electronics in Agriculture. 174:105507. doi:10.1016/j.compag.2020.105507.
- UCI Machine Learning Repository: Dry Bean Dataset (ID 602) — https://archive.ics.uci.edu/dataset/602/dry+bean+dataset.
- **Lisensi data:** Creative Commons Attribution 4.0 International (**CC BY 4.0**). Dataset digunakan semata-mata untuk tujuan pembelajaran dan evaluasi akademik mata kuliah KOM1327.
