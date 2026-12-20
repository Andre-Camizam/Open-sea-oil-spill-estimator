"""Figures and export of results."""
import matplotlib.pyplot as plt
import numpy as np
import rasterio


def _draw_oil(ax, rgb_norm, mask):
    overlay = rgb_norm.copy()
    overlay[mask] = 0.4 * overlay[mask] + 0.6 * np.array([1, 0, 0])
    ax.imshow(overlay)
    ax.set_title('Detected oil')
    ax.axis('off')


def _draw_thickness(fig, ax, mask, thickness_um):
    im = ax.imshow(np.where(mask, thickness_um, np.nan), cmap='inferno')
    fig.colorbar(im, ax=ax, label='Estimated thickness (µm)')
    ax.set_title('Estimated thickness per pixel')
    ax.axis('off')


def figure_oil(rgb_norm, mask, path):
    fig, ax = plt.subplots(figsize=(12, 7))
    _draw_oil(ax, rgb_norm, mask)
    fig.savefig(path, dpi=200, bbox_inches='tight')
    plt.close(fig)


def figure_thickness(mask, thickness_um, path):
    fig, ax = plt.subplots(figsize=(12, 7))
    _draw_thickness(fig, ax, mask, thickness_um)
    fig.savefig(path, dpi=200, bbox_inches='tight')
    plt.close(fig)


def show_figures(rgb_norm, mask, thickness_um):
    """Open a single window with both figures side by side."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(18, 7))
    _draw_oil(a1, rgb_norm, mask)
    _draw_thickness(fig, a2, mask, thickness_um)
    fig.tight_layout()
    plt.show()


def save_mask(mask, profile, path):
    """Georeferenced mask (same CRS and transform as the bands): opens in QGIS."""
    p = profile.copy()
    for k in ('blockxsize', 'blockysize', 'tiled'):
        p.pop(k, None)
    p.update(dtype='uint8', count=1, nodata=0, compress='lzw')
    with rasterio.open(path, 'w', **p) as dst:
        dst.write((mask * 255).astype(np.uint8), 1)
