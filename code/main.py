"""Estimate the area and the volume range of an oil spill from Sentinel-2 imagery.

Usage:
    python code/main.py                     # uses the scene defined in config.py
    python code/main.py "data/my_scene"     # another folder with the .tiff bands
    python code/main.py --show              # also display both figures in one window
"""
import argparse
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", category=FutureWarning)

import config
from io_bands import load_scene
from water_mask import non_water_mask
from anomaly import spectral_anomaly
from segmentation import detect_oil
from thickness import classify_thickness, pixel_thickness, estimate_area_volume
from outputs import (figure_oil, figure_thickness, show_figures, save_mask,
                     save_summary, save_thickness, results_text)


def main():
    ap = argparse.ArgumentParser(description='Oil spill area and volume range from Sentinel-2.')
    ap.add_argument('folder', nargs='?', default=None, help='folder with the .tiff bands (default: the one in config.py)')
    ap.add_argument('--show', action='store_true', help='display the figures on screen in addition to saving them')
    args = ap.parse_args()

    folder = Path(args.folder) if args.folder else config.DATA_DIR
    output = config.ROOT / 'results' / folder.name
    output.mkdir(parents=True, exist_ok=True)

    scene = load_scene(folder)
    non_water = non_water_mask(scene['cube'], scene['valid'])
    water = ~non_water
    z, contrast = spectral_anomaly(scene['cube'], water)
    mask = detect_oil(z, contrast, water, non_water)

    classes = classify_thickness(mask, contrast)
    res = estimate_area_volume(mask, classes, scene['pixel_area_m2'])

    thickness_um = pixel_thickness(mask, classes)
    info = results_text(res)
    save_mask(mask, scene['profile'], output / 'oil_mask.tif')
    save_thickness(thickness_um, scene['profile'], output / 'thickness_um.tif')
    figure_oil(scene['rgb_norm'], mask, output / 'detected_oil.png', info)
    figure_thickness(mask, thickness_um, output / 'thickness_per_pixel.png', info)
    save_summary(res, int(mask.sum()), scene['pixel_area_m2'], folder.name, output)

    print(f"Estimated area: {res['area_m2']:,.2f} m²")
    print('\nEstimated volume by range')
    print(f"Minimum: {res['vol_min_m3']:.2f} m³  |  {res['vol_min_bbl']:.2f} barrels")
    print(f"Maximum: {res['vol_max_m3']:.2f} m³  |  {res['vol_max_bbl']:.2f} barrels")

    if args.show:
        show_figures(scene['rgb_norm'], mask, thickness_um, info)   # one window with both figures


if __name__ == '__main__':
    main()
