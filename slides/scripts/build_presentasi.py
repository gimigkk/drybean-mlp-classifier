"""Build the 12-slide IPB-themed HTML deck (slides/_build/presentasi.html) for PDF export.

Usage (from repo root):
    python3 slides/scripts/build_presentasi.py --template "/path/to/Template PPT IPB.pptx" --plots slides/_build/plots
"""
import argparse
import base64
import io
import zipfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BUILD_DIR = ROOT / "slides" / "_build"
TOTAL = 12


def b64_img(path: Path, resize=None, fmt="PNG") -> str:
    if resize is None and fmt == "PNG":
        data = path.read_bytes()
    else:
        im = Image.open(path)
        if resize:
            im = im.resize(resize, Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format=fmt, optimize=True)
        data = buf.getvalue()
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(data).decode("ascii")


def extract_ipb_media(template_pptx: Path, out_dir: Path) -> Path:
    media_dir = out_dir / "ipb_media"
    media_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(template_pptx, "r") as zf:
        for name in zf.namelist():
            if name.startswith("ppt/media/"):
                target = media_dir / Path(name).name
                if not target.exists():
                    target.write_bytes(zf.read(name))
    return media_dir


def resolve_plot(plot_dir: Path, name: str, fallback_fig: str) -> Path:
    p = plot_dir / name
    if p.exists():
        return p
    fb = ROOT / "figures" / fallback_fig
    if fb.exists():
        return fb
    raise FileNotFoundError(f"Missing plot {p} and fallback {fb}")


def chrome(num: int, title: str, subtitle: str, body: str, assets: dict) -> str:
    return f"""
<section class="slide" id="slide-{num}">
  <img src="{assets['LOGO_IPB']}" alt="IPB University" class="ipb-logo" />
  <img src="{assets['DIKTISAINTEK_DARK']}" alt="Diktisaintek Berdampak" class="dikti-logo" />
  <header class="page-head">
    <h2 class="h2">{title}</h2>
    <p class="sub">{subtitle}</p>
  </header>
  <main class="content-zone">
{body}
  </main>
  <div class="bottom-gold"></div>
  <div class="bottom-blue">
    <img src="{assets['BOTTOM_MOTIF']}" alt="" class="bottom-motif" />
    <span class="slide-num">{num} / {TOTAL}</span>
  </div>
</section>"""


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700;800&display=swap');

:root {
  --accent1: #263C92;
  --accent2: #314CBB;
  --accent3: #4D68D1;
  --accent4: #768ADB;
  --accent5: #FED80B;
  --dk1: #111827;
  --dk2: #0E2841;
  --muted: #5A6475;
  --soft: #F4F6FB;
  --font: 'Inter Tight', -apple-system, BlinkMacSystemFont, sans-serif;
}

* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 100%; height: 100%; background: #1E2430; font-family: var(--font); color: var(--dk1); -webkit-font-smoothing: antialiased; }

.stage-viewport { width: 100vw; height: 100vh; display: flex; align-items: center; justify-content: center; overflow: hidden; }
.stage-container { width: 1920px; height: 1080px; position: relative; transform-origin: center center; }

