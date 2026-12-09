"""Build laporan.pdf (PPKI IPB Edisi 4) from clean editable HTML/CSS via WeasyPrint.

Usage (from repo root):
    python3 scripts/build_laporan.py
"""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "laporan.pdf"

CSS = """
@page {
  size: A4 portrait;
  margin: 3cm 3cm 3cm 4cm;
  @top-right {
    content: counter(page);
    font-family: 'Times New Roman', 'Liberation Serif', serif;
    font-size: 11pt;
    color: #111111;
  }
}

@page cover {
  margin: 3cm 3cm 3cm 4cm;
  @top-right { content: none; }
}

* { box-sizing: border-box; }

body {
  font-family: 'Times New Roman', 'Liberation Serif', serif;
  font-size: 12pt;
  line-height: 1.15;
  color: #111111;
  margin: 0;
  padding: 0;
}

sup, sub {
  line-height: 0;
  font-size: 0.74em;
}

/* Cover Page (PPKI IPB Ed. 4) */
.cover {
  page: cover;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  align-items: center;
  text-align: center;
  min-height: 23.5cm;
  page-break-after: always;
}

.cover-top h1 {
  font-size: 14pt;
  font-weight: 700;
  line-height: 1.35;
  margin: 0 0 10pt 0;
  text-transform: uppercase;
}

.cover-sub {
  font-size: 12pt;
  font-style: italic;
  text-align: center;
  margin: 0;
}

.cover-logo {
  width: 3.8cm;
  height: auto;
  margin: 18pt 0;
}

.cover-group {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.cover-group-title {
  font-weight: 700;
  margin: 0 0 10pt 0;
}

.cover-members {
  border-collapse: collapse;
  margin: 0 auto;
  font-size: 11.5pt;
}

.cover-members td {
  padding: 3pt 12pt;
  text-align: left;
  border: none;
}

.cover-members td:first-child { font-weight: 700; }

.cover-footer {
  font-size: 12pt;
  font-weight: 700;
  line-height: 1.4;
  text-transform: uppercase;
}

/* Main Body */
.main-body {
  counter-reset: page 1;
}

h2 {
  font-size: 12pt;
  font-weight: 700;
  margin: 14pt 0 6pt 0;
  text-align: left;
  page-break-after: avoid;
}

h3 {
  font-size: 12pt;
  font-weight: 700;
  margin: 10pt 0 4pt 0;
  text-align: left;
  page-break-after: avoid;
}

p {
  margin: 0 0 7pt 0;
  text-align: justify;
}

ul, ol {
  margin: 0 0 8pt 0;
  padding-left: 1.8em;
}

li {
  margin-bottom: 4pt;
  text-align: justify;
}

.eq-table {
  width: 100%;
  border-collapse: collapse;
  margin: 2pt 0 8pt 0;
  font-size: 11.2pt;
  line-height: 1.25;
}

.eq-table td {
  padding: 2.5pt 4pt 2.5pt 0;
  vertical-align: top;
  text-align: left;
  border: none;
}

.eq-table td.eq-no { width: 1.6em; padding-left: 0.6em; }
.eq-table td.eq-lbl { width: 9.4em; font-weight: 700; white-space: nowrap; }

/* Tables */
.table-wrap {
  margin: 10pt 0 12pt 0;
  page-break-inside: avoid;
}

.table-cap {
  font-size: 10.5pt;
  text-align: left;
  margin: 0 0 4pt 0;
  page-break-after: avoid;
}

table.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 9.8pt;
  line-height: 1.15;
}

table.data-table.compact {
  font-size: 9pt;
}

table.data-table thead th {
  border-top: 1.4pt solid #111111;
  border-bottom: 0.9pt solid #111111;
  background: #F4F6FA;
  padding: 5pt 5pt;
  text-align: left;
  font-weight: 700;
}

table.data-table tbody td {
  padding: 4pt 5pt;
  text-align: left;
  vertical-align: top;
}

table.data-table tbody tr:last-child td {
  border-bottom: 1.4pt solid #111111;
}

table.data-table th.num, table.data-table td.num {
  text-align: right;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}

table.data-table tr.hi td {
  background: #EEF2FF;
  font-weight: 700;
}

/* Figures */
figure {
  margin: 10pt 0 12pt 0;
  text-align: center;
  page-break-inside: avoid;
}

figure img {
  max-width: 100%;
  max-height: 11.2cm;
  width: auto;
  height: auto;
  display: block;
  margin: 0 auto;
}

figcaption {
  font-size: 10.5pt;
  line-height: 1.25;
  margin-top: 5pt;
  text-align: center;
}

/* Daftar Pustaka (PPKI Ed. 4 hanging indent) */
.refs p {
  padding-left: 1cm;
  text-indent: -1cm;
  margin-bottom: 6pt;
  font-size: 11.5pt;
}
"""

HTML = f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <title>Laporan Proyek Akhir KOM1327 - Kelompok 35</title>
  <style>{CSS}</style>
</head>
<body>

<section class="cover">
  <div class="cover-top">
    <h1>Klasifikasi Jenis Kacang Kering Menggunakan<br/>Artificial Neural Network Berbasis MLP<br/>pada UCI Dry Bean Dataset</h1>
    <p class="cover-sub">Laporan Proyek Akhir KOM1327 Kecerdasan Buatan</p>
  </div>

  <img src="assets/logo_ipb.png" alt="Logo IPB University" class="cover-logo" />

  <div class="cover-group">
    <p class="cover-group-title">Kelompok 35</p>
    <table class="cover-members">
      <tr><td>Anggota A</td><td>Naufal Indra Rizky</td><td>M0403241171</td></tr>
      <tr><td>Anggota B</td><td>Zidny Ilman Nafi</td><td>M0403241068</td></tr>
      <tr><td>Anggota C</td><td>Gilang Muhamad Widiagung</td><td>M0403241117</td></tr>
      <tr><td>Anggota D</td><td>Daffa Nasywan Islamy</td><td>M0403241037</td></tr>
    </table>
  </div>

  <div class="cover-footer">
    Program Studi Ilmu Komputer<br/>
    Sekolah Sains Data, Matematika, dan Informatika<br/>
    IPB University<br/>
    Bogor<br/>
    2026
  </div>
</section>

<main class="main-body">

