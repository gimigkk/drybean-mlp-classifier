# Bahan Progress Report — KOM1327 Topik 7
**Klasifikasi Jenis Kacang Menggunakan Artificial Neural Network (MLP)**

> Disinkronkan penuh dengan `Project.md` dan rubrik **Formulasi Masalah (20%)** + **Pemilihan Metode (25%)** pada `Panduan_Proyek_Akhir_KOM1327.pdf`.

---

## Slide 1 — Judul & Pembagian Peran Tim

- **Judul**: Klasifikasi Jenis Kacang Kering Menggunakan Artificial Neural Network (Multilayer Perceptron)
- **Mata Kuliah**: KOM1327 — Kecerdasan Buatan | Ilmu Komputer IPB University (2026/2027)
- **Topik**: Topik 7 (CLO5, CLO6)

| Peran | Nama | NIM | Tanggung Jawab Utama |
| :--- | :--- | :--- | :--- |
| **Anggota A** | Naufal Indra Rizky | M0403241171 | Formulasi masalah, tinjauan metode, perancangan eksperimen |
| **Anggota B** | Zidny Ilman Nafi | M0403241068 | Pengumpulan/persiapan data & representasi input |
| **Anggota C** | Gilang Muhamad Widiagung | M0403241117 | Implementasi algoritme utama, pengujian, reproduksibilitas |
| **Anggota D** | Daffa Nasywan Islamy | M0403241037 | Evaluasi, visualisasi, analisis hasil, integrasi dokumentasi |

---

## Slide 2 — Latar Belakang & Rumusan Masalah

### Latar Belakang
- Pemilahan varietas kacang kering secara manual lambat, subjektif, dan rawan kesalahan karena kemiripan bentuk antarvarietas.
- Fitur numerik morfologi hasil pengukuran biji memungkinkan klasifikasi otomatis multi-kelas menggunakan pembelajaran mesin.

### Rumusan Masalah
1. Bagaimana memodelkan klasifikasi **7 varietas kacang kering** dari 16 fitur morfologi menggunakan **Multilayer Perceptron (MLP)**?
2. Bagaimana pengaruh variasi konfigurasi *hidden layer* dan regularisasi (`alpha`) terhadap performa serta gejala *underfitting*/*overfitting* dibandingkan *baseline* Decision Tree?

### Tujuan Proyek (Panduan Hal. 7)
- Membangun model MLP untuk data tabular, menjelaskan aliran komputasinya secara konseptual, serta mengkaji dampak konfigurasi model dan *overfitting*.

---

## Slide 3 — Ruang Lingkup, Batasan, & Representasi Input–Output

### Representasi Input–Output
- **Input (`X`)**: Vektor 16 fitur numerik morfologi (12 dimensi + 4 *shape factor*).
- **Output (`y`)**: Prediksi 1 dari 7 kelas varietas kacang (`DERMASON`, `SIRA`, `SEKER`, `HOROZ`, `CALI`, `BARBUNYA`, `BOMBAY`).

### Batasan Proyek (Panduan Hal. 7)
- **Hanya data tabular**: Tidak memproses citra mentah dan tidak melatih CNN.
- **Implementasi**: Memakai `MLPClassifier` (`scikit-learn`); *backpropagation* tidak ditulis dari nol, namun dijelaskan secara konseptual.
- **Etika & Reproduksibilitas**: Khusus tujuan akademik, mengunci `random_state=42`, dan mendokumentasikan sumber data serta penggunaan AI generatif.

---

## Slide 4 — Profil Dataset & Hasil Audit Awal

- **Sumber**: UCI Machine Learning Repository — *Dry Bean Dataset* (ID 602)
- **Tautan**: `https://archive.ics.uci.edu/dataset/602/dry+bean+dataset`
- **Ukuran**: **13.611** sampel | **16** fitur numerik + **1** label `Class`

### Distribusi Kelas (Imbalance ≈ `6,8 : 1`)

| Kelas | Jumlah | Proporsi |
| :--- | ---: | ---: |
| `DERMASON` | 3.546 | 26,05% |
| `SIRA` | 2.636 | 19,37% |
| `SEKER` | 2.027 | 14,89% |
| `HOROZ` | 1.928 | 14,17% |
| `CALI` | 1.630 | 11,98% |
| `BARBUNYA` | 1.322 | 9,71% |
| `BOMBAY` | 522 | 3,84% |

### Temuan Audit Kualitas Data (Aktual)
- **Missing values**: **0** (data lengkap).
- **Duplikat persis**: Ditemukan **68 baris duplikat** -> akan dihapus sebelum split agar bebas *data leakage*.
- **Ketimpangan skala fitur**: `Area` (`20.420`–`254.616`) vs `ShapeFactor4` (`0,9477`–`0,9997`) -> selisih > 5 orde magnitudo, sehingga standardisasi wajib bagi MLP.

---

## Slide 5 — Alur Preprocessing & Pencegahan Data Leakage

### Pipeline Terurut
1. **Deduplikasi**: Hapus 68 baris duplikat persis (tersisa **13.543** sampel unik).
2. **Label Encoding**: Ubah 7 label kelas menjadi indeks `0..6`.
3. **Stratified Split (`70% / 15% / 15%`, `random_state=42`)**:
   - **Train (70%)**: Mempelajari bobot dan bias model.
   - **Validation (15%)**: Memilih konfigurasi *hidden layer* & `alpha`, serta memantau *overfitting*.
   - **Test (15%)**: Evaluasi akhir netral (tidak disentuh selama tuning).
4. **Standardisasi (`StandardScaler`)**: `z = (x - mean_train) / std_train`.

### Jaminan Anti-Data Leakage (Panduan Hal. 7)
- `StandardScaler` **hanya di-`fit()` pada `X_train`**, lalu di-`transform()` ke `X_train`, `X_val`, dan `X_test`.
- Distribusi data validasi dan uji tidak pernah bocor ke proses pelatihan.

---

## Slide 6 — Justifikasi Pemilihan Metode

### Mengapa Multilayer Perceptron (MLP)?
- Ke-16 fitur morfologi bersifat numerik kontinu dengan batas pemisah **non-linear** antar varietas yang bentuknya mirip (mis. `DERMASON` vs `SIRA`).
- MLP mempelajari kombinasi fitur non-linear berlapis secara otomatis sehingga efektif pada klasifikasi multi-kelas tabular berukuran menengah.

### Mengapa Decision Tree sebagai Baseline?
- Memenuhi syarat panduan (Hal. 7) untuk menyediakan *baseline* Decision Tree sederhana.
- Memberi pembanding lintas paradigma: **pohon keputusan** (partisi *axis-aligned*, interpretabel, tidak sensitif skala) vs **MLP** (batas keputusan halus, butuh standardisasi, sensitif hiperparameter).

---

## Slide 7 — Arsitektur & Mekanisme MLP

### Aliran Komputasi Jaringan
```text
Input (16 fitur) -> Hidden Layer(s) + ReLU -> Output (7 kelas) + Softmax -> Cross-Entropy Loss
        ^                                                                           |
        +------------------- Backpropagation + Adam Weight Update ------------------+
```

### Komponen Inti (Panduan Hal. 7)
- **Input Layer**: 16 neuron (16 fitur morfologi terstandardisasi).
- **Hidden Layer & Aktivasi**: Lapisan *dense* + fungsi aktivasi **ReLU** (`max(0, z)`) untuk menangkap pola non-linear.
- **Output Layer**: 7 neuron + **Softmax** untuk menghasilkan probabilitas ke-7 kelas (total = `1`).
- **Loss & Backpropagation (Konseptual)**:
  1. *Forward pass* menghitung prediksi probabilitas `y_hat`.
  2. *Categorical Cross-Entropy* mengukur error terhadap label asli `y`.
  3. *Backpropagation* merambatkan gradien error mundur memakai *chain rule* untuk memperbarui bobot melalui optimizer **Adam**.

---

## Slide 8 — Rancangan Eksperimen & Rencana Evaluasi

### Skenario Eksperimen Terkunci (`random_state=42`)
1. **Baseline**: `DecisionTreeClassifier` (default & versi terbatasi `max_depth=10`).
2. **Variasi Hidden Layer MLP (3+1 konfigurasi)** (`ReLU`, `Adam`, `max_iter=300`):
   - `MLP-Small`: `(32,)`
   - `MLP-Wide`: `(128,)`
   - `MLP-Deep`: `(64, 32)`
   - `MLP-Overcap` *(opsional)*: `(256, 128, 64)`
3. **Variasi 1 Parameter Pembelajaran** (pada arsitektur terbaik):
   - Regularisasi L2 **`alpha`**: `0.0001`, `0.01`, `0.1`, `1.0` untuk menguji kontrol *underfitting*/*overfitting*.
