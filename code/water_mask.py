"""Land, vegetation and shallow-water mask."""
import cv2
import numpy as np
from skimage.morphology import remove_small_objects

import config


def non_water_mask(cube, valid, min_area=300):
    """True = land, vegetation, shallow water or no data (excluded from the search)."""
    b03, b04, b08, b11 = (cube[..., config.IDX[k]] for k in ('B03', 'B04', 'B08', 'B11'))

    ndvi = (b08 - b04) / (b08 + b04 + config.EPS)
    land = (b11 > config.K_SWIR * np.median(b11[valid])) | (ndvi > 0.2)

    ratio = b03 / (b04 + config.EPS)              # shallow water: green >> red
    shallow = (ratio > config.K_SHALLOW * np.median(ratio[valid])) & (b03 > np.percentile(b03[valid], 90))

    m = remove_small_objects(land | shallow, min_area)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * config.BUFFER_PX + 1,) * 2)
    return (cv2.dilate(m.astype(np.uint8), k) > 0) | ~valid