.slide { width: 1920px; height: 1080px; position: absolute; inset: 0; background: #FFFFFF; overflow: hidden; display: none; }
.slide.active { display: block; }

.ipb-logo { position: absolute; left: 72px; top: 34px; height: 48px; width: auto; z-index: 10; }
.dikti-logo { position: absolute; right: 72px; top: 34px; height: 48px; width: auto; z-index: 10; }
.dikti-cover { position: absolute; right: 56px; top: 34px; height: 48px; width: auto; z-index: 10; }
.bottom-gold { position: absolute; left: 0; right: 0; bottom: 50px; height: 9px; background: var(--accent5); z-index: 10; }
.bottom-blue { position: absolute; left: 0; right: 0; bottom: 0; height: 50px; background: var(--accent1); z-index: 10; }
.bottom-motif { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; opacity: 0.92; }
.slide-num { position: absolute; right: 72px; top: 50%; transform: translateY(-50%); color: rgba(255,255,255,0.94); font-size: 18px; font-weight: 600; z-index: 12; }

.c-bg { position: absolute; right: 0; top: 0; width: 1618px; height: 1080px; object-fit: cover; z-index: 1; }
.c-gold { position: absolute; left: 1472px; top: 0; width: 65px; height: 1080px; background: var(--accent5); z-index: 2; }
.c-blue { position: absolute; left: 1744px; top: 0; width: 176px; height: 1080px; background: var(--accent1); z-index: 2; }
.c-motif { position: absolute; left: 1537px; top: 0; width: 383px; height: 1080px; object-fit: cover; z-index: 3; }
.c-title-block { position: absolute; left: 72px; top: 256px; max-width: 1120px; z-index: 6; }
.c-title { font-size: 62px; font-weight: 800; color: var(--accent1); line-height: 1.08; letter-spacing: -0.015em; }
.c-sub { font-size: 27px; font-weight: 500; color: var(--accent2); margin-top: 20px; }
.c-ribbon { position: absolute; left: 0; top: 640px; background: var(--accent5); padding: 26px 68px 26px 72px; border-top-right-radius: 999px; border-bottom-right-radius: 999px; z-index: 6; }
.c-members { display: grid; grid-template-columns: repeat(2, auto); gap: 18px 64px; }
.c-members strong { display: block; font-size: 24px; font-weight: 700; color: var(--accent1); line-height: 1.2; }
.c-members span { display: block; font-size: 18px; font-weight: 500; color: var(--dk2); margin-top: 2px; }
.c-foot { position: absolute; left: 72px; bottom: 48px; font-size: 20px; font-weight: 500; color: var(--muted); z-index: 6; }

.page-head { position: absolute; left: 72px; right: 72px; top: 112px; }
.h2 { font-size: 46px; font-weight: 800; color: var(--accent1); line-height: 1.1; letter-spacing: -0.015em; }
.sub { font-size: 22px; font-weight: 500; color: var(--muted); margin-top: 8px; }
.content-zone { position: absolute; left: 72px; right: 72px; top: 224px; bottom: 92px; display: flex; align-items: center; }

.two-col { display: grid; grid-template-columns: 1.54fr 0.86fr; gap: 76px; width: 100%; height: 100%; min-height: 0; align-items: center; }
.two-col-cm { display: grid; grid-template-columns: 1.16fr 0.94fr; gap: 76px; width: 100%; height: 100%; min-height: 0; align-items: center; }
.plot-wrap { width: 100%; height: 100%; min-height: 0; overflow: hidden; display: flex; align-items: center; justify-content: flex-start; }
.plot-wrap-wide { width: 100%; flex: 1; min-height: 0; overflow: hidden; display: flex; align-items: center; justify-content: center; }
.plot-img { max-width: 100%; max-height: 100%; width: auto; height: auto; object-fit: contain; display: block; }

.full-plot-layout { display: flex; flex-direction: column; justify-content: space-between; width: 100%; height: 100%; gap: 22px; }
.bottom-note { font-size: 22px; line-height: 1.45; color: #334155; }
.bottom-note strong { color: var(--accent1); font-weight: 800; }

.aside-prose { display: flex; flex-direction: column; gap: 36px; justify-content: center; }
.stat-item { display: flex; flex-direction: column; gap: 8px; }
.stat-num { font-size: 62px; font-weight: 800; color: var(--accent1); line-height: 1; letter-spacing: -0.02em; }
.stat-num.red { color: #DC2626; }
.stat-subhead { font-size: 26px; font-weight: 800; color: var(--dk2); line-height: 1.2; }
.stat-text { font-size: 22px; line-height: 1.45; color: #334155; }
.aside-note { font-size: 21px; line-height: 1.48; color: var(--muted); }
.aside-note strong { color: var(--dk2); font-weight: 700; }

.metric-stack { display: flex; flex-direction: column; gap: 26px; }
.m-row { display: flex; align-items: center; gap: 26px; }
.m-val { font-size: 54px; font-weight: 800; color: var(--accent1); line-height: 1; width: 205px; flex-shrink: 0; font-variant-numeric: tabular-nums; }
.m-val.red { color: #DC2626; }
.m-lbl { font-size: 22px; font-weight: 700; color: var(--dk2); line-height: 1.3; }
.m-lbl em { font-style: normal; font-weight: 500; color: var(--muted); font-size: 19px; }

.flow-wrap { width: 100%; display: flex; flex-direction: column; gap: 40px; }
.flow-row { display: grid; grid-template-columns: 1fr 28px 1fr 28px 1fr 28px 1fr 28px 1fr; align-items: stretch; gap: 8px; }
.flow-arrow { display: flex; align-items: center; justify-content: center; font-size: 30px; font-weight: 700; color: var(--accent4); }
.step-box { background: var(--soft); display: flex; flex-direction: column; }
.step-box.locked { background: #FFFBEB; }
.step-head { padding: 18px 22px; font-size: 23px; font-weight: 800; color: #FFFFFF; }
.step-head.s1 { background: var(--accent1); }
.step-head.s2 { background: var(--accent2); }
.step-head.s3 { background: var(--accent3); }
.step-head.s4 { background: var(--accent4); }
.step-head.s5 { background: var(--accent5); color: var(--dk2); }
.step-body { padding: 28px 22px 32px; display: flex; flex-direction: column; gap: 14px; flex: 1; }
.step-val { font-size: 28px; font-weight: 800; color: var(--accent1); line-height: 1.15; }
.step-box.locked .step-val { color: var(--dk2); }
.step-body p { font-size: 20px; line-height: 1.48; color: #334155; }
.flow-foot { font-size: 22px; line-height: 1.45; color: #334155; }
.flow-foot strong { color: var(--accent1); font-weight: 800; }

.table-layout { width: 100%; height: 100%; display: flex; flex-direction: column; justify-content: center; gap: 36px; }
.ipb-table { width: 100%; border-collapse: collapse; font-size: 22px; }
.ipb-table th, .ipb-table td { padding: 24px 22px; text-align: left; }
.ipb-table thead th { background: var(--accent1); color: #FFFFFF; font-weight: 700; }
.ipb-table thead th.th-no { background: var(--accent5); color: var(--dk2); text-align: center; width: 72px; }
.ipb-table td.td-no { text-align: center; font-weight: 700; color: var(--accent1); }
.ipb-table th.num, .ipb-table td.num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.ipb-table tbody tr:nth-child(even) { background: var(--soft); }
.ipb-table tbody tr.row-win { background: #FFF8D6; }
.ipb-table tbody tr.row-fail td { color: #B91C1C; }

.slide-closing { background: var(--accent1); color: #FFFFFF; }
.cl-photo { position: absolute; left: 0; top: 0; width: 700px; height: 1080px; object-fit: cover; z-index: 1; }
.cl-gold-v { position: absolute; left: 700px; top: 0; width: 64px; height: 1080px; object-fit: cover; z-index: 2; }
.cl-panel { position: absolute; left: 764px; right: 0; top: 0; bottom: 0; padding: 40px 84px 56px 84px; display: flex; flex-direction: column; justify-content: space-between; z-index: 5; }
.cl-top-logos { display: flex; justify-content: space-between; align-items: center; }
.cl-logo-sm, .cl-dikti { height: 48px; width: auto; }
.cl-main { display: flex; flex-direction: column; gap: 40px; }
.cl-h2 { font-size: 52px; font-weight: 800; color: #FFFFFF; line-height: 1.08; letter-spacing: -0.015em; }
.cl-list { display: flex; flex-direction: column; gap: 32px; }
.cl-item strong { display: block; font-size: 26px; font-weight: 700; color: var(--accent5); margin-bottom: 6px; }
.cl-item p { font-size: 22px; line-height: 1.45; color: rgba(255,255,255,0.92); }
.cl-footer { font-size: 20px; color: #DBEAFE; font-weight: 500; }

.nav-controls { position: fixed; bottom: 16px; right: 20px; display: flex; gap: 10px; z-index: 999; background: rgba(14,40,65,0.85); color: #fff; padding: 6px 12px; border-radius: 999px; font-size: 14px; align-items: center; }
.nav-controls button { background: none; border: none; color: #fff; font-size: 18px; cursor: pointer; padding: 2px 8px; }

@media print {
  @page { size: 20in 11.25in; margin: 0; }
  html, body { background: #FFFFFF; width: 20in; height: 11.25in; }
  .stage-viewport { display: block; width: auto; height: auto; overflow: visible; }
  .stage-container { width: 1920px; height: auto; transform: none !important; }
  .slide { display: block !important; position: relative !important; page-break-after: always; break-after: page; }
  .slide:last-child { page-break-after: auto; break-after: auto; }
  .nav-controls { display: none !important; }
}
"""


def build_html(template_pptx: Path, plot_dir: Path, out_html: Path):
    media_dir = extract_ipb_media(template_pptx, BUILD_DIR)
    assets = {
        "COVER_BG": b64_img(media_dir / "image1.png", resize=(1618, 1080)),
        "COVER_MOTIF": b64_img(media_dir / "image2.png", resize=(383, 1080)),
        "CAMPUS_PHOTO": b64_img(media_dir / "image3.jpeg", resize=(960, 1080), fmt="JPEG"),
        "GOLD_STRIP_V": b64_img(media_dir / "image10.png", resize=(92, 1080)),
        "BOTTOM_MOTIF": b64_img(media_dir / "image5.png", resize=(1920, 50)),
        "LOGO_IPB": b64_img(media_dir / "image6.png"),
        "LOGO_IPB_WHITE": b64_img(media_dir / "image8.png"),
        "DIKTISAINTEK_DARK": b64_img(media_dir / "image16.png"),
        "DIKTISAINTEK_WHITE": b64_img(media_dir / "image13.png"),
    }

    fig_s2 = b64_img(resolve_plot(plot_dir, "fig_s2_dist.png", "01_eda_distribusi.png"))
    fig_s4 = b64_img(resolve_plot(plot_dir, "fig_s4_boundary.png", "05_error_analysis_dermason_sira.png"))
    fig_s6 = b64_img(resolve_plot(plot_dir, "fig_s6_curves.png", "03_loss_learning_curve.png"))
    fig_s7 = b64_img(resolve_plot(plot_dir, "fig_s7_cm.png", "04_confusion_matrix_test.png"))
    fig_s8 = b64_img(resolve_plot(plot_dir, "fig_s8_scatter.png", "05_error_analysis_dermason_sira.png"))
    fig_s9 = b64_img(resolve_plot(plot_dir, "fig_s9_shap_dt.png", "06_feature_importance_shap_vs_dt.png"))
    fig_s10 = b64_img(resolve_plot(plot_dir, "fig_s10_lime.png", "07_lime_local_explanation.png"))
    fig_s11 = b64_img(resolve_plot(plot_dir, "fig_s11_ablation.png", "08_feature_selection_ablation.png"))

    s1 = f"""
<section class="slide active" id="slide-1">
  <img src="{assets['COVER_BG']}" alt="" class="c-bg" />
  <div class="c-gold"></div>
  <div class="c-blue"></div>
  <img src="{assets['COVER_MOTIF']}" alt="" class="c-motif" />
  <img src="{assets['LOGO_IPB']}" alt="IPB University" class="ipb-logo" />
  <img src="{assets['DIKTISAINTEK_WHITE']}" alt="Diktisaintek Berdampak" class="dikti-cover" />
  <div class="c-title-block">
    <h1 class="c-title">KLASIFIKASI JENIS KACANG<br/>MENGGUNAKAN ARTIFICIAL<br/>NEURAL NETWORK</h1>
    <p class="c-sub">KOM1327 Kecerdasan Buatan &middot; Topik 7 &middot; Dataset UCI Dry Bean</p>
  </div>
  <div class="c-ribbon">
    <div class="c-members">
      <div><strong>Naufal Indra Rizky</strong><span>M0403241171</span></div>
      <div><strong>Zidny Ilman Nafi</strong><span>M0403241068</span></div>
      <div><strong>Gilang Muhamad Widiagung</strong><span>M0403241117</span></div>
      <div><strong>Daffa Nasywan Islamy</strong><span>M0403241037</span></div>
    </div>
  </div>
  <div class="c-foot">Kelompok 35 &middot; Program Studi Ilmu Komputer &middot; IPB University &middot; Desember 2026</div>
</section>"""

    s2 = chrome(2, "Eksplorasi Dataset", "UCI Dry Bean &middot; 13.543 biji unik setelah hapus 68 duplikat &middot; 16 fitur morfologi", f"""    <div class="two-col">
      <div class="plot-wrap"><img src="{fig_s2}" alt="Distribusi Kelas" class="plot-img" /></div>
      <div class="aside-prose">
        <div class="stat-item"><div class="stat-num">6,8 : 1</div><p class="stat-text">Ketimpangan kelas DERMASON (26,1%) terhadap BOMBAY (3,8%), sehingga evaluasi utama memakai Macro-F1.</p></div>
        <div class="stat-item"><div class="stat-num">&gt;250.000&times;</div><p class="stat-text">Beda skala antar fitur: ConvexArea mencapai 263.261 piksel&sup2;, sementara ShapeFactor2 hanya 0,0006 sampai 0,0037.</p></div>
        <p class="aside-note">Standardisasi fitur dan penanganan ketidakseimbangan kelas wajib dilakukan sebelum melatih jaringan saraf.</p>
      </div>
    </div>""", assets)

    s3 = chrome(3, "Alur Preprocessing", "Lima tahap berurutan untuk mencegah data leakage", """    <div class="flow-wrap">
      <div class="flow-row">
        <div class="step-box"><div class="step-head s1">1. Deduplikasi</div><div class="step-body"><div class="step-val">13.611 &rarr; 13.543</div><p>Hapus 68 baris identik sebelum pemecahan agar tidak ada biji kembar lintas partisi.</p></div></div>
        <div class="flow-arrow">&rarr;</div>
        <div class="step-box"><div class="step-head s2">2. Stratified Split</div><div class="step-body"><div class="step-val">70 / 15 / 15%</div><p>Train 9.480, Val 2.031, dan Test 2.032 sampel dengan proporsi 7 kelas terjaga.</p></div></div>
        <div class="flow-arrow">&rarr;</div>
        <div class="step-box"><div class="step-head s3">3. StandardScaler</div><div class="step-body"><div class="step-val">&mu;, &sigma; Train</div><p>Skala seluruh 16 fitur ke z-score memakai mean dan std dari Train Set saja.</p></div></div>
        <div class="flow-arrow">&rarr;</div>
        <div class="step-box"><div class="step-head s4">4. SMOTE</div><div class="step-body"><div class="step-val">2.482 / kelas</div><p>Oversampling Train dari 9.480 menjadi 17.374 sampel; Val dan Test dibiarkan asli.</p></div></div>
        <div class="flow-arrow">&rarr;</div>
        <div class="step-box locked"><div class="step-head s5">5. Uji Steril</div><div class="step-body"><div class="step-val">2.032 sampel</div><p>Test Set dikunci penuh selama tuning dan dievaluasi tepat satu kali di akhir.</p></div></div>
      </div>
      <p class="flow-foot"><strong>Isolasi data:</strong> Seluruh parameter transformasi dan pemilihan hyperparameter berhenti di tahap 1 sampai 4. Test Set tidak pernah memengaruhi pelatihan.</p>
    </div>""", assets)

    s4 = chrome(4, "Batas Keputusan Model", "Proyeksi 2D PCA kelas DERMASON, SIRA, dan SEKER", f"""    <div class="full-plot-layout">
      <div class="plot-wrap-wide"><img src="{fig_s4}" alt="Batas Keputusan MLP vs DT" class="plot-img" /></div>
      <p class="bottom-note"><strong>Perbandingan arsitektur:</strong> MLP satu lapis (32,) + ReLU + L2 (&alpha;=0,01) membentuk kurva halus dari 16 fitur serentak, sedangkan Decision Tree (max_depth=10) memotong satu fitur per cabang secara ortogonal.</p>
    </div>""", assets)

    s5 = chrome(5, "Hasil Eksperimen Validasi", "Enam konfigurasi model pada Validation Set (N = 2.031)", """    <div class="table-layout">
      <table class="ipb-table">
        <thead><tr><th class="th-no">No</th><th>Konfigurasi Model</th><th class="num">Val Accuracy</th><th class="num">Val Macro-F1</th><th class="num">Waktu Latih</th><th>Catatan</th></tr></thead>
        <tbody>
          <tr class="row-win"><td class="td-no">1</td><td><strong>MLP (32,) + L2 (&alpha;=0,01) + SMOTE</strong></td><td class="num"><strong>0,9321</strong></td><td class="num"><strong>0,9417</strong></td><td class="num"><strong>5,14 dtk</strong></td><td><strong>Terbaik: akurat, seimbang, dan cepat</strong></td></tr>
          <tr><td class="td-no">2</td><td>MLP (32,) + L2 (&alpha;=0,01)</td><td class="num">0,9286</td><td class="num">0,9390</td><td class="num">3,67 dtk</td><td>Penalti L2 menekan bobot berlebih (+0,0012 F1)</td></tr>
          <tr><td class="td-no">3</td><td>MLP (32,) Standar</td><td class="num">0,9276</td><td class="num">0,9378</td><td class="num">3,56 dtk</td><td>Baseline arsitektur satu lapis dengan scaling</td></tr>
          <tr><td class="td-no">4</td><td>MLP Dalam (256, 128, 64)</td><td class="num">0,9178</td><td class="num">0,9322</td><td class="num">42,53 dtk</td><td>Overfitting dan 8,3&times; lebih lambat dari MLP (32,)</td></tr>
          <tr><td class="td-no">5</td><td>Decision Tree (max_depth=10)</td><td class="num">0,9005</td><td class="num">0,9153</td><td class="num">0,10 dtk</td><td>Baseline non-neural; tercepat saat pelatihan</td></tr>
          <tr class="row-fail"><td class="td-no">6</td><td>MLP (32,) tanpa StandardScaler</td><td class="num">0,3900</td><td class="num">0,3327</td><td class="num">0,38 dtk</td><td>Gagal konvergen akibat dominasi skala fitur piksel</td></tr>
        </tbody>
      </table>
      <p class="bottom-note">Arsitektur ringkas satu lapis (32,) dengan regularisasi L2 dan SMOTE mengungguli jaringan tiga lapis sekaligus menghindari overfitting.</p>
    </div>""", assets)

    s6 = chrome(6, "Konvergensi & Validasi Silang", "Pelatihan 150 epoch dan 5-Fold Cross-Validation bebas leakage", f"""    <div class="full-plot-layout">
      <div class="plot-wrap-wide"><img src="{fig_s6}" alt="Kurva Loss dan Learning Curve" class="plot-img" /></div>
      <p class="bottom-note">Validation loss turun mulus hingga 0,2113 tanpa lonjakan overfitting, sementara 5-Fold CV menjaga variansi sangat sempit di 0,9452 &plusmn; 0,0017.</p>
    </div>""", assets)

    s7 = chrome(7, "Evaluasi Test Set", "Pengujian tunggal akhir pada 2.032 sampel steril", f"""    <div class="two-col-cm">
      <div class="plot-wrap"><img src="{fig_s7}" alt="Confusion Matrix Test Set" class="plot-img" /></div>
      <div class="aside-prose">
        <div class="metric-stack">
          <div class="m-row"><span class="m-val">0,9368</span><span class="m-lbl">Test Macro-F1<br/><em>Decision Tree: 0,9119</em></span></div>
          <div class="m-row"><span class="m-val">0,9237</span><span class="m-lbl">Test Accuracy<br/><em>Decision Tree: 0,8976</em></span></div>
          <div class="m-row"><span class="m-val red">155</span><span class="m-lbl">Total Kesalahan<br/><em>Turun 25,5% dari 208 (DT)</em></span></div>
        </div>
        <p class="aside-note"><strong>BOMBAY sempurna (F1 = 1,0000)</strong> dengan 78/78 tepat. <strong>SIRA terendah (0,8705)</strong> karena 79 kesalahan menumpuk pada pasangan DERMASON dan SIRA.</p>
      </div>
    </div>""", assets)

    s8 = chrome(8, "Analisis Kesalahan", "Sebaran fisik Area dan Perimeter pada Test Set", f"""    <div class="two-col">
      <div class="plot-wrap"><img src="{fig_s8}" alt="Sebaran DERMASON vs SIRA" class="plot-img" /></div>
      <div class="aside-prose">
        <div class="stat-item"><div class="stat-num red">51,0%</div><p class="stat-text">79 dari 155 total kesalahan Test Set terjadi akibat tumpang tindih kelas DERMASON dan SIRA.</p></div>
        <div class="stat-item"><div class="stat-subhead">Dimensi Fisik Beririsan</div><p class="stat-text">DERMASON (247 &times; 166 px) dan SIRA (299 &times; 191 px) saling menumpuk, berlawanan dengan BOMBAY (593 &times; 374 px) yang terpisah penuh.</p></div>
        <p class="aside-note">Fitur geometri saja mencapai batas pemisahan di zona tengah tanpa tambahan informasi warna atau tekstur kulit biji.</p>
      </div>
    </div>""", assets)

    s9 = chrome(9, "Interpretabilitas Global", "Perbandingan SHAP MLP dan Gini Decision Tree pada 16 fitur", f"""    <div class="two-col">
      <div class="plot-wrap"><img src="{fig_s9}" alt="SHAP vs Decision Tree" class="plot-img" /></div>
      <div class="aside-prose">
        <div class="stat-item"><div class="stat-num">&rho; = 0,057</div><p class="stat-text">Korelasi peringkat Spearman (p = 0,8328) menunjukkan kedua model memprioritaskan fitur yang bertolak belakang.</p></div>
        <div class="stat-item"><div class="stat-num">65,9%</div><p class="stat-text">Bobot Gini Decision Tree menumpuk di 3 fitur teratas (ShapeFactor1, ShapeFactor3, MajorAxisLength) dan menihilkan 7 fitur di bawah 1%.</p></div>
        <p class="aside-note">Regularisasi L2 pada MLP menyebar kontribusi merata ke seluruh 16 fitur (2,4% hingga 12,7%).</p>
      </div>
    </div>""", assets)

    s10 = chrome(10, "Interpretabilitas Lokal (LIME)", "Kontribusi fitur per sampel pada Test Set (Biru = dukung target, Merah = tolak target)", f"""    <div class="full-plot-layout">
      <div class="plot-wrap-wide"><img src="{fig_s10}" alt="Penjelasan Lokal LIME" class="plot-img" /></div>
      <p class="bottom-note">Pada kasus keliru DERMASON &rarr; SIRA (P = 0,823), sinyal bentuk Eccentricity (-0,178) sebenarnya menolak SIRA, namun kalah oleh tujuh indikator ukuran.</p>
    </div>""", assets)

    s11 = chrome(11, "Redundansi & Ablasi Fitur", "Pemangkasan 15 pasang fitur multikolinear (|r| &ge; 0,95) pada Validation Set", f"""    <div class="two-col">
      <div class="plot-wrap"><img src="{fig_s11}" alt="Ablasi Fitur" class="plot-img" /></div>
      <div class="aside-prose">
        <div class="stat-item"><div class="stat-num">-38%</div><p class="stat-text">Waktu latih turun dari 5,69 dtk menjadi 3,56 dtk dengan subset Top-8 SHAP, mempertahankan F1 0,9301 (~99% performa penuh).</p></div>
        <div class="stat-item"><div class="stat-num">0,9370</div><p class="stat-text">Val Macro-F1 dengan 12 fitur non-redundan; menghapus 4 fitur kembar (ConvexArea, EquivDiameter, Compactness, ShapeFactor3) hanya menurunkan skor 0,0047.</p></div>
      </div>
    </div>""", assets)

    s12 = f"""
<section class="slide slide-closing" id="slide-12">
  <img src="{assets['CAMPUS_PHOTO']}" alt="Kampus IPB University" class="cl-photo" />
  <img src="{assets['GOLD_STRIP_V']}" alt="" class="cl-gold-v" />
  <div class="cl-panel">
    <div class="cl-top-logos">
      <img src="{assets['LOGO_IPB_WHITE']}" alt="IPB University" class="cl-logo-sm" />
      <img src="{assets['DIKTISAINTEK_WHITE']}" alt="Diktisaintek Berdampak" class="cl-dikti" />
    </div>
    <div class="cl-main">
      <h2 class="cl-h2">Simpulan &amp; Rekomendasi</h2>
      <div class="cl-list">
        <div class="cl-item"><strong>1. MLP (32,) + L2 + SMOTE Unggul dan Stabil</strong><p>Meraih Test Macro-F1 0,9368 (vs Decision Tree 0,9119) dengan 5-Fold CV 0,9452 &plusmn; 0,0017.</p></div>
        <div class="cl-item"><strong>2. Standardisasi Wajib, Separuh Fitur Sudah Cukup</strong><p>Tanpa scaler F1 jatuh ke 0,3327; Top-8 SHAP menjaga F1 0,9301 dengan waktu latih 38% lebih cepat.</p></div>
        <div class="cl-item"><strong>3. Tambah Fitur Warna dan Tekstur Kulit Biji</strong><p>Langkah utama mengatasi 51% kesalahan di zona irisan morfologi DERMASON dan SIRA.</p></div>
      </div>
    </div>
    <div class="cl-footer">Terima Kasih &nbsp;&middot;&nbsp; Kelompok 35 &nbsp;&middot;&nbsp; KOM1327 Kecerdasan Buatan &nbsp;&middot;&nbsp; IPB University &nbsp;&middot;&nbsp; Desember 2026</div>
  </div>
</section>"""

    slides = "".join([s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12])
    html = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8" />
<title>Presentasi Akhir KOM1327 - Kelompok 35</title>
<style>{CSS}</style>
</head>
<body>
<div class="stage-viewport"><div class="stage-container" id="stage">{slides}</div></div>
<div class="nav-controls"><button id="prevBtn">&#8249;</button><span id="counter">1 / {TOTAL}</span><button id="nextBtn">&#8250;</button></div>
<script>
  const slides = Array.from(document.querySelectorAll('.slide'));
  const stage = document.getElementById('stage');
  const counter = document.getElementById('counter');
  let cur = 0;
  function show(i) {{ cur = Math.max(0, Math.min(slides.length - 1, i)); slides.forEach((s, k) => s.classList.toggle('active', k === cur)); counter.textContent = `${{cur + 1}} / ${{slides.length}}`; }}
  function fit() {{ stage.style.transform = `scale(${{Math.min(innerWidth / 1920, innerHeight / 1080)}})`; }}
  prevBtn.onclick = () => show(cur - 1);
  nextBtn.onclick = () => show(cur + 1);
  addEventListener('resize', fit);
  addEventListener('keydown', e => {{
    if (['ArrowRight', ' ', 'PageDown'].includes(e.key)) {{ e.preventDefault(); show(cur + 1); }}
    if (['ArrowLeft', 'PageUp'].includes(e.key)) {{ e.preventDefault(); show(cur - 1); }}
  }});
  fit(); show(0);
</script>
</body>
</html>"""
    assert "\u2014" not in html and "\u2013" not in html, "em/en dash found"
    assert html.count('<section class="slide') == TOTAL
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html, encoding="utf-8")
    print(f"Wrote {out_html} ({out_html.stat().st_size:,} bytes)")


def main():
    parser = argparse.ArgumentParser(description="Build 12-slide HTML presentation deck")
    parser.add_argument("--template", type=Path, default=Path.home() / "Downloads" / "Template PPT IPB.pptx")
    parser.add_argument("--plots", type=Path, default=BUILD_DIR / "plots")
    parser.add_argument("--out", type=Path, default=BUILD_DIR / "presentasi.html")
    args = parser.parse_args()
    build_html(args.template, args.plots, args.out)


if __name__ == "__main__":
    main()