4. **Ablasi Scaling**: 1 MLP tanpa `StandardScaler` untuk membuktikan dampak standardisasi secara empiris.

### Metrik & Visualisasi Evaluasi
- **Metrik**: `Accuracy`, **`Macro-F1`** (wajib karena imbalance 6,8:1), `Confusion Matrix`, dan `Training Time (s)`.
- **Grafik**: **Train vs Validation Loss Curve** (via `partial_fit`) dan **Learning Curve** untuk analisis *underfitting*/*overfitting*.

---

## Slide 9 — Timeline Pengerjaan & Referensi

### Rencana Kerja (Target Selesai 10 Desember — Buffer Ujian)

| Tanggal | Tahap & Target | PJ |
| :--- | :--- | :--- |
| **3 Des** | Progress report + finalisasi EDA & pipeline preprocessing | Semua -> B |
| **4–5 Des** | Implementasi penuh `notebook.ipynb` (DT, MLP, variasi `alpha`, curves) | C |
| **6 Des** | Analisis error & confusion matrix + **Code Freeze** | D + A |
| **7–8 Des** | Penulisan paralel laporan (6–10 halaman) | A, B, C, D |
| **9 Des** | Finalisasi laporan, slide final (8–12 hal), `log_kontribusi.md` | D + A |
| **10 Des** | QA (`Restart & Run All`), briefing Q&A anggota, **submit selesai** | Semua |

> *Batas akhir resmi: Sabtu, 12 Desember 2026, pukul 23.59 WIB.*

### Referensi & Pengungkapan
- Koklu, M., & Ozkan, I. A. (2020). *Multiclass Classification of Dry Beans Using Computer Vision and Machine Learning Techniques*. Computers and Electronics in Agriculture, 174, 105507. DOI: `10.1016/j.compag.2020.105507`.
- UCI Dry Bean Dataset: `https://archive.ics.uci.edu/dataset/602/dry+bean+dataset`.
- **Pengungkapan AI Generatif**: Digunakan sebagai alat bantu penyusunan struktur dokumentasi dan verifikasi kode; seluruh eksperimen, analisis, dan validasi dilakukan secara mandiri oleh tim.