<h2>1. Latar Belakang dan Tujuan</h2>
<p>Kacang kering (<i>Phaseolus vulgaris</i> L.) memiliki beragam varietas komersial dengan nilai jual, ukuran, dan karakteristik pasar yang berbeda. Pada rantai pasok pertanian, pemilahan varietas secara manual bergantung pada inspeksi visual tenaga kerja sehingga lambat, tidak konsisten, dan rentan bias ketika menghadapi varietas berdimensi serupa. Pemanfaatan visi komputer untuk mengekstraksi fitur geometris biji secara otomatis lalu mengklasifikasikannya dengan model pembelajaran mesin menawarkan solusi penyortiran yang cepat dan terukur (Koklu dan Ozkan 2020).</p>
<p>Dataset UCI Dry Bean merekam 16 fitur morfologi numerik dari 13.611 biji kering yang terbagi ke dalam tujuh varietas (UCI 2020). Karakteristik utama data ini mencakup perbedaan skala ekstrem antarfitur (lebih dari 250.000 kali antara luas area dan faktor bentuk), ketimpangan proporsi kelas sebesar 6,79 : 1, serta multikolinearitas tinggi antarfitur dimensi. Kondisi tersebut menjadikan arsitektur Multilayer Perceptron (MLP) relevan untuk dikaji karena mampu membentuk batas keputusan non-linear pada ruang fitur kontinu, sekaligus menjadi sarana empiris untuk menguji pengaruh standardisasi, regularisasi, penanganan ketidakseimbangan kelas, dan interpretabilitas model sesuai ketentuan proyek akhir KOM1327 (IPB 2026).</p>
<p>Tujuan proyek akhir ini adalah:</p>
<ol>
  <li>Membangun pipeline klasifikasi multi-kelas berbasis MLP yang bebas data leakage dan sepenuhnya dapat direproduksi (benih acak 42) pada UCI Dry Bean Dataset.</li>
  <li>Membandingkan kinerja MLP terhadap baseline Decision Tree melalui variasi konfigurasi hidden layer, parameter pembelajaran (laju belajar dan regularisasi L2), ablasi tanpa standardisasi, serta penanganan imbalance menggunakan SMOTE.</li>
  <li>Menganalisis perilaku konvergensi (loss curve dan learning curve) serta membedah kesalahan klasifikasi pada confusion matrix secara morfologis.</li>
  <li>Mengevaluasi interpretabilitas model dengan SHAP dan LIME, membandingkan kontribusi fiturnya terhadap Decision Tree, serta menguji kestabilan kinerja ketika fitur redundan dipangkas.</li>
</ol>

<h2>2. Formulasi Masalah</h2>
<p>Permasalahan dirumuskan sebagai tugas klasifikasi tersupervisi multi-kelas pada data tabular numerik. Diberikan vektor fitur morfologi <i>x</i> berdimensi 16, model mempelajari fungsi pemetaan yang menetapkan setiap sampel biji ke salah satu dari tujuh kelas varietas: BARBUNYA, BOMBAY, CALI, DERMASON, HOROZ, SEKER, dan SIRA.</p>
<ul>
  <li><strong>Masukan (Input):</strong> 12 fitur dimensi (Area, Perimeter, MajorAxisLength, MinorAxisLength, AspectRation, Eccentricity, ConvexArea, EquivDiameter, Extent, Solidity, roundness, Compactness) dan 4 fitur bentuk (ShapeFactor1 sampai ShapeFactor4).</li>
  <li><strong>Keluaran (Output):</strong> distribusi probabilitas Softmax untuk ketujuh kelas beserta label kelas terprediksi berdasarkan nilai probabilitas tertinggi (argmax).</li>
  <li><strong>Batasan Ruang Lingkup:</strong> penelitian menggunakan fitur numerik tabular resmi tanpa pemrosesan citra mentah atau CNN. Seluruh pemilihan arsitektur, hiperparameter, SMOTE, dan seleksi fitur dilakukan ketat pada data latih dan validasi; data uji (test set) dievaluasi satu kali saja pada tahap akhir.</li>
  <li><strong>Metrik Evaluasi:</strong> Macro-F1 dijadikan metrik seleksi utama selain Accuracy karena distribusi kelas tidak seimbang (6,79 : 1), sehingga kegagalan pada varietas minoritas tidak tertutupi oleh kelas mayoritas. Waktu pelatihan dan confusion matrix dicatat sebagai metrik pendamping.</li>
</ul>

<h2>3. Data dan Preprocessing</h2>
<h3>3.1 Audit Awal dan Analisis Multikolinearitas</h3>
<p>Dataset resmi <code>Dry_Bean_Dataset.arff</code> (UCI 2020) terdiri atas 13.611 baris dan 17 kolom (16 fitur numerik bertipe float dan 1 label kategorikal Class) dengan nol nilai hilang (missing values). Audit integritas menemukan 68 baris duplikat persis. Apabila tidak dibersihkan sebelum pembagian data, sampel identik berisiko tersebar ke data latih dan data uji sehingga memicu kebocoran data (data leakage). Tabel 1 dan Gambar 1 menyajikan distribusi ketujuh kelas varietas beserta ketimpangan skala antarfitur.</p>

<div class="table-wrap">
  <p class="table-cap">Tabel 1 Distribusi tujuh kelas varietas pada UCI Dry Bean Dataset (data awal)</p>
  <table class="data-table">
    <thead>
      <tr><th>Kelas Varietas</th><th class="num">Sampel</th><th class="num">Proporsi (%)</th><th>Karakteristik Utama dari Audit Data</th></tr>
    </thead>
    <tbody>
      <tr><td>DERMASON</td><td class="num">3546</td><td class="num">26,05</td><td>Kelas mayoritas; ukuran paling kecil (rata-rata Area 32.119)</td></tr>
      <tr><td>SIRA</td><td class="num">2636</td><td class="num">19,37</td><td>Kelas terbanyak kedua; berbatasan morfologi dengan DERMASON</td></tr>
      <tr><td>SEKER</td><td class="num">2027</td><td class="num">14,89</td><td>Bentuk relatif bulat (roundness tinggi)</td></tr>
      <tr><td>HOROZ</td><td class="num">1928</td><td class="num">14,17</td><td>Bentuk paling memanjang (AspectRation tinggi)</td></tr>
      <tr><td>CALI</td><td class="num">1630</td><td class="num">11,98</td><td>Ukuran besar-menengah; cukup mirip dengan BARBUNYA</td></tr>
      <tr><td>BARBUNYA</td><td class="num">1322</td><td class="num">9,71</td><td>Ukuran besar-menengah dengan kontur lebih kompak</td></tr>
      <tr><td>BOMBAY</td><td class="num">522</td><td class="num">3,84</td><td>Kelas minoritas (rasio 6,79 : 1); ukuran sangat besar (Area 173.485)</td></tr>
      <tr class="hi"><td>Total Awal</td><td class="num">13.611</td><td class="num">100,00</td><td>Setelah deduplikasi 68 baris: 13.543 sampel unik</td></tr>
    </tbody>
  </table>
</div>

