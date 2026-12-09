"""Generate synchronized 80-frame 20 FPS training GIFs (MLP vs Decision Tree) and build slides/presentasi.pptx.

Usage (from repo root):
    python3 slides/scripts/gen_gifs_pptx.py
"""
import argparse
import shutil
import subprocess
import warnings
from pathlib import Path
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.io import arff
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.decomposition import PCA
from sklearn.neural_network import MLPClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.exceptions import ConvergenceWarning
from pptx import Presentation
from pptx.util import Inches

warnings.filterwarnings("ignore", category=ConvergenceWarning)
warnings.filterwarnings("ignore", category=UserWarning)

ROOT = Path(__file__).resolve().parents[2]
DATA_ARFF = ROOT / "data" / "DryBeanDataset" / "Dry_Bean_Dataset.arff"
BUILD_DIR = ROOT / "slides" / "_build"
GIF_DIR = BUILD_DIR / "gifs"
HD_DIR = BUILD_DIR / "hd_slides"
DEFAULT_PDF = ROOT / "slides" / "presentasi.pdf"
DEFAULT_PPTX = ROOT / "slides" / "presentasi.pptx"

IPB_BLUE = "#263C92"
IPB_DARK = "#0E2841"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Liberation Sans", "DejaVu Sans"],
    "axes.edgecolor": "#94A3B8",
    "axes.linewidth": 1.0,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.facecolor": "#FFFFFF",
    "figure.facecolor": "#FFFFFF",
    "text.color": "#1E293B",
    "axes.labelcolor": "#334155",
    "xtick.color": "#475569",
    "ytick.color": "#1E293B",
})


def load_2d_data():
    raw, _ = arff.loadarff(DATA_ARFF)
    cols = [c for c in raw.dtype.names if c != "Class"]
    X_all = np.column_stack([raw[c].astype(float) for c in cols])
    y_raw = np.array([v.decode("utf-8") if isinstance(v, bytes) else str(v) for v in raw["Class"]])

    _, uniq_idx = np.unique(np.column_stack([X_all, y_raw]), axis=0, return_index=True)
    uniq_idx = np.sort(uniq_idx)
    X_u, y_u = X_all[uniq_idx], y_raw[uniq_idx]

    mask = np.isin(y_u, ["DERMASON", "SIRA", "SEKER"])
    X_sub, y_sub = X_u[mask], y_u[mask]
    le = LabelEncoder()
    y_enc = le.fit_transform(y_sub)

    X_sc = StandardScaler().fit_transform(X_sub)
    X_2d = PCA(n_components=2, random_state=42).fit_transform(X_sc)
    return X_2d, y_enc, list(le.classes_)


