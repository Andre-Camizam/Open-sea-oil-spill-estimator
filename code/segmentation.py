"""Hysteresis segmentation, morphology and coastal-artifact filter."""
import cv2
import numpy as np
from skimage.filters import apply_hysteresis_threshold
from skimage.measure import label, regionprops
from skimage.morphology import disk, remove_small_holes, remove_small_objects, binary_closing, binary_opening

import config


def _segment(z, contrast, water):
    """Hysteresis (strong seed + weak extension) on pixels brighter than the water."""
    zz = np.where(contrast > 0, z, 0)
    m = apply_hysteresis_threshold(zz, config.Z_LOW, config.Z_HIGH) & water
    m = binary_opening(binary_closing(m, disk(config.CLOSING_PX)), disk(2))
    m = remove_small_objects(m, config.MIN_AREA_PX)
    m = remove_small_holes(binary_closing(m, disk(config.CLOSING_PX)), config.MAX_HOLE_PX)

    lab = label(m, connectivity=2)
    for r in regionprops(lab):                 # remove straight stripes (image seams)
        h = r.bbox[2] - r.bbox[0]; w = r.bbox[3] - r.bbox[1]
        if max(h, w) / (min(h, w) + 1) > config.MAX_ASPECT:
            m[lab == r.label] = False
    return m & water


def _remove_coastal_artifacts(mask, non_water, coast_fraction=0.3):
    """Remove THIN components ATTACHED to the coast. A real slick, even if it touches
    the island, is wide; the artifact is a thin ribbon."""
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * config.COAST_DIST_PX + 1,) * 2)
    near = cv2.dilate(non_water.astype(np.uint8), k) > 0
    dt = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 3)
    lab = label(mask, connectivity=2)
    out = mask.copy()
    for r in regionprops(lab):
        sl = r.slice
        comp = lab[sl] == r.label
        if (near[sl] & comp).sum() / comp.sum() > coast_fraction and 2 * dt[sl][comp].max() < config.MIN_WIDTH_PX:
            out[sl][comp] = False
    return out


def detect_oil(z, contrast, water, non_water):
    """Return the boolean mask of the detected oil."""
    m = _segment(z, contrast, water)
    m = _remove_coastal_artifacts(m, non_water)
    assert m.any(), 'No slick detected: check the water mask and lower Z_HIGH / Z_LOW.'
    return m