<figure>
  <img src="figures/01_eda_distribusi.png" alt="Distribusi kelas dan rentang skala fitur" />
  <figcaption>Gambar 1 Distribusi tujuh kelas varietas (atas) dan rentang skala 16 fitur dalam skala logaritmik (bawah)</figcaption>
</figure>

<p>Audit skala fitur memperlihatkan ketimpangan lebih dari lima orde magnitudo: Area berada pada rentang 20.420 sampai 254.616 dan ConvexArea 20.684 sampai 263.261, sementara ShapeFactor2 berada pada rentang 0,0006 sampai 0,0037 dan ShapeFactor1 0,0028 sampai 0,0105. Tanpa standardisasi, fitur berbesaran ratusan ribu mendominasi gradien MLP sehingga optimasi gagal konvergen dengan baik.</p>
<p>Pemeriksaan korelasi Pearson pada Gambar 2 mengungkap 15 pasangan fitur dengan multikolinearitas ekstrem (|r| &ge; 0,95). Korelasi tertinggi muncul pada pasangan Area dengan ConvexArea (r = 0,9999), Compactness dengan ShapeFactor3 (r = 0,9987), Perimeter dengan EquivDiameter (r = 0,9914), AspectRation dengan Compactness (r = -0,9877), serta Eccentricity dengan ShapeFactor3 (r = -0,9811). Temuan ini berperan besar dalam menjelaskan perbedaan peringkat fitur antara MLP dan Decision Tree pada Bab 7.</p>

<figure>
  <img src="figures/02_korelasi_fitur.png" alt="Matriks korelasi Pearson" />
  <figcaption>Gambar 2 Matriks korelasi Pearson antar 16 fitur morfologi yang memperlihatkan klaster multikolinearitas ukuran dan kebulatan</figcaption>
</figure>

<h3>3.2 Kontrak Preprocessing Anti-Data Leakage</h3>
<p>Untuk menjamin validitas evaluasi, seluruh tahap preprocessing dijalankan dengan urutan ketat sebagai berikut:</p>
<ol>
  <li><strong>Deduplikasi:</strong> menghapus 68 baris duplikat persis sebelum pembagian data sehingga tersisa 13.543 sampel unik.</li>
  <li><strong>Label Encoding:</strong> memetakan tujuh nama varietas ke indeks numerik 0 sampai 6 dengan kamus pemetaan tetap.</li>
  <li><strong>Stratified Split (70/15/15):</strong> membagi data secara terstratifikasi (random_state = 42) menjadi Train (9480 sampel), Validation (2031 sampel), dan Test (2032 sampel) dengan proporsi kelas identik pada tiap partisi.</li>
  <li><strong>Standardisasi (StandardScaler):</strong> estimasi rata-rata dan simpangan baku dilakukan eksklusif pada data latih (X_train), kemudian parameternya diterapkan untuk mentransformasi data latih, validasi, dan uji.</li>
</ol>

<h2>4. Metode dan Alasan Pemilihan</h2>
<h3>4.1 Alasan Pemilihan MLP dibandingkan dengan Decision Tree</h3>
<p>Decision Tree mempartisi ruang fitur melalui aturan potongan tegak lurus sumbu (axis-aligned splits). Pada data morfologi kontinu yang memiliki korelasi diagonal kuat antarfitur (misalnya relasi Area, Perimeter, dan rasio sumbu), batas keputusan berbentuk tangga membutuhkan kedalaman pohon besar dan cenderung mudah overfitting. Sebaliknya, Multilayer Perceptron (MLP) memproyeksikan fitur melalui kombinasi linear berbobot dan aktivasi non-linear sehingga mampu membentuk batas keputusan melengkung yang lebih halus serta memanfaatkan informasi lintas fitur secara simultan.</p>

<h3>4.2 Aliran Komputasi MLP dan Prinsip Backpropagation</h3>
<p>Model utama dibangun menggunakan MLPClassifier (scikit-learn) dengan struktur berlapis yang memproses fitur terstandarisasi secara terarah melalui lima tahapan komputasi berikut:</p>
<table class="eq-table">
  <tr><td class="eq-no">1.</td><td class="eq-lbl">Input Layer:</td><td>x berdimensi 16 (fitur morfologi hasil StandardScaler)</td></tr>
  <tr><td class="eq-no">2.</td><td class="eq-lbl">Hidden Layer:</td><td>z<sup>(l)</sup> = W<sup>(l)</sup>a<sup>(l-1)</sup> + b<sup>(l)</sup>, a<sup>(l)</sup> = max(0, z<sup>(l)</sup>) [aktivasi ReLU]</td></tr>
  <tr><td class="eq-no">3.</td><td class="eq-lbl">Output Layer:</td><td>p<sub>k</sub> = exp(z<sub>k</sub>) / &Sigma;<sub>j</sub> exp(z<sub>j</sub>), k = 0, ..., 6 [Softmax 7 kelas]</td></tr>
  <tr><td class="eq-no">4.</td><td class="eq-lbl">Loss CE + L2:</td><td>L = -(1/N) &Sigma;<sub>i</sub> &Sigma;<sub>k</sub> y<sub>i,k</sub> log(p<sub>i,k</sub>) + (&alpha;/2) ||W||<sub>2</sub><sup>2</sup></td></tr>
  <tr><td class="eq-no">5.</td><td class="eq-lbl">Backprop + Adam:</td><td>hitung &part;L/&part;W<sup>(l)</sup> via aturan rantai &rarr; update bobot Adam</td></tr>
</table>
<p>Fungsi aktivasi ReLU dipilih pada lapisan tersembunyi karena menekan risiko vanishing gradient dan mempercepat komputasi dibandingkan dengan sigmoid atau tanh. Fungsi objektif Categorical Cross-Entropy mengukur ketidaksesuaian probabilitas prediksi terhadap label asli, sementara suku penalti regularisasi L2 (&alpha;) menahan besarnya bobot agar model tidak menghafal derau data latih. Pada setiap iterasi, backpropagation menyebarkan gradien galat dari lapisan output mundur ke setiap lapisan bobot menggunakan aturan rantai kalkulus, lalu optimizer Adam (Kingma dan Ba 2015) memperbarui bobot memakai rata-rata momen pertama dan kedua gradien yang diskalakan oleh laju belajar awal (learning_rate_init).</p>

<h3>4.3 Penanganan Imbalance (SMOTE) dan Interpretabilitas (SHAP dan LIME)</h3>
<p>Untuk menanggapi rasio ketidakseimbangan kelas 6,79 : 1, metode Synthetic Minority Over-sampling Technique atau SMOTE (Chawla et al. 2002) diuji dengan membentuk sampel sintetis berbasis interpolasi k-nearest neighbors hanya pada data latih (dari 9480 menjadi 17.374 sampel, masing-masing 2482 sampel per kelas). Validation Set dan Test Set tidak pernah disentuh SMOTE. Selanjutnya, untuk membuka sifat kotak hitam MLP, digunakan SHAP KernelExplainer (Lundberg dan Lee 2017) pada subsampel terstratifikasi Validation Set (140 sampel, background kmeans 50 klaster) demi peringkat fitur global bebas test leakage, serta LIME (Ribeiro et al. 2016) untuk diagnosis lokal kasus prediksi tertentu.</p>