def render_series(Z_list, pred_list, titles, xx, yy, X_pts, y_pts, cls_names, title_col, show_ylabel, show_legend):
    cmap_bg = matplotlib.colors.ListedColormap(["#DCE4F5", "#FEF3C7", "#E0F2FE"])
    cls_cols = [IPB_BLUE, "#D97706", "#0284C7"]

    fig, ax = plt.subplots(figsize=(6.2, 4.7), dpi=125)
    fig.subplots_adjust(left=0.13 if show_ylabel else 0.08, right=0.98, top=0.90, bottom=0.13)
    ax.set_xlim(xx.min(), xx.max())
    ax.set_ylim(yy.min(), yy.max())
    ax.set_xlabel("Komponen Utama 1 (PC1 - Ukuran)", fontsize=10.5, fontweight="bold")
    if show_ylabel:
        ax.set_ylabel("Komponen Utama 2 (PC2 - Bentuk)", fontsize=10.5, fontweight="bold")
    ax.tick_params(labelsize=9.5)

    empty = np.empty((0, 2))
    ok_scatters, err_scatters = [], []
    for cname, ccol in zip(cls_names, cls_cols):
        sc_ok = ax.scatter(
            empty[:, 0], empty[:, 1],
            s=11, color=ccol, alpha=0.68, edgecolors="#FFFFFF", linewidths=0.25, label=cname, zorder=4,
        )
        sc_err = ax.scatter(
            empty[:, 0], empty[:, 1],
            s=22, color=ccol, marker="x", linewidths=1.35, alpha=0.92, zorder=6,
        )
        ok_scatters.append(sc_ok)
        err_scatters.append(sc_err)

    ax.scatter(
        empty[:, 0], empty[:, 1],
        s=22, color="#334155", marker="x", linewidths=1.35, label="Salah", zorder=6,
    )

    if show_legend:
        leg = ax.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=9.2, markerscale=1.45)
        leg.set_zorder(10)

    bg_im = ax.imshow(
        Z_list[0], origin="lower", extent=[xx.min(), xx.max(), yy.min(), yy.max()],
        aspect="auto", cmap=cmap_bg, vmin=-0.5, vmax=2.5, alpha=0.58, interpolation="nearest", zorder=1,
    )
    title_obj = ax.set_title(titles[0], fontsize=12.2, fontweight="bold", color=title_col, pad=10)
    contour_art = None

    frames = []
    for Z, preds, title in zip(Z_list, pred_list, titles):
        bg_im.set_data(Z)
        if contour_art is not None:
            contour_art.remove()
            contour_art = None
        if len(np.unique(Z)) > 1:
            contour_art = ax.contour(xx, yy, Z, colors=[IPB_DARK], linewidths=1.45, levels=[0.5, 1.5], zorder=3)

        ok_mask = preds == y_pts
        err_mask = ~ok_mask
        for ci, (sc_ok, sc_err) in enumerate(zip(ok_scatters, err_scatters)):
            cls_m = y_pts == ci
            m_ok = ok_mask & cls_m
            m_err = err_mask & cls_m
            sc_ok.set_offsets(X_pts[m_ok] if np.any(m_ok) else empty)
            sc_err.set_offsets(X_pts[m_err] if np.any(m_err) else empty)

        title_obj.set_text(title)
        fig.canvas.draw()
        rgba = np.asarray(fig.canvas.buffer_rgba())
        frames.append(Image.fromarray(rgba[:, :, :3].copy(), mode="RGB"))

    plt.close(fig)
    return frames


