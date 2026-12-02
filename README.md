# Klasifikasi Jenis Kacang Menggunakan Artificial Neural Network (MLP)

Proyek Akhir **KOM1327 Kecerdasan Buatan** — Topik 7 (Program Studi Ilmu Komputer, IPB University, 2026/2027).

Klasifikasi 7 varietas kacang kering (`DERMASON`, `SIRA`, `SEKER`, `HOROZ`, `CALI`, `BARBUNYA`, `BOMBAY`) berbasis 16 fitur morfologi tabular menggunakan **Multilayer Perceptron (`MLPClassifier`)** dengan baseline **`DecisionTreeClassifier`**.

## Anggota Kelompok

| Peran | Nama | NIM | Fokus Utama |
|---|---|---|---|
| Anggota A | Naufal Indra Rizky | `M0403241171` | Formulasi masalah, tinjauan metode, perancangan eksperimen |
| Anggota B | Zidny Ilman Nafi | `M0403241068` | Pengumpulan/audit data, preprocessing anti-leakage |
| Anggota C | Gilang Muhamad Widiagung | `M0403241117` | Implementasi MLP, pengujian, reproduksibilitas (`seed=42`) |
| Anggota D | Daffa Nasywan Islamy | `M0403241037` | Evaluasi, visualisasi, analisis kesalahan, integrasi dokumen |

## Sumber Dataset

- **UCI Dry Bean Dataset (ID 602):** https://archive.ics.uci.edu/dataset/602/dry+bean+dataset
- **Profil aktual:** 13.611 baris, 16 fitur numerik, 7 kelas, 0 *missing value*, 68 duplikat persis (dihapus sebelum split -> 13.543 sampel unik).

## Struktur Repositori

```text
.
├── data/
│   └── DryBeanDataset/          # Dataset asli UCI Dry Bean (.arff, .xlsx, .txt)
├── docs/
│   ├── Panduan_Proyek_Akhir_KOM1327.pdf
│   └── Project.md               # Master plan, audit data, & rancangan eksperimen
├── slides/
│   ├── progrep.pdf              # Slide progress report (9 halaman, 16:9)
│   ├── progrep.html             # Sumber slide standalone HTML
│   └── progrep.md               # Naskah konten progress report
├── .gitignore
└── README.md
```

*Deliverables tahap akhir (`notebook.ipynb`, `figures/`, `laporan.pdf`, `slides/presentasi.pdf`, `docs/log_kontribusi.md`) akan ditambahkan pada Pekan 2–3 (target 10 Desember 2026).*