<h2>5. Rancangan Eksperimen</h2>
<p>Seluruh eksperimen dijalankan secara deterministik menggunakan Python 3.14.8, scikit-learn 1.9.1, imbalanced-learn 0.14.2, shap 0.54.1, dan RANDOM_SEED = 42. Batas iterasi ditetapkan sebesar MAX_ITER = 500 agar seluruh konfigurasi MLP mencapai konvergensi penuh tanpa terhenti dini oleh batas epoch. Matriks skenario eksperimen terkontrol dirangkum pada Tabel 2.</p>

<div class="table-wrap">
  <p class="table-cap">Tabel 2 Matriks skenario eksperimen terkontrol</p>
  <table class="data-table">
    <thead>
      <tr><th>Kode</th><th>Fokus Pengujian</th><th>Konfigurasi yang Dibandingkan</th><th>Tujuan Evaluasi</th></tr>
    </thead>
    <tbody>
      <tr><td>B1</td><td>Baseline Decision Tree</td><td>DT-Default (tanpa batas kedalaman) dan DT-Pruned (max_depth = 10)</td><td>Pembanding non-neural dan gejala overfitting pohon</td></tr>
      <tr><td>E1</td><td>Variasi Hidden Layer MLP</td><td>(32,), (128,), (64, 32), dan (256, 128, 64) dengan ReLU, Adam, lr = 0,001</td><td>Dampak kapasitas arsitektur terhadap generalisasi</td></tr>
      <tr><td>E2a</td><td>Variasi Learning Rate</td><td>learning_rate_init sebesar 0,0001, 0,001, dan 0,01 pada arsitektur terbaik E1</td><td>Stabilitas dan kecepatan konvergensi optimasi Adam</td></tr>
      <tr><td>E2b</td><td>Variasi Regularisasi L2</td><td>alpha sebesar 0,0001, 0,01, 0,1, dan 1,0 pada lr terbaik E2a</td><td>Keseimbangan bias-variance (underfitting dan overfitting)</td></tr>
      <tr><td>A1</td><td>Ablasi Tanpa Scaling</td><td>Konfigurasi terbaik E2 pada data mentah tanpa StandardScaler</td><td>Bukti empiris urgensi standardisasi fitur</td></tr>
      <tr><td>E3</td><td>Penanganan Imbalance SMOTE</td><td>SMOTE Train-only pada DT-Pruned dan MLP terbaik E2, dievaluasi di Val asli</td><td>Verifikasi empiris kenaikan Macro-F1 dari SMOTE</td></tr>
    </tbody>
  </table>
</div>

<p>Diagnostik konvergensi dilakukan melalui Loss Curve (150 epoch via partial_fit) dan Learning Curve 5-fold cross-validation menggunakan pipeline imbalanced-learn (StandardScaler, SMOTE, lalu MLP) pada data latih mentah sehingga standardisasi dan SMOTE selalu dihitung ulang pada tiap fold tanpa kebocoran CV. Model final terpilih berdasarkan Val Macro-F1 tertinggi kemudian diuji tepat satu kali pada Test Set.</p>

<h2>6. Hasil Eksperimen</h2>
<h3>6.1 Hasil Validasi Seluruh Skenario</h3>
<p>Seluruh model MLP yang dirangkum pada Tabel 3 berhasil mencapai konvergensi penuh sebelum batas 500 iterasi tanpa peringatan gagal konvergen, sehingga perbandingan antarskenario berlangsung secara adil.</p>

<div class="table-wrap">
  <p class="table-cap">Tabel 3 Ringkasan hasil validasi seluruh skenario (E2a/E2b/A1/E3 MLP memakai arsitektur (32,); E2b/A1/E3 memakai lr = 0,001; A1/E3 MLP memakai &alpha; = 0,01; DT-Pruned memakai max_depth = 10)</p>
  <table class="data-table compact">
    <thead>
      <tr><th>Skenario / Model</th><th class="num">Train Acc</th><th class="num">Val Acc</th><th class="num">Train F1</th><th class="num">Val F1</th><th class="num">Waktu (s)</th><th class="num">Iter</th></tr>
    </thead>
    <tbody>
      <tr><td>B1: DT-Default</td><td class="num">1,0000</td><td class="num">0,8966</td><td class="num">1,0000</td><td class="num">0,9117</td><td class="num">0,120</td><td class="num">-</td></tr>
      <tr><td>B1: DT-Pruned (max_depth=10)</td><td class="num">0,9667</td><td class="num">0,9005</td><td class="num">0,9710</td><td class="num">0,9153</td><td class="num">0,097</td><td class="num">-</td></tr>
      <tr><td>E1: MLP-Small (32,)</td><td class="num">0,9423</td><td class="num">0,9276</td><td class="num">0,9526</td><td class="num">0,9378</td><td class="num">3,802</td><td class="num">335</td></tr>
      <tr><td>E1: MLP-Wide (128,)</td><td class="num">0,9475</td><td class="num">0,9276</td><td class="num">0,9576</td><td class="num">0,9371</td><td class="num">4,601</td><td class="num">220</td></tr>
      <tr><td>E1: MLP-Deep (64, 32)</td><td class="num">0,9443</td><td class="num">0,9257</td><td class="num">0,9554</td><td class="num">0,9364</td><td class="num">3,084</td><td class="num">147</td></tr>
      <tr><td>E1: MLP-Overcap (256, 128, 64)</td><td class="num">0,9814</td><td class="num">0,9178</td><td class="num">0,9873</td><td class="num">0,9322</td><td class="num">152,099</td><td class="num">240</td></tr>
      <tr><td>E2a: MLP (32,) lr=0,0001</td><td class="num">0,9301</td><td class="num">0,9271</td><td class="num">0,9417</td><td class="num">0,9365</td><td class="num">4,723</td><td class="num">317</td></tr>
      <tr><td>E2a: MLP (32,) lr=0,001</td><td class="num">0,9423</td><td class="num">0,9276</td><td class="num">0,9526</td><td class="num">0,9378</td><td class="num">4,609</td><td class="num">335</td></tr>
      <tr><td>E2a: MLP (32,) lr=0,01</td><td class="num">0,9424</td><td class="num">0,9257</td><td class="num">0,9536</td><td class="num">0,9371</td><td class="num">1,155</td><td class="num">84</td></tr>
      <tr><td>E2b: MLP (32,) alpha=0,0001</td><td class="num">0,9423</td><td class="num">0,9276</td><td class="num">0,9526</td><td class="num">0,9378</td><td class="num">4,806</td><td class="num">335</td></tr>
      <tr><td>E2b: MLP (32,) alpha=0,01</td><td class="num">0,9430</td><td class="num">0,9286</td><td class="num">0,9534</td><td class="num">0,9390</td><td class="num">4,859</td><td class="num">335</td></tr>
      <tr><td>E2b: MLP (32,) alpha=0,1</td><td class="num">0,9392</td><td class="num">0,9276</td><td class="num">0,9492</td><td class="num">0,9380</td><td class="num">3,601</td><td class="num">242</td></tr>
      <tr><td>E2b: MLP (32,) alpha=1,0</td><td class="num">0,9287</td><td class="num">0,9202</td><td class="num">0,9402</td><td class="num">0,9296</td><td class="num">2,858</td><td class="num">202</td></tr>
      <tr><td>A1: MLP-NoScale (32,)</td><td class="num">0,3786</td><td class="num">0,3900</td><td class="num">0,3241</td><td class="num">0,3327</td><td class="num">0,479</td><td class="num">34</td></tr>
      <tr><td>E3: DT-Pruned + SMOTE</td><td class="num">0,9693</td><td class="num">0,9109</td><td class="num">0,9694</td><td class="num">0,9250</td><td class="num">0,248</td><td class="num">-</td></tr>
      <tr class="hi"><td>E3: MLP (32,) + SMOTE</td><td class="num">0,9597</td><td class="num">0,9321</td><td class="num">0,9597</td><td class="num">0,9417</td><td class="num">6,715</td><td class="num">260</td></tr>
    </tbody>
  </table>
