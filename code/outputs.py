"""Figures and export of results."""
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import rasterio


def results_text(res):
    """One-line summary of area and volume, printed under the figures."""
    return (f"Area: {res['area_m2'] / 1e6:,.4f} km²  |  "
            f"Volume: {res['vol_min_m3']:,.2f} - {res['vol_max_m3']:,.2f} m³  "
            f"({res['vol_min_bbl']:,.2f} - {res['vol_max_bbl']:,.2f} barrels)")


def _draw_oil(ax, rgb_norm, mask, info=None):
    overlay = rgb_norm.copy()
    overlay[mask] = 0.4 * overlay[mask] + 0.6 * np.array([1, 0, 0])
    ax.imshow(overlay)
    ax.set_title('Detected oil')
    ax.axis('off')
    if info:
        ax.text(0.5, -0.01, info, transform=ax.transAxes, ha='center', va='top', fontsize=10)


def _draw_thickness(fig, ax, mask, thickness_um, info=None):
    im = ax.imshow(np.where(mask, thickness_um, np.nan), cmap='inferno')
    fig.colorbar(im, ax=ax, label='Estimated thickness (µm)')
    ax.set_title('Estimated thickness per pixel')
    ax.axis('off')
    if info:
        ax.text(0.5, -0.01, info, transform=ax.transAxes, ha='center', va='top', fontsize=10)


def figure_oil(rgb_norm, mask, path, info=None):
    fig, ax = plt.subplots(figsize=(12, 7))
    _draw_oil(ax, rgb_norm, mask, info)
    fig.savefig(path, dpi=200, bbox_inches='tight')
    plt.close(fig)


def figure_thickness(mask, thickness_um, path, info=None):
    fig, ax = plt.subplots(figsize=(12, 7))
    _draw_thickness(fig, ax, mask, thickness_um, info)
    fig.savefig(path, dpi=200, bbox_inches='tight')
    plt.close(fig)


def show_figures(rgb_norm, mask, thickness_um, info=None):
    """Open a single window with both figures side by side."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(18, 7))
    _draw_oil(a1, rgb_norm, mask, info)
    _draw_thickness(fig, a2, mask, thickness_um, info)
    fig.tight_layout()
    plt.show()


def save_summary(res, n_pixels, pixel_area_m2, scene_name, folder):
    """Write the numerical results next to the figures: results_summary.txt and .csv."""
    folder = Path(folder)
    lines = [
        f"Scene: {scene_name}",
        f"Pixel area: {pixel_area_m2:,.2f} m²",
        f"Detected pixels: {n_pixels:,}",
        f"Estimated area: {res['area_m2']:,.2f} m²  ({res['area_m2'] / 1e6:,.4f} km²)",
        "",
        "Estimated volume by range",
        f"Minimum: {res['vol_min_m3']:.2f} m³  |  {res['vol_min_bbl']:.2f} barrels",
        f"Maximum: {res['vol_max_m3']:.2f} m³  |  {res['vol_max_bbl']:.2f} barrels",
    ]
    (folder / 'results_summary.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    with open(folder / 'results_summary.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['scene', 'pixel_area_m2', 'detected_pixels', 'area_m2', 'area_km2',
                    'vol_min_m3', 'vol_max_m3', 'vol_min_bbl', 'vol_max_bbl'])
        w.writerow([scene_name, f'{pixel_area_m2:.4f}', n_pixels, f"{res['area_m2']:.2f}",
                    f"{res['area_m2'] / 1e6:.6f}", f"{res['vol_min_m3']:.4f}", f"{res['vol_max_m3']:.4f}",
                    f"{res['vol_min_bbl']:.4f}", f"{res['vol_max_bbl']:.4f}"])


def save_thickness(thickness_um, profile, path):
    """Per-pixel thickness in µm as a georeferenced float32 GeoTIFF (0 = no oil)."""
    p = profile.copy()
    for k in ('blockxsize', 'blockysize', 'tiled'):
        p.pop(k, None)
    p.update(dtype='float32', count=1, nodata=0, compress='lzw')
    with rasterio.open(path, 'w', **p) as dst:
        dst.write(thickness_um.astype(np.float32), 1)


def save_mask(mask, profile, path):
    """Georeferenced mask (same CRS and transform as the bands): opens in QGIS."""
    p = profile.copy()
    for k in ('blockxsize', 'blockysize', 'tiled'):
        p.pop(k, None)
    p.update(dtype='uint8', count=1, nodata=0, compress='lzw')
    with rasterio.open(path, 'w', **p) as dst:
        dst.write((mask * 255).astype(np.uint8), 1)
