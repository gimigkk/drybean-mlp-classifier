# Log Kontribusi Anggota & Pengungkapan Penggunaan AI Generatif

**Mata Kuliah:** KOM1327 Kecerdasan Buatan (2026/2027) — Program Studi Ilmu Komputer, IPB University  
**Topik:** Topik 7 — Klasifikasi Jenis Kacang Kering Menggunakan Artificial Neural Network (MLP)  
**Kelompok:** Kelompok 35  
**Repositori:** https://github.com/gimigkk/drybean-mlp-classifier

---

## 1. Pembagian Peran & Bukti Kontribusi Anggota

Keempat anggota berkontribusi pada desain, peninjauan kode, analisis hasil, dan penyusunan dokumen agar seluruh anggota memahami solusi secara menyeluruh.

| Peran | Nama | NIM | Tugas Utama | Bukti Pekerjaan / Artefak |
|---|---|---|---|---|
| **Anggota A** | Naufal Indra Rizky | `M0403241171` | Formulasi masalah, tinjauan metode MLP & *backpropagation*, perancangan skenario eksperimen (B1, E1, E2, E3, tuning CV) | `docs/Project.md`, `notebook.ipynb` (§0, §5, §19), Bab Pendahuluan & Metode pada `scripts/build_laporan.py` / `laporan.pdf` |
| **Anggota B** | Zidny Ilman Nafi | `M0403241068` | Pengumpulan & audit dataset UCI Dry Bean (lisensi CC BY 4.0), deteksi multikolinearitas, kontrak *preprocessing* anti-*data leakage* (`Pipeline` Scaler + SMOTE) | `data/DryBeanDataset/`, `notebook.ipynb` (§2–§4, §10), `figures/01_eda_distribusi.png`, `figures/02_korelasi_fitur.png` |
| **Anggota C** | Gilang Muhamad Widiagung | `M0403241117` | Implementasi `MLPClassifier`, baseline `DecisionTreeClassifier`, tuning gabungan CV, multi-seed, ensemble, demo *forward pass* manual, reproduksibilitas & manajemen repositori | Riwayat *commit* Git (`gimigkk`), `notebook.ipynb` (§1, §6–§9, §11–§13, §16), `requirements.txt`, `scripts/build_laporan.py` |
| **Anggota D** | Daffa Nasywan Islamy | `M0403241037` | Evaluasi Test Set, uji signifikansi (McNemar & *bootstrap CI*), analisis kesalahan morfologi `DERMASON` vs `SIRA`, interpretabilitas (Permutation Importance, SHAP, LIME), visualisasi, serta integrasi laporan & slide | `notebook.ipynb` (§14–§15, §17–§18, §20–§21), `figures/03`–`14`, `slides/presentasi.pdf`, `slides/presentasi.pptx`, `README.md`, `docs/log_kontribusi.md` |

> **Catatan peninjauan bersama:** Seluruh anggota meninjau ulang hasil eksperimen, *confusion matrix*, *demo forward pass* (§16), serta isi `laporan.pdf` dan `slides/presentasi.pdf` sebelum pengumpulan akhir.

---

## 2. Pengungkapan Penggunaan AI Generatif

Sesuai Ketentuan Umum #5 dan Rubrik Penilaian *Kolaborasi dan Etika (15%)* pada Panduan Proyek Akhir KOM1327, kelompok menyatakan secara transparan bahwa perangkat AI generatif digunakan sebagai **asisten pengembangan dan penyuntingan**, bukan pengganti pemahaman mahasiswa:

- **Perangkat yang digunakan:** Asisten coding berbasis LLM (Antigravity / Gemini & Claude).
- **Cakupan bantuan:**
  1. Membantu menstrukturkan kode *pipeline* eksperimen Python (`scikit-learn`, `imbalanced-learn`, `shap`, `lime`, uji statistik McNemar & *bootstrap CI*) serta *refactoring* skrip pembangun laporan/slide (`scripts/build_laporan.py`, `slides/scripts/build_presentasi.py`).
  2. Membantu mengaudit kesesuaian notebook terhadap Panduan Proyek Akhir KOM1327 (deteksi *data leakage*, kesetaraan metrik interpretabilitas, dan konsistensi istilah).
  3. Membantu penyuntingan tata bahasa dan tata letak dokumen/slide agar sesuai format PPKI IPB.
- **Verifikasi & tanggung jawab akademik:**
  1. Seluruh eksperimen dijalankan secara nyata pada dataset resmi UCI Dry Bean ID 602 (`Dry_Bean_Dataset.arff`); tidak ada angka hasil yang dikarang atau diklaim tanpa eksekusi.
  2. Seluruh angka pada laporan dan slide disinkronkan dari keluaran aktual `notebook.ipynb` (`results/results_summary.json`).
  3. Setiap anggota memahami alur komputasi MLP (termasuk verifikasi *forward pass* manual pada §16), metode evaluasi, dan interpretasi keterbatasan model, serta siap mempertanggungjawabkannya pada sesi demonstrasi/tanya jawab.

---

## 3. Atribusi & Ketentuan Pemanfaatan Data

- **Dataset:** Dry Bean Dataset (ID 602), UCI Machine Learning Repository — https://archive.ics.uci.edu/dataset/602/dry+bean+dataset
- **Sitasi:** Koklu M, Ozkan IA. 2020. *Multiclass classification of dry beans using computer vision and machine learning techniques*. Computers and Electronics in Agriculture. 174:105507. https://doi.org/10.1016/j.compag.2020.105507
- **Lisensi:** Creative Commons Attribution 4.0 International (**CC BY 4.0**).
- **Batasan pemanfaatan:** Data digunakan semata-mata untuk tujuan pembelajaran dan evaluasi akademik mata kuliah KOM1327; model tidak dimaksudkan untuk keputusan sortasi komersial tanpa validasi lapangan.
