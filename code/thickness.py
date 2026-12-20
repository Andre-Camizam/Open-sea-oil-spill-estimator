"""Relative thickness classes, per-pixel thickness, area and volume."""
import numpy as np

import config

_UM = 1e-6


def classify_thickness(mask, contrast):
    """Split the slick into low / medium / high classes using the spectral contrast."""
    index = np.abs(contrast)
    vals = index[mask]
    if config.THRESHOLD_MODE == 'percentile':
        t_medium, t_high = np.percentile(vals, [config.P_MEDIUM, config.P_HIGH])
    else:
        t_medium, t_high = config.FIXED_THRESHOLD_MEDIUM, config.FIXED_THRESHOLD_HIGH
    return {
        'index': index, 'vals': vals, 't_medium': t_medium, 't_high': t_high,
        'low':    mask & (index <  t_medium),
        'medium': mask & (index >= t_medium) & (index < t_high),
        'high':   mask & (index >= t_high),
    }


def pixel_thickness(mask, classes):
    """Continuous thickness (µm): logarithmic interpolation between class limits."""
    vals = classes['vals']
    anchor_c = np.array([min(float(vals.min()), classes['t_medium'] * 0.5), classes['t_medium'], classes['t_high'],
                         max(float(vals.max()), classes['t_high'] + 0.01)])
    anchor_t = np.array([config.THICKNESS_LOW_UM[0], config.THICKNESS_LOW_UM[1],
                         config.THICKNESS_MEDIUM_UM[1], config.THICKNESS_HIGH_UM[1]])
    out = np.zeros(mask.shape, np.float32)
    out[mask] = 10 ** np.interp(classes['index'][mask], anchor_c, np.log10(anchor_t))
    return out


def estimate_area_volume(mask, classes, pixel_area_m2):
    """Area (m²) and minimum / maximum volume (m³ and barrels)."""
    area_m2 = int(mask.sum()) * pixel_area_m2
    a = {k: int(classes[k].sum()) * pixel_area_m2 for k in ('low', 'medium', 'high')}
    thick = {'low': config.THICKNESS_LOW_UM, 'medium': config.THICKNESS_MEDIUM_UM, 'high': config.THICKNESS_HIGH_UM}
    vmin = sum(a[k] * thick[k][0] * _UM for k in a)
    vmax = sum(a[k] * thick[k][1] * _UM for k in a)
    return {'area_m2': area_m2, 'vol_min_m3': vmin, 'vol_max_m3': vmax,
            'vol_min_bbl': vmin * config.M3_TO_BARREL, 'vol_max_bbl': vmax * config.M3_TO_BARREL}