</div>

<p>Tabel 3 memperlihatkan lima pola utama dari seluruh skenario pengujian:</p>
<ul>
  <li><strong>Kapasitas Arsitektur (E1):</strong> MLP-Small (32,) meraih Val Macro-F1 tertinggi (0,9378) dengan selisih Train dan Val kecil (0,0148) serta waktu latih hanya 3,80 detik. Sebaliknya, MLP-Overcap (256, 128, 64) memperlihatkan overfitting jelas: Train Macro-F1 melonjak ke 0,9873 namun Val Macro-F1 justru turun ke 0,9322 (selisih 0,0551) dengan biaya komputasi 40 kali lebih lama (152,10 detik).</li>
  <li><strong>Parameter Pembelajaran (E2a dan E2b):</strong> laju belajar 0,001 paling optimal dibandingkan dengan 0,0001 (lebih lambat dan Val F1 lebih rendah 0,9365) maupun 0,01 (konvergen cepat dalam 84 iterasi namun kurang halus pada 0,9371). Regularisasi moderat &alpha; = 0,01 mengangkat Val Macro-F1 ke 0,9390, sedangkan &alpha; = 1,0 memicu underfitting (Train F1 dan Val F1 sama-sama merosot ke 0,9402 dan 0,9296).</li>
  <li><strong>Urgensi Scaling (A1):</strong> penghapusan StandardScaler meruntuhkan performa MLP secara drastis ke Val Accuracy 0,3900 dan Val Macro-F1 0,3327 (berhenti dini pada iterasi 34).</li>
  <li><strong>Efek SMOTE (E3):</strong> penerapan SMOTE pada data latih meningkatkan Val Macro-F1 baik pada Decision Tree (0,9153 menjadi 0,9250) maupun MLP (0,9390 menjadi 0,9417). Rincian per kelas pada Validation Set menunjukkan SMOTE secara khusus mengangkat kelas tersulit SIRA (+0,0117, dari 0,8744 ke 0,8861), HOROZ (+0,0059), BARBUNYA (+0,0037), dan DERMASON (+0,0033), sementara kelas paling minoritas BOMBAY sudah sempurna (F1 = 1,0000) dengan maupun tanpa SMOTE.</li>
  <li><strong>Seleksi Model Final:</strong> konfigurasi E3 MLP (32,) dengan lr = 0,001, &alpha; = 0,01, dan SMOTE terpilih sebagai model final karena memperoleh Val Macro-F1 tertinggi (0,9417).</li>
</ul>

<h3>6.2 Kurva Konvergensi dan Evaluasi Akhir pada Test Set</h3>
<p>Gambar 3 menampilkan diagnostik pelatihan model final. Pada Loss Curve, Cross-Entropy Loss pelatihan turun cepat dalam 20 epoch pertama lalu melandai stabil hingga epoch 150 (Train Loss 0,1209; Val Loss 0,2113) tanpa lonjakan naik pada Validation Loss, menandakan tidak terjadi overfitting parah. Pada Learning Curve 5-fold CV (bebas leakage), skor Val Macro-F1 meningkat konsisten dari 0,930 pada 1516 sampel menjadi 0,9452 &plusmn; 0,0017 pada 7584 sampel dan terus menyempit terhadap kurva latih, menandakan generalisasi yang sehat.</p>

<figure>
  <img src="figures/03_loss_learning_curve.png" alt="Kurva Loss dan Learning Curve" />
  <figcaption>Gambar 3 Kurva Training vs Validation Loss per epoch (kiri) dan Learning Curve 5-fold CV pada pipeline Scaler + SMOTE + MLP (kanan)</figcaption>
</figure>

<p>Evaluasi akhir satu kali pada Test Set (2032 sampel) dirangkum pada Tabel 4. Model MLP final melampaui Baseline Decision Tree secara konsisten pada seluruh metrik agregat, dengan keunggulan +2,61% Accuracy dan +2,49% Macro-F1.</p>

