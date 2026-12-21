"""
Figuras del artículo (SoftwareX) – Open-sea Oil Spill Estimator
================================================================
Archivo único e independiente: vive en  paper_figures/  y NO modifica el código de  code/.
Importa los módulos de  code/  y ejecuta el mismo procesamiento que  main.py.

USO (desde la raíz del repositorio, o desde cualquier sitio):
    python paper_figures/make_paper_figures.py                # todo
    python paper_figures/make_paper_figures.py --only fig3 fig4
    python paper_figures/make_paper_figures.py --only fig6    # solo sensibilidad (34 ejecuciones)

SALIDAS  ->  paper_figures/output/
    fig3_persian_gulf.tif / .png          Fig. 3  (a) RGB  (b) detección  (c) espesor
    fig4_zakynthos.tif / .png             Fig. 4  (+ fig4_zakynthos_zoom.* con la ampliación)
    fig6_sensitivity.tif / .png           Fig. 6  (cuatro gráficos)
    sensitivity_results.csv               tabla de la hoja de registro (34 ejecuciones)
    scene_results.csv                     área y volúmenes de cada escena
    fig5_validation.tif / .png            Fig. 5  (solo si existen referencias, ver REFERENCES)
    fig_intermediate_<escena>.*           resultados intermedios, 5 paneles (alternativa a la Fig. 5)

Dependencias: solo las de requirements.txt (numpy, matplotlib, rasterio, scikit-image, opencv).
"""
import argparse
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
import csv
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm, ListedColormap
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Patch, Rectangle
import matplotlib.patheffects as pe

# ----------------------------------------------------------------------------------------
# RUTAS Y ESCENAS  (editar solo aquí si cambias carpetas)
# ----------------------------------------------------------------------------------------
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                      # raíz del repositorio
OUT = HERE / "output"
REFERENCES = HERE / "references"        # Fig. 5: coloca aquí  persian_gulf.tif  y  zakynthos.tif
                                        # (máscaras de referencia, >0 = petróleo)
sys.path.insert(0, str(ROOT / "code"))

SCENES = {
    "persian_gulf": dict(folder="29.2167, 50.2667_060526", label="Persian Gulf", year=2026,
                         date="6 May 2026", fig="fig3_persian_gulf", zoom=False),
    "zakynthos":    dict(folder="37.60, 20.85_070817", label="Zakynthos", year=2017,
                         date="7 August 2017", fig="fig4_zakynthos", zoom=True),
}

# Parámetros de la figura de espesor (idénticos en ambas escenas)
CMAP, TMIN, TMAX, CLASS_LIMITS = "viridis", 0.04, 50.0, (0.3, 5.0)
WIDTH_MM = 190          # ancho final: 90 / 140 / 190 mm
TIFF_DPI, PNG_DPI = 500, 300

# Diseño del análisis de sensibilidad (un parámetro por vez)
SENS_BASE = {"Z_HIGH": 8.0, "Z_LOW": 2.5, "CLOSING_PX": 10, "P_HIGH": 75}
SENS_VALUES = {"Z_HIGH": [6, 7, 8, 9, 10], "Z_LOW": [1.5, 2, 2.5, 3, 3.5],
               "CLOSING_PX": [6, 8, 10, 12, 14], "P_HIGH": [65, 70, 75, 80, 85]}

# ----------------------------------------------------------------------------------------
# Estilo
# ----------------------------------------------------------------------------------------
MM = 1 / 25.4
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
    "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8, "xtick.labelsize": 7,
    "ytick.labelsize": 7, "legend.fontsize": 7, "axes.linewidth": 0.6, "pdf.fonttype": 42,
})

def export(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.tif", dpi=TIFF_DPI, facecolor="white",
                pil_kwargs={"compression": "tiff_lzw"})
    fig.savefig(OUT / f"{name}.png", dpi=PNG_DPI, facecolor="white")
    plt.close(fig)
    print(f"  -> {OUT / name}.tif / .png")

