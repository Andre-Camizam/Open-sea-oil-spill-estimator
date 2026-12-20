"""Reading and validation of the Sentinel-2 bands."""
import glob
import os
import logging
import numpy as np
import rasterio

import config

logging.getLogger('rasterio._env').setLevel(logging.ERROR)


def _identify_band(name):
    if 'B8A' in name:
        return 'B8A'
    for b in config.CUBE_BANDS:
        if b != 'B8A' and b in name:
            return b
    return None


def find_bands(folder):
    """Return {'B02': path, ...} from the .tiff files in the folder."""
    bands = {}
    for file in glob.glob(str(folder) + '/*.tiff'):
        b = _identify_band(os.path.basename(file))
        if b:
            bands[b] = file
    missing = [b for b in config.CUBE_BANDS if b not in bands]
    assert not missing, f'Missing bands in {folder}: {missing}'
    return bands


def _read_band(path):
    with rasterio.open(path) as src:
        return src.read(1).astype(np.float32), src.profile, src.transform, src.crs


def load_scene(folder):
    """Read the bands, check alignment and return the spectral cube and metadata."""
    bands = find_bands(folder)
    data = {b: _read_band(bands[b]) for b in config.CUBE_BANDS}
    _, profile, transform, crs = data['B02']

    assert len({d[0].shape for d in data.values()}) == 1, 'Bands do not have the same size'
    assert all(d[3] == crs and d[2].almost_equals(transform) for d in data.values()), 'Bands are not aligned'
    assert crs.is_projected, f'CRS is not projected ({crs}): reproject to UTM before computing areas'

    # Real pixel area from the transform (pixels may not be square)
    pixel_area_m2 = abs(transform.a * transform.e)

    cube = np.dstack([data[b][0] for b in config.CUBE_BANDS]).astype(np.float32)
    valid = np.all(np.isfinite(cube), axis=2) & np.all(cube > 0, axis=2)

    rgb = np.dstack([data['B04'][0], data['B03'][0], data['B02'][0]])
    p2, p98 = np.percentile(rgb, 2), np.percentile(rgb, 98)
    rgb_norm = np.clip((rgb - p2) / (p98 - p2 + 1e-6), 0, 1)

    return {'cube': cube, 'valid': valid, 'rgb_norm': rgb_norm,
            'profile': profile, 'pixel_area_m2': pixel_area_m2}