<div class="table-wrap">
  <p class="table-cap">Tabel 4 Evaluasi final pada Test Set (2032 sampel) dan rincian per kelas MLP terpilih (lr = 0,001, alpha = 0,01)</p>
  <table class="data-table">
    <thead>
      <tr><th>Model / Kelas (Test Set)</th><th class="num">Support</th><th class="num">Precision</th><th class="num">Recall</th><th class="num">F1 / Macro-F1</th><th class="num">Accuracy</th></tr>
    </thead>
    <tbody>
      <tr><td>Baseline: DT-Pruned (depth=10)</td><td class="num">2032</td><td class="num">-</td><td class="num">-</td><td class="num">0,9119</td><td class="num">0,8976</td></tr>
      <tr class="hi"><td>Final: MLP (32,) + SMOTE</td><td class="num">2032</td><td class="num">0,9357</td><td class="num">0,9383</td><td class="num">0,9368</td><td class="num">0,9237</td></tr>
      <tr><td>&nbsp;&nbsp;&nbsp;BARBUNYA</td><td class="num">198</td><td class="num">0,9300</td><td class="num">0,9394</td><td class="num">0,9347</td><td class="num">-</td></tr>
      <tr><td>&nbsp;&nbsp;&nbsp;BOMBAY</td><td class="num">78</td><td class="num">1,0000</td><td class="num">1,0000</td><td class="num">1,0000</td><td class="num">-</td></tr>
      <tr><td>&nbsp;&nbsp;&nbsp;CALI</td><td class="num">245</td><td class="num">0,9463</td><td class="num">0,9347</td><td class="num">0,9405</td><td class="num">-</td></tr>
      <tr><td>&nbsp;&nbsp;&nbsp;DERMASON</td><td class="num">532</td><td class="num">0,9348</td><td class="num">0,8891</td><td class="num">0,9114</td><td class="num">-</td></tr>
      <tr><td>&nbsp;&nbsp;&nbsp;HOROZ</td><td class="num">279</td><td class="num">0,9431</td><td class="num">0,9498</td><td class="num">0,9464</td><td class="num">-</td></tr>
      <tr><td>&nbsp;&nbsp;&nbsp;SEKER</td><td class="num">304</td><td class="num">0,9452</td><td class="num">0,9638</td><td class="num">0,9544</td><td class="num">-</td></tr>
      <tr><td>&nbsp;&nbsp;&nbsp;SIRA</td><td class="num">396</td><td class="num">0,8506</td><td class="num">0,8914</td><td class="num">0,8705</td><td class="num">-</td></tr>
    </tbody>
  </table>
</div>

<h2>7. Analisis Kesalahan, Interpretabilitas, dan Keterbatasan</h2>
<h3>7.1 Analisis Confusion Matrix Berbasis Morfologi</h3>
<p>Dari 2032 sampel Test Set, model MLP final mencatat 155 misklasifikasi (7,63%), lebih rendah dibandingkan dengan Baseline Decision Tree (208 kesalahan, 10,24%). Gambar 4 memperlihatkan bahwa kelas BOMBAY diklasifikasikan sempurna (78 dari 78 benar, F1 = 1,0000), sementara kesalahan paling dominan terkonsentrasi pada pertukaran dua arah antara DERMASON dan SIRA: sebanyak 51 sampel DERMASON diprediksi SIRA (32,9% dari total error) dan 28 sampel SIRA diprediksi DERMASON (18,1%). Dua pasangan ini saja menyumbang 79 dari 155 kesalahan (51,0%), diikuti SIRA menjadi HOROZ (10 kasus, 6,5%) dan CALI menjadi BARBUNYA (9 kasus, 5,8%).</p>

<figure>
  <img src="figures/04_confusion_matrix_test.png" alt="Confusion Matrix Test Set" />
  <figcaption>Gambar 4 Confusion Matrix Baseline Decision Tree (kiri) dan model MLP terpilih (kanan) pada Test Set</figcaption>
</figure>

<p>Penelusuran kembali ke distribusi fitur asli pada Tabel 5 dan Gambar 5 membuktikan bahwa kesalahan tersebut masuk akal secara biologis dan domain, bukan cacat pemodelan. Varietas BOMBAY terpisah jauh dengan rata-rata luas 173.485 piksel persegi (hampir empat kali lebih besar), sehingga mudah dipisahkan oleh model sederhana sekalipun. Sebaliknya, ekor distribusi DERMASON (Area 32.119 &plusmn; 4676, AspectRation 1,490 &plusmn; 0,096, roundness 0,908 &plusmn; 0,029) bertumpang tindih langsung dengan SIRA (Area 44.729 &plusmn; 4547, AspectRation 1,570 &plusmn; 0,097, roundness 0,885 &plusmn; 0,024). Pada Gambar 5, hampir seluruh tanda silang merah (misklasifikasi) terletak tepat pada batas irisan kedua klaster tersebut.</p>

<div class="table-wrap">
  <p class="table-cap">Tabel 5 Profil morfologi aktual (rata-rata &plusmn; simpangan baku) pasangan tertukar (DERMASON dan SIRA) dibandingkan dengan kelas terpisah (BOMBAY)</p>
  <table class="data-table">
    <thead>
      <tr><th>Fitur Morfologi</th><th class="num">DERMASON</th><th class="num">SIRA</th><th class="num">BOMBAY (F1 = 1,0000)</th></tr>
    </thead>
    <tbody>
      <tr><td>Area</td><td class="num">32.118,7 &plusmn; 4676,1</td><td class="num">44.729,1 &plusmn; 4546,8</td><td class="num">173.485,1 &plusmn; 23.327,7</td></tr>
      <tr><td>Perimeter</td><td class="num">665,2 &plusmn; 50,5</td><td class="num">796,4 &plusmn; 44,4</td><td class="num">1585,6 &plusmn; 115,9</td></tr>
      <tr><td>MajorAxisLength</td><td class="num">246,6 &plusmn; 20,7</td><td class="num">299,4 &plusmn; 20,8</td><td class="num">593,2 &plusmn; 53,2</td></tr>
      <tr><td>MinorAxisLength</td><td class="num">165,7 &plusmn; 12,6</td><td class="num">190,8 &plusmn; 9,2</td><td class="num">374,4 &plusmn; 23,3</td></tr>
      <tr><td>AspectRation</td><td class="num">1,490 &plusmn; 0,096</td><td class="num">1,570 &plusmn; 0,097</td><td class="num">1,586 &plusmn; 0,119</td></tr>
      <tr><td>roundness</td><td class="num">0,908 &plusmn; 0,029</td><td class="num">0,885 &plusmn; 0,024</td><td class="num">0,864 &plusmn; 0,027</td></tr>
      <tr><td>ShapeFactor1</td><td class="num">0,008 &plusmn; 0,001</td><td class="num">0,007 &plusmn; 0,000</td><td class="num">0,003 &plusmn; 0,000</td></tr>
    </tbody>
  </table>
</div>

<figure>
  <img src="figures/05_error_analysis_dermason_sira.png" alt="Sebaran fitur DERMASON vs SIRA" />
  <figcaption>Gambar 5 Sebaran fitur Area vs Perimeter (kiri) dan MajorAxisLength vs ShapeFactor1 (kanan) memperlihatkan seluruh error berada pada zona overlap DERMASON dan SIRA</figcaption>
</figure>

<h3>7.2 Interpretabilitas Model: SHAP dan LIME dibandingkan dengan Decision Tree</h3>
<p>Perbandingan peringkat kepentingan fitur global antara MLP (SHAP pada Validation Set) dan Decision Tree (Gini Importance) pada Gambar 6 mengungkap perbedaan struktural yang tajam. Korelasi peringkat Spearman antarkeduanya sangat rendah (&rho; = 0,057, p = 0,8328), dan hanya 2 dari 5 fitur teratas yang sama, yaitu ShapeFactor1 (peringkat pertama pada keduanya: 12,65% pada MLP dan 24,13% pada DT) serta roundness (peringkat kedua pada MLP dengan 10,05% dan peringkat kelima pada DT dengan 7,09%).</p>