def halo(c="white"):
    return [pe.withStroke(linewidth=2.2, foreground=c)]

def clean(ax):
    ax.set_xticks([]); ax.set_yticks([])

def panel_label(ax, letter):
    ax.text(0.02, 0.98, f"({letter})", transform=ax.transAxes, ha="left", va="top",
            fontsize=9, fontweight="bold", zorder=11, path_effects=halo())

def nice(x):
    for v in (0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100):
        if v >= x:
            return v
    return x

def scalebar(ax, transform, shape, length_km=None):
    px_m = abs(transform.a)                       # tamaño de píxel en metros (UTM)
    h, w = shape[:2]
    if length_km is None:
        length_km = nice(0.25 * w * px_m / 1000)
    L = length_km * 1000 / px_m
    x0, y0 = 0.05 * w, 0.95 * h
    ax.plot([x0, x0 + L], [y0, y0], color="black", lw=2.2, solid_capstyle="butt",
            zorder=10, path_effects=halo())
    ax.text(x0 + L / 2, y0 - 0.015 * h, f"{length_km:g} km", ha="center", va="bottom",
            fontsize=7, zorder=10, path_effects=halo())

def north_arrow(ax, transform, shape):
    if abs(transform.b) > 1e-9 or abs(transform.d) > 1e-9 or transform.e > 0:
        print("  AVISO: malla rotada/invertida; revisa la flecha del norte a mano.")
        return
    h, w = shape[:2]
    x, y = 0.93 * w, 0.20 * h
    ax.annotate("", xy=(x, y - 0.10 * h), xytext=(x, y),
                arrowprops=dict(arrowstyle="-|>", color="black", lw=1.2), zorder=10)
    ax.text(x, y + 0.035 * h, "N", ha="center", va="top", fontsize=7, zorder=10, path_effects=halo())

# ----------------------------------------------------------------------------------------
# Procesamiento (mismo flujo que code/main.py)
# ----------------------------------------------------------------------------------------
def prepare(folder_name):
    """Pasos que NO dependen de los parámetros del barrido: se calculan una sola vez por escena."""
    import config
    from io_bands import load_scene
    from water_mask import non_water_mask
    from anomaly import spectral_anomaly
    scene = load_scene(config.ROOT / "data" / folder_name)
    non_water = non_water_mask(scene["cube"], scene["valid"])
    water = ~non_water
    z, contrast = spectral_anomaly(scene["cube"], water)
    return dict(scene=scene, non_water=non_water, water=water, z=z, contrast=contrast)

def run(prep):
    """Segmentación + espesor + área/volumen con los valores actuales de config."""
    from segmentation import detect_oil
    from thickness import classify_thickness, pixel_thickness, estimate_area_volume
    mask = detect_oil(prep["z"], prep["contrast"], prep["water"], prep["non_water"])
    classes = classify_thickness(mask, prep["contrast"])
    res = estimate_area_volume(mask, classes, prep["scene"]["pixel_area_m2"])
    return mask, pixel_thickness(mask, classes), res