def save_smooth_gif(frames, path: Path, durations_ms):
    w, h = frames[0].size
    sample_strip = Image.new("RGB", (w, h * 3))
    sample_strip.paste(frames[0], (0, 0))
    sample_strip.paste(frames[len(frames) // 2], (0, h))
    sample_strip.paste(frames[-1], (0, h * 2))
    shared_pal = sample_strip.quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)

    pal_frames = [f.quantize(palette=shared_pal, dither=Image.Dither.NONE) for f in frames]
    pal_frames[0].save(
        path, save_all=True, append_images=pal_frames[1:],
        duration=durations_ms, loop=0, optimize=True,
    )
    print(f"Saved {path.name}: {len(frames)} frames, {path.stat().st_size:,} bytes, size={frames[0].size}")


def generate_gifs():
    GIF_DIR.mkdir(parents=True, exist_ok=True)
    X_2d, y_enc, cls_names = load_2d_data()
    X_tr, X_va, y_tr, y_va = train_test_split(X_2d, y_enc, test_size=0.2, stratify=y_enc, random_state=42)

    x_min, x_max = np.percentile(X_2d[:, 0], [1, 99])
    y_min, y_max = np.percentile(X_2d[:, 1], [1, 99])
    x_min -= 0.4; x_max += 0.4; y_min -= 0.4; y_max += 0.4
    xx, yy = np.meshgrid(np.linspace(x_min, x_max, 220), np.linspace(y_min, y_max, 220))
    grid = np.c_[xx.ravel(), yy.ravel()]

    rng = np.random.default_rng(42)
    sample_idx = rng.choice(len(X_va), size=min(850, len(X_va)), replace=False)
    X_pts, y_pts = X_va[sample_idx], y_va[sample_idx]
    N_FRAMES = 80

    # 1. MLP (32,) + L2: 80 smooth snapshots from Step 1 to Epoch 150
    mlp = MLPClassifier(hidden_layer_sizes=(32,), alpha=0.01, learning_rate_init=0.001, batch_size=200, max_iter=1, random_state=42)
    classes = np.array([0, 1, 2])
    perm_rng = np.random.default_rng(42)
    mlp_Z, mlp_preds, mlp_titles = [], [], []

    def record_mlp(label_str):
        mlp_Z.append(mlp.predict(grid).reshape(xx.shape))
        mlp_preds.append(mlp.predict(X_pts))
        acc = (mlp.predict(X_va) == y_va).mean() * 100
        mlp_titles.append(f"MLP (32,) + L2  |  {label_str}  |  Val Acc {acc:.1f}%")

    bs = 200
    n_batches = (len(X_tr) + bs - 1) // bs
    active_snaps = set(np.unique(np.round(np.geomspace(1, n_batches * 3, 50)).astype(int)))
    cand = 1
    while len(active_snaps) < 50:
        active_snaps.add(cand)
        cand += 1

    step_counter = 0
    for ep in range(1, 4):
        idx = perm_rng.permutation(len(X_tr))
        for bi in range(n_batches):
            sl = idx[bi * bs : (bi + 1) * bs]
            mlp.partial_fit(X_tr[sl], y_tr[sl], classes=classes)
            step_counter += 1
            if step_counter in active_snaps:
                record_mlp(f"Step {step_counter:2d} (Ep {ep})")

    ep_snaps = sorted(set(np.round(np.geomspace(4, 150, 34)).astype(int)))
    while len(ep_snaps) > (N_FRAMES - len(mlp_Z)):
        diffs = np.diff(ep_snaps)
        rm = int(np.argmin(diffs)) + 1
        if ep_snaps[rm] == 150:
            rm -= 1
        ep_snaps.pop(rm)
    ep_snaps = set(ep_snaps)

    for ep in range(4, 151):
        idx = perm_rng.permutation(len(X_tr))
        mlp.partial_fit(X_tr[idx], y_tr[idx], classes=classes)
        if ep in ep_snaps:
            record_mlp(f"Epoch {ep:3d}")

    # 2. Decision Tree (Gini): 80 leaf-by-leaf snapshots from 2 leaves to full Depth 10
    dt_full = DecisionTreeClassifier(max_depth=10, random_state=42).fit(X_tr, y_tr)
    max_leaves = int(dt_full.get_n_leaves())
    raw_leaves = list(range(2, 32)) + list(np.round(np.geomspace(33, max_leaves, N_FRAMES - 30 + 6)).astype(int))
    leaf_snaps = sorted(set(min(max_leaves, x) for x in raw_leaves))
    while len(leaf_snaps) > N_FRAMES:
        tail_idx = [i for i in range(1, len(leaf_snaps) - 1) if leaf_snaps[i] > 30]
        rm = min(tail_idx, key=lambda i: leaf_snaps[i + 1] - leaf_snaps[i - 1])
        leaf_snaps.pop(rm)
    while len(leaf_snaps) < N_FRAMES:
        for k in range(2, max_leaves):
            if k not in leaf_snaps:
                leaf_snaps.append(k)
                if len(leaf_snaps) == N_FRAMES:
                    break
        leaf_snaps.sort()

    dt_Z, dt_preds, dt_titles = [], [], []
    for k in leaf_snaps:
        dt = DecisionTreeClassifier(max_depth=10, max_leaf_nodes=k, random_state=42)
        dt.fit(X_tr, y_tr)
        dt_Z.append(dt.predict(grid).reshape(xx.shape))
        dt_preds.append(dt.predict(X_pts))
        acc = (dt.predict(X_va) == y_va).mean() * 100
        dt_titles.append(f"Decision Tree (Gini)  |  Depth {dt.get_depth():2d} ({dt.get_n_leaves():3d} daun)  |  Val Acc {acc:.1f}%")

    mlp_frames = render_series(mlp_Z, mlp_preds, mlp_titles, xx, yy, X_pts, y_pts, cls_names, IPB_BLUE, True, False)
    dt_frames = render_series(dt_Z, dt_preds, dt_titles, xx, yy, X_pts, y_pts, cls_names, IPB_DARK, False, True)

    durs = [50] * (N_FRAMES - 1) + [2000]
    mlp_gif = GIF_DIR / "mlp_training.gif"
    dt_gif = GIF_DIR / "dt_training.gif"
    save_smooth_gif(mlp_frames, mlp_gif, durs)
    save_smooth_gif(dt_frames, dt_gif, durs)
    return mlp_gif, dt_gif


def render_pdf_slides(pdf_path: Path):
    HD_DIR.mkdir(parents=True, exist_ok=True)
    for f in HD_DIR.glob("slide-*.png"):
        f.unlink()
    subprocess.run(["pdftoppm", "-png", "-r", "144", str(pdf_path), str(HD_DIR / "slide")], check=True)
    return sorted(HD_DIR.glob("slide-*.png"))


def make_clean_slide4_backdrop(slide4_png: Path) -> Path:
    """Mask static Slide 4 plot area to pure white so animated GIFs sit cleanly on the IPB chrome."""
    im = Image.open(slide4_png).convert("RGB")
    w, h = im.size
    # Content plot box matches CSS .content-zone plot slot (y: 20.5%..83.5%, x: 3.5%..96.5%)
    px = im.load()
    for y in range(int(h * 0.205), int(h * 0.835)):
        for x in range(int(w * 0.035), int(w * 0.965)):
            px[x, y] = (255, 255, 255)
    out = HD_DIR / "s4blank.png"
    im.save(out)
    return out


def build_pptx(slide_pngs, s4_blank_png: Path, mlp_gif: Path, dt_gif: Path, out_pptx: Path):
    prs = Presentation()
    prs.slide_width = Inches(13.333333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    for idx, img_path in enumerate(slide_pngs, start=1):
        slide = prs.slides.add_slide(blank_layout)
        bg = s4_blank_png if idx == 4 else img_path
        slide.shapes.add_picture(str(bg), Inches(0), Inches(0), width=prs.slide_width, height=prs.slide_height)
        if idx == 4:
            slide.shapes.add_picture(str(mlp_gif), Inches(0.50), Inches(1.56), width=Inches(6.08))
            slide.shapes.add_picture(str(dt_gif), Inches(6.75), Inches(1.56), width=Inches(6.08))

    prs.save(str(out_pptx))
    print(f"Saved {out_pptx} ({out_pptx.stat().st_size:,} bytes, {len(prs.slides)} slides)")


def main():
    parser = argparse.ArgumentParser(description="Generate Slide 4 training GIFs and build slides/presentasi.pptx")
    parser.add_argument("--pdf", type=Path, default=DEFAULT_PDF)
    parser.add_argument("--out", type=Path, default=DEFAULT_PPTX)
    parser.add_argument("--keep-build", action="store_true")
    args = parser.parse_args()

    mlp_gif, dt_gif = generate_gifs()
    slide_pngs = render_pdf_slides(args.pdf)
    assert len(slide_pngs) == 12, f"Expected 12 slides, got {len(slide_pngs)}"
    s4_blank = make_clean_slide4_backdrop(slide_pngs[3])
    build_pptx(slide_pngs, s4_blank, mlp_gif, dt_gif, args.out)
    if not args.keep_build and BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR)


if __name__ == "__main__":
    main()