<figure>
  <img src="figures/06_feature_importance_shap_vs_dt.png" alt="SHAP vs Decision Tree Gini" />
  <figcaption>Gambar 6 Perbandingan kepentingan fitur global antara MLP berbasis SHAP pada Validation Set (atas) dan Decision Tree berbasis Gini Importance (bawah)</figcaption>
</figure>

<p>Perbedaan tajam peringkat fitur kedua model meskipun sama-sama mencapai akurasi sekitar 90% sampai 92% dijelaskan langsung oleh matriks korelasi pada Gambar 2 (15 pasangan |r| &ge; 0,95):</p>
<ul>
  <li><strong>Perilaku serakah Decision Tree:</strong> ketika beberapa fitur membawa informasi geometris identik, DT memilih satu wakil terkuat per klaster untuk split awal lalu mengabaikan kembarannya. Akibatnya, DT menempatkan ShapeFactor3 pada peringkat kedua (22,78%) sementara pasangan kolinearnya jatuh ke bawah (Compactness 1,30%, AspectRation 0,27%, Eccentricity 0,06%). Pola serupa terjadi pada klaster ukuran: MajorAxisLength (19,06%) dan Perimeter (15,11%) mendominasi sementara Area hanya 0,94% dan ConvexArea 0,15%.</li>
  <li><strong>Distribusi bobot MLP dengan L2:</strong> regularisasi L2 (&alpha; = 0,01) mendorong MLP membagi bobot secara lebih merata ke fitur-fitur berkorelasi sehingga delapan fitur utama berikut berkontribusi bersama secara stabil: ShapeFactor1 (12,65%), roundness (10,05%), ShapeFactor4 (8,88%), AspectRation (7,14%), Area (7,10%), ShapeFactor2 (7,02%), Eccentricity (6,41%), dan ConvexArea (6,34%).</li>
</ul>
<p>Penjelasan lokal LIME pada Gambar 7 memperkuat bukti tersebut pada level individu. Pada sampel BOMBAY yang diprediksi benar (P = 1,000), kombinasi fitur ukuran besar (Area &gt; 0,28, ConvexArea &gt; 0,29, MinorAxisLength &gt; 0,32, Perimeter &gt; 0,57) mendorong probabilitas secara serempak. Sebaliknya, pada sampel DERMASON yang salah diprediksi sebagai SIRA (P(SIRA) = 0,823), fitur kebulatan Eccentricity &le; -0,37 sebenarnya menolak kelas SIRA, namun dikalahkan oleh kombinasi ukuran biji yang sedikit lebih besar daripada rata-rata DERMASON (Area, ConvexArea, Perimeter, dan MajorAxisLength) sehingga melintasi batas keputusan SIRA.</p>

<figure>
  <img src="figures/07_lime_local_explanation.png" alt="Penjelasan lokal LIME" />
  <figcaption>Gambar 7 Penjelasan lokal LIME pada prediksi benar BOMBAY (atas) dan misklasifikasi DERMASON menjadi SIRA (bawah)</figcaption>
</figure>

<h3>7.3 Validasi Ketepatan Fitur dan Keterbatasan</h3>
<p>Sesuai prinsip evaluasi bahwa akurasi tinggi belum tentu menjamin seluruh fitur yang digunakan tepat atau non-redundan, dilakukan eksperimen ablasi fitur pada Validation Set dengan pipeline identik (StandardScaler, SMOTE, lalu MLP). Penghapusan otomatis fitur berkorelasi ekstrem (|r| &gt; 0,98 pada Train) menyisihkan empat fitur redundan (ConvexArea, EquivDiameter, Compactness, dan ShapeFactor3). Hasil perbandingan dirangkum pada Tabel 6 dan Gambar 8.</p>

<div class="table-wrap">
  <p class="table-cap">Tabel 6 Uji ketepatan dan redundansi fitur pada Validation Set (pipeline Scaler + SMOTE + MLP)</p>
  <table class="data-table">
    <thead>
      <tr><th>Subset Fitur</th><th class="num">Fitur</th><th class="num">Val Acc</th><th class="num">Val Macro-F1</th><th class="num">Selisih F1</th><th class="num">Waktu (s)</th><th class="num">Iter</th></tr>
    </thead>
    <tbody>
      <tr class="hi"><td>Semua 16 Fitur (Referensi)</td><td class="num">16</td><td class="num">0,9321</td><td class="num">0,9417</td><td class="num">0,0000</td><td class="num">6,974</td><td class="num">260</td></tr>
      <tr><td>Non-Redundan (|r| &le; 0,98)</td><td class="num">12</td><td class="num">0,9257</td><td class="num">0,9370</td><td class="num">-0,0047</td><td class="num">7,298</td><td class="num">277</td></tr>
      <tr><td>Top-8 SHAP (50% fitur)</td><td class="num">8</td><td class="num">0,9188</td><td class="num">0,9301</td><td class="num">-0,0116</td><td class="num">4,441</td><td class="num">177</td></tr>
    </tbody>
  </table>
</div>

<figure>
  <img src="figures/08_feature_selection_ablation.png" alt="Ablasi fitur" />
  <figcaption>Gambar 8 Perbandingan Val Accuracy dan Val Macro-F1 untuk subset 16 fitur, 12 fitur non-redundan, dan Top-8 SHAP</figcaption>
</figure>

<p>Hasil pada Tabel 6 dan Gambar 8 menunjukkan dua temuan utama. Pertama, pembuangan 25% fitur yang sangat kolinear hanya menurunkan Val Macro-F1 sebesar 0,0047 (dan pemangkasan separuh fitur ke Top-8 SHAP tetap mempertahankan 0,9301 dengan pelatihan 36% lebih cepat), mengonfirmasi adanya redundansi nyata pada 16 fitur awal. Kedua, selisih kecil +0,0047 pada 16 fitur menandakan rasio halus antara fitur berkorelasi (seperti Area dibagi ConvexArea terkait kecekungan kontur) masih memberi sedikit sinyal pembeda non-linear bagi MLP.</p>
<p>Keterbatasan utama studi ini mencakup dua hal. Pertama, dataset hanya berisi geometri 2D tanpa fitur warna kulit biji, corak bintik, atau tekstur permukaan, padahal fitur visual tersebut diperlukan untuk memisahkan DERMASON dan SIRA secara lebih tegas. Kedua, data dikumpulkan pada kondisi pencahayaan dan kamera terkendali untuk tujuh varietas Turki, sehingga penerapan pada varietas lokal atau kondisi lapangan memerlukan kalibrasi ulang dan validasi eksternal.</p>