# ----------------------------------------------------------------------------------------
# Figuras 3 y 4
# ----------------------------------------------------------------------------------------
def case_figure(rgb, mask, th, transform, attribution, rect=None, scale_km=None, layout="row"):
    h, w = mask.shape
    fw = WIDTH_MM * MM
    if layout == "row":
        fig = plt.figure(figsize=(fw, fw * (h / w) / 3.4 + 0.25))
        gs = GridSpec(1, 4, width_ratios=[1, 1, 1, 0.05], wspace=0.06, left=0.01, right=0.91,
                      top=0.97, bottom=0.07)
        axs = [fig.add_subplot(gs[0, i]) for i in range(3)]
        cax = fig.add_subplot(gs[0, 3])
    else:
        fig = plt.figure(figsize=(fw, fw * (h / w) * 1.05 + 0.3))
        gs = GridSpec(2, 3, width_ratios=[1, 1, 0.04], wspace=0.05, hspace=0.04, left=0.01,
                      right=0.91, top=0.97, bottom=0.05)
        axs = [fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, 0:2])]
        cax = fig.add_subplot(gs[1, 2])
    a, b, c = axs
    a.imshow(rgb, interpolation="nearest")
    b.imshow(rgb, interpolation="nearest")
    ov = np.zeros(mask.shape + (4,)); ov[mask] = (1, 0, 0, 0.5)
    b.imshow(ov, interpolation="nearest")
    cmap = plt.get_cmap(CMAP).copy(); cmap.set_bad("#EDEDED")
    thm = np.where(mask & (th > 0), th, np.nan)             # fondo enmascarado ANTES del log
    im = c.imshow(np.ma.masked_invalid(thm), cmap=cmap, norm=LogNorm(TMIN, TMAX), interpolation="nearest")
    for ax, l in zip(axs, "abc"):
        clean(ax); panel_label(ax, l); scalebar(ax, transform, mask.shape, scale_km)
        if rect:
            r0, r1, c0, c1 = rect
            ax.add_patch(Rectangle((c0, r0), c1 - c0, r1 - r0, fill=False, ec="white", lw=1.6))
            ax.add_patch(Rectangle((c0, r0), c1 - c0, r1 - r0, fill=False, ec="black", lw=0.7, ls="--"))
    north_arrow(a, transform, mask.shape)
    b.legend(handles=[Patch(fc=(1, 0, 0, 0.5), ec="red", label="Candidate oil slick")],
             loc="upper right", frameon=True, framealpha=0.9)
    cb = fig.colorbar(im, cax=cax)
    cb.set_label("Estimated thickness (µm)")
    ticks = [0.04, 0.1, 0.3, 1, 5, 10, 50]
    cb.set_ticks(ticks); cb.set_ticklabels([f"{t:g}" for t in ticks])
    for lim in CLASS_LIMITS:
        cb.ax.axhline(lim, color="white", lw=1.2); cb.ax.axhline(lim, color="black", lw=0.5, ls="--")
    fig.text(0.01, 0.005, attribution, fontsize=6, ha="left", va="bottom")
    return fig

def auto_zoom(mask, margin=0.35):
    """Recuadro alrededor de la detección (filas y columnas de la malla)."""
    rows, cols = np.where(mask)
    r0, r1, c0, c1 = rows.min(), rows.max(), cols.min(), cols.max()
    mh, mw = int((r1 - r0) * margin) + 40, int((c1 - c0) * margin) + 40
    H, W = mask.shape
    return (max(r0 - mh, 0), min(r1 + mh, H), max(c0 - mw, 0), min(c1 + mw, W))

def make_case_figures(key, info, prep, mask, th, res):
    from rasterio.transform import Affine
    sc = prep["scene"]; tr = sc["profile"]["transform"]
    attr = f"Contains modified Copernicus Sentinel data ({info['year']})"
    rect = auto_zoom(mask) if info["zoom"] else None
    print(f"Fig. {info['fig']}: {info['label']}")
    export(case_figure(sc["rgb_norm"], mask, th, tr, attr, rect), info["fig"])
    if rect:
        r0, r1, c0, c1 = rect
        sl = (slice(r0, r1), slice(c0, c1))
        export(case_figure(sc["rgb_norm"][sl], mask[sl], th[sl], tr * Affine.translation(c0, r0),
                           attr + " - enlarged area"), info["fig"] + "_zoom")