<h2>8. Etika dan Pengungkapan Penggunaan AI Generatif</h2>
<p>Proyek ini mematuhi prinsip integritas akademik melalui tiga komitmen utama:</p>
<ul>
  <li><strong>Sitasi dan Keterbukaan Reproduksibilitas:</strong> seluruh data menggunakan sumber publik resmi UCI Machine Learning Repository (Koklu dan Ozkan 2020; UCI 2020) tanpa modifikasi label. Seluruh kode, benih acak (RANDOM_SEED = 42), versi pustaka, dan keluaran tersimpan secara terbuka pada repositori GitHub kelompok.</li>
  <li><strong>Pengungkapan Transparan AI Generatif:</strong> kelompok memanfaatkan perangkat bantu AI generatif secara terbatas untuk meninjau struktur skrip Python, memverifikasi potensi kebocoran data pada pipeline preprocessing, SMOTE, dan SHAP, serta membantu penataan format dokumen. Seluruh keputusan perancangan eksperimen, eksekusi ulang notebook dari awal hingga akhir, verifikasi angka hasil uji, dan peninjauan kritis substansi dilakukan serta dipertanggungjawabkan sepenuhnya oleh keempat anggota kelompok (dirinci pada dokumen log kontribusi kelompok).</li>
  <li><strong>Dampak Penerapan Praktis:</strong> dalam skenario penyortiran pangan otomatis, kesalahan klasifikasi antara DERMASON dan SIRA dapat berdampak pada penetapan mutu komersial. Oleh sebab itu, model direkomendasikan dipakai dengan ambang probabilitas kepercayaan (confidence threshold) agar sampel pada zona batas ditinjau ulang oleh operator manusia.</li>
</ul>

<h2>9. Simpulan</h2>
<p>Rangkaian eksperimen terkontrol pada UCI Dry Bean Dataset (13.543 sampel unik setelah deduplikasi) menghasilkan empat simpulan utama:</p>
<ol>
  <li>Pipeline MLP (32,) dengan aktivasi ReLU, Adam (lr = 0,001), regularisasi L2 (&alpha; = 0,01), dan SMOTE pada data latih mencapai Test Accuracy 0,9237 dan Test Macro-F1 0,9368, melampaui Baseline Decision Tree (max_depth = 10, Test Accuracy 0,8976, Macro-F1 0,9119) sebesar +2,49% Macro-F1.</li>
  <li>Standardisasi berbasis data latih saja bersifat mutlak bagi MLP: penghapusan StandardScaler meruntuhkan Val Macro-F1 dari 0,9390 menjadi 0,3327. Kapasitas berlebihan (256, 128, 64) justru menimbulkan overfitting dan memperlambat pelatihan hingga 40 kali.</li>
  <li>Penerapan SMOTE secara anti-leakage pada Train meningkatkan Val Macro-F1 MLP (0,9390 ke 0,9417), terutama menolong kelas tumpang tindih SIRA (+0,0117), sementara kelas minoritas BOMBAY sudah sempurna (F1 = 1,0000) karena terpisah jauh secara ukuran. Lebih dari separuh misklasifikasi Test Set (51,0%) terjadi antara DERMASON dan SIRA tepat pada zona overlap morfologinya.</li>
  <li>Analisis SHAP dan LIME dibandingkan dengan Decision Tree (&rho; = 0,057) membuktikan adanya multikolinearitas ekstrem (15 pasangan |r| &ge; 0,95) yang menyebabkan DT memilih satu wakil split sedangkan MLP menyebar bobot. Pemangkasan empat fitur redundan (12 fitur) mempertahankan Val Macro-F1 0,9370. Untuk pengembangan lanjutan, penambahan fitur warna dan tekstur atau arsitektur hibrida citra-tabular disarankan guna memecah kebuntuan pemisahan DERMASON dan SIRA.</li>
</ol>

<h2>10. Daftar Pustaka</h2>
<div class="refs">
  <p>Chawla NV, Bowyer KW, Hall LO, Kegelmeyer WP. 2002. SMOTE: synthetic minority over-sampling technique. <i>J Artif Intell Res</i>. 16:321-357. doi:10.1613/jair.953.</p>
  <p>[IPB] Program Studi Ilmu Komputer IPB University. 2026. <i>Panduan Proyek Akhir Mata Kuliah Kecerdasan Buatan (KOM1327) Tahun Akademik 2026/2027</i>. Bogor: IPB University.</p>
  <p>Kingma DP, Ba J. 2015. Adam: a method for stochastic optimization. Di dalam: Bengio Y, LeCun Y, editor. <i>Proceedings of the 3rd International Conference on Learning Representations (ICLR)</i>; 2015 Mei 7-9; San Diego, Amerika Serikat. San Diego: ICLR.</p>
  <p>Koklu M, Ozkan IA. 2020. Multiclass classification of dry beans using computer vision and machine learning techniques. <i>Comput Electron Agric</i>. 174:105507. doi:10.1016/j.compag.2020.105507.</p>
  <p>Lundberg SM, Lee SI. 2017. A unified approach to interpreting model predictions. Di dalam: Guyon I, Luxburg UV, Bengio S, Wallach H, Fergus R, Vishwanathan S, Garnett R, editor. <i>Advances in Neural Information Processing Systems (NeurIPS)</i>; 2017 Des 4-9; Long Beach, Amerika Serikat. Red Hook: Curran Associates. hlm 4765-4774.</p>
  <p>Ribeiro MT, Singh S, Guestrin C. 2016. "Why should I trust you?": explaining the predictions of any classifier. Di dalam: <i>Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining</i>; 2016 Agu 13-17; San Francisco, Amerika Serikat. New York: ACM. hlm 1135-1144. doi:10.1145/2939672.2939778.</p>
  <p>[UCI] University of California Irvine Machine Learning Repository. 2020. Dry Bean Dataset (ID 602). [diakses 2026 Des 9]. https://archive.ics.uci.edu/dataset/602/dry+bean+dataset.</p>
</div>

</main>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description="Build laporan.pdf (PPKI IPB Ed. 4) via WeasyPrint")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    assert "\u2014" not in HTML and "\u2013" not in HTML, "em/en dash found in HTML"
    weasyprint_bin = shutil.which("weasyprint")
    if not weasyprint_bin:
        raise RuntimeError("weasyprint not found in PATH")

    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tf:
        tf.write(HTML)
        html_path = Path(tf.name)
    try:
        subprocess.run(
            [weasyprint_bin, "--base-url", str(ROOT), str(html_path), str(args.out)],
            check=True,
        )
    finally:
        html_path.unlink(missing_ok=True)
    print(f"Built {args.out} ({args.out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