# ----------------------------------------------------------------------------------------
# Figura 6 (sensibilidad)
# ----------------------------------------------------------------------------------------
def sensitivity(preps):
    import config
    rows = []
    for key, prep in preps.items():
        for par, vals in [("BASE", [None])] + list(SENS_VALUES.items()):
            for v in vals:
                if par != "BASE" and v == SENS_BASE[par]:
                    continue                                   # la base ya está en la serie BASE
                old = {k: getattr(config, k) for k in SENS_BASE}
                if par != "BASE":
                    setattr(config, par, v)
                row = dict(scene=key, parameter=par, value="" if v is None else v, is_base=par == "BASE")
                try:
                    mask, _, res = run(prep)
                    row.update(status="ok", detected_px=int(mask.sum()), area_m2=res["area_m2"],
                               vmin_m3=res["vol_min_m3"], vmax_m3=res["vol_max_m3"],
                               vmin_bbl=res["vol_min_bbl"], vmax_bbl=res["vol_max_bbl"])
                except AssertionError:
                    row.update(status="no_detection")
                finally:
                    for k, val in old.items():
                        setattr(config, k, val)
                rows.append(row)
                print(f"  [{key}] {par} = {row['value'] if row['value'] != '' else 'base'}: {row['status']}")
    for key in preps:
        base = next(r for r in rows if r["scene"] == key and r["is_base"])
        for r in rows:
            if r["scene"] == key and r["status"] == "ok":
                for src, dst in (("area_m2", "d_area_pct"), ("vmin_m3", "d_vmin_pct"), ("vmax_m3", "d_vmax_pct")):
                    r[dst] = 100 * (r[src] - base[src]) / base[src] if base[src] else r[src] - base[src]
    cols = ["scene", "parameter", "value", "is_base", "status", "detected_px", "area_m2", "vmin_m3",
            "vmax_m3", "vmin_bbl", "vmax_bbl", "d_area_pct", "d_vmin_pct", "d_vmax_pct"]
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "sensitivity_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
    return rows

def fig6(rows):
    styles = {"persian_gulf": dict(marker="o", ls="-", label="Persian Gulf"),
              "zakynthos": dict(marker="s", ls="--", label="Zakynthos")}
    def series(scene, par, col):
        g = [r for r in rows if r["scene"] == scene and r["status"] == "ok" and (r["parameter"] == par or r["is_base"])]
        pts = sorted((SENS_BASE[par] if r["is_base"] else float(r["value"]), r[col]) for r in g)
        return [p[0] for p in pts], [p[1] for p in pts]
    fig, axs = plt.subplots(2, 2, figsize=(140 * MM, 110 * MM), constrained_layout=True)
    panels = [("Z_HIGH", "Upper threshold (Z_HIGH)", "d_area_pct", "Area variation (%)", "Sensitivity to Z_HIGH"),
              ("Z_LOW", "Lower threshold (Z_LOW)", "d_area_pct", "Area variation (%)", "Sensitivity to Z_LOW"),
              ("CLOSING_PX", "Closing radius (px)", "d_area_pct", "Area variation (%)", "Sensitivity to morphological closing"),
              ("P_HIGH", "Upper percentile (P_HIGH)", None, "Volume-bound variation (%)", "Sensitivity to P_HIGH")]
    for ax, (par, xl, col, yl, title), l in zip(axs.flat, panels, "abcd"):
        for sc, st in styles.items():
            if col:
                x, y = series(sc, par, col)
                ax.plot(x, y, color="black", lw=1, ms=4, mfc="white", **st)
            else:
                for c, ls, bl in (("d_vmin_pct", ":", "min"), ("d_vmax_pct", "-.", "max")):
                    x, y = series(sc, par, c)
                    ax.plot(x, y, color="black", lw=1, ms=4, marker=st["marker"], mfc="white", ls=ls,
                            label=f"{st['label']} ({bl})")
        ax.axhline(0, color="0.5", lw=0.6); ax.axvline(SENS_BASE[par], color="0.5", lw=0.6, ls=(0, (2, 2)))
        ax.set_xlabel(xl); ax.set_ylabel(yl); ax.set_title(f"({l}) {title}", loc="left", fontsize=8)
        ax.legend(frameon=False, loc="best")
    print("Fig. 6: sensibilidad")
    export(fig, "fig6_sensitivity")

# ----------------------------------------------------------------------------------------
# Figura 5 (validación) y alternativa de resultados intermedios
# ----------------------------------------------------------------------------------------
def load_reference(path, profile):
    import rasterio
    from rasterio.vrt import WarpedVRT
    from rasterio.enums import Resampling
    with rasterio.open(path) as src, WarpedVRT(src, crs=profile["crs"], transform=profile["transform"],
            width=profile["width"], height=profile["height"], resampling=Resampling.nearest, nodata=0) as v:
        return v.read(1) > 0, v.dataset_mask() > 0

def fig5(preps, masks):
    cmap = ListedColormap(["#BDBDBD", "#FFFFFF", "#2CA02C", "#D62728", "#1F77B4"])  # inv, TN, TP, FP, FN
    fig, axs = plt.subplots(len(preps), 3, figsize=(190 * MM, 62 * MM * len(preps)),
                            constrained_layout=True, squeeze=False)
    rows = []
    for i, (key, prep) in enumerate(preps.items()):
        sc = prep["scene"]; tr = sc["profile"]["transform"]
        ref, ref_ok = load_reference(REFERENCES / f"{key}.tif", sc["profile"])
        pred = masks[key]
        valid = sc["valid"] & prep["water"] & ref_ok               # región válida común (solo agua)
        tp = (ref & pred & valid).sum(); fp = (~ref & pred & valid).sum()
        fn = (ref & ~pred & valid).sum(); tn = (~ref & ~pred & valid).sum()
        d = lambda n, m: 100 * n / m if m else float("nan")
        rows.append(dict(case=SCENES[key]["label"], TP=tp, FP=fp, FN=fn, TN=tn,
                         precision=d(tp, tp + fp), recall=d(tp, tp + fn),
                         f1=d(2 * tp, 2 * tp + fp + fn), iou=d(tp, tp + fp + fn)))
        agree = np.full(ref.shape, 1); agree[~valid] = 0
        agree[ref & pred & valid] = 2; agree[~ref & pred & valid] = 3; agree[ref & ~pred & valid] = 4
        for j, (img, t) in enumerate([(~ref, "Reference mask"), (~pred, "Predicted mask"), (agree, "Spatial agreement")]):
            ax = axs[i, j]
            ax.imshow(img, cmap="gray" if j < 2 else cmap, interpolation="nearest",
                      **({} if j < 2 else dict(vmin=0, vmax=4)))
            clean(ax); scalebar(ax, tr, ref.shape); panel_label(ax, "abc"[j])
            if i == 0: ax.set_title(t, fontsize=8)
            if j == 0: ax.set_ylabel(SCENES[key]["label"])
        axs[i, 2].legend(handles=[Patch(fc=c, ec="k", lw=0.4, label=n) for c, n in
                         (("#2CA02C", "TP"), ("#D62728", "FP"), ("#1F77B4", "FN"), ("white", "TN"))],
                         loc="lower right", ncol=4, fontsize=6, frameon=True, handlelength=1)
    print("Fig. 5: validación")
    export(fig, "fig5_validation")
    with open(OUT / "validation_metrics.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows:
        print(f"  {r['case']}: Precision {r['precision']:.1f}%  Recall {r['recall']:.1f}%  "
              f"F1 {r['f1']:.1f}%  IoU {r['iou']:.1f}%")

def fig_intermediate(key, prep, mask):
    """Cinco paneles: RGB, anomalía espectral, histéresis, filtrado morfológico y máscara final."""
    import config
    from skimage.filters import apply_hysteresis_threshold
    from segmentation import _segment
    sc = prep["scene"]; tr = sc["profile"]["transform"]
    zz = np.where(prep["contrast"] > 0, prep["z"], 0)
    hyst = apply_hysteresis_threshold(zz, config.Z_LOW, config.Z_HIGH) & prep["water"]
    morph = _segment(prep["z"], prep["contrast"], prep["water"])
    zshow = np.clip(prep["z"], 0, np.percentile(prep["z"][prep["water"]], 99.9))
    panels = [(sc["rgb_norm"], None, "Original RGB"),
              (zshow, "gray_r", "Spectral anomaly (z)"), (hyst, "gray_r", "Hysteresis thresholding"),
              (morph, "gray_r", "Morphological filtering"), (mask, "gray_r", "Final candidate slick mask")]
    h, w = mask.shape
    fw = WIDTH_MM * MM
    fig = plt.figure(figsize=(fw, fw * (h / w) * 2 / 3 + 0.4), constrained_layout=True)
    gs = GridSpec(2, 6, figure=fig)
    slots = [gs[0, 0:2], gs[0, 2:4], gs[0, 4:6], gs[1, 1:3], gs[1, 3:5]]   # 3 arriba, 2 centrados abajo
    for slot, (img, cm, t), l in zip(slots, panels, "abcde"):
        ax = fig.add_subplot(slot)
        ax.imshow(img, cmap=cm, interpolation="nearest")
        clean(ax); panel_label(ax, l); ax.set_title(t, fontsize=8); scalebar(ax, tr, mask.shape)
    print(f"Resultados intermedios: {SCENES[key]['label']}")
    export(fig, f"fig_intermediate_{key}")

# ----------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Genera las figuras del artículo.")
    ap.add_argument("--only", nargs="+", choices=["fig3", "fig4", "fig5", "fig6", "inter"],
                    help="generar solo estas figuras")
    a = ap.parse_args()
    want = set(a.only) if a.only else {"fig3", "fig4", "fig5", "fig6", "inter"}
    OUT.mkdir(parents=True, exist_ok=True)

    preps, masks, ths, results = {}, {}, {}, {}
    for key, info in SCENES.items():
        print(f"Procesando {info['label']} ({info['folder']}) ...")
        preps[key] = prepare(info["folder"])
        masks[key], ths[key], results[key] = run(preps[key])
        r = results[key]
        print(f"  área {r['area_m2']:,.2f} m² | volumen {r['vol_min_m3']:.2f}-{r['vol_max_m3']:.2f} m³ "
              f"({r['vol_min_bbl']:.2f}-{r['vol_max_bbl']:.2f} barriles)")
    with open(OUT / "scene_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["scene", "date", "pixel_area_m2", "detected_px", "area_m2", "area_km2",
                    "vol_min_m3", "vol_max_m3", "vol_min_bbl", "vol_max_bbl"])
        for key, info in SCENES.items():
            r = results[key]
            w.writerow([info["label"], info["date"], f"{preps[key]['scene']['pixel_area_m2']:.2f}",
                        int(masks[key].sum()), f"{r['area_m2']:.2f}", f"{r['area_m2'] / 1e6:.4f}",
                        f"{r['vol_min_m3']:.2f}", f"{r['vol_max_m3']:.2f}",
                        f"{r['vol_min_bbl']:.2f}", f"{r['vol_max_bbl']:.2f}"])

    for key, info in SCENES.items():
        fig_id = "fig3" if key == "persian_gulf" else "fig4"
        if fig_id in want:
            make_case_figures(key, info, preps[key], masks[key], ths[key], results[key])
    if "fig6" in want:
        print("Análisis de sensibilidad (34 ejecuciones) ...")
        fig6(sensitivity(preps))
    refs_ok = all((REFERENCES / f"{k}.tif").exists() for k in SCENES)
    if "fig5" in want:
        if refs_ok:
            fig5(preps, masks)
        else:
            print(f"Fig. 5 omitida: faltan referencias en {REFERENCES} (persian_gulf.tif, zakynthos.tif).")
    if "inter" in want and (not refs_ok or a.only):
        for key in SCENES:
            fig_intermediate(key, preps[key], masks[key])
    print(f"\nListo. Todo en: {OUT}")

if __name__ == "__main__":
    main()