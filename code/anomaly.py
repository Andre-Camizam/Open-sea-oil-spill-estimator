"""Robust background and spectral anomaly (robust Mahalanobis distance)."""
import cv2
import numpy as np

from config import EPS


def _masked_blur(x, w, sigma):
    """Gaussian blur that only averages pixels with w=1 (non-anomalous water)."""
    den = cv2.GaussianBlur(w, (0, 0), sigma)
    out = np.empty_like(x)
    for c in range(x.shape[2]):
        out[..., c] = cv2.GaussianBlur(x[..., c] * w, (0, 0), sigma) / np.maximum(den, 1e-3)
    out[den < 0.02] = np.nan
    return out


def _mahalanobis(R, w, shrink=0.05):
    C = R.shape[2]
    X = R[w > 0.5]
    mu = np.median(X, axis=0)
    cov = np.cov((X - mu).T)
    cov += shrink * np.trace(cov) / C * np.eye(C)
    inv = np.linalg.inv(cov)
    D = R - mu
    d2 = np.einsum('hwc,cd,hwd->hw', D, inv, D)
    return np.sqrt(np.maximum(d2, 0))


def spectral_anomaly(cube, water, background_sigma=60, scale=4, iterations=3):
    """
    z        : strength of the anomaly with respect to the neighbouring water (robust, median/MAD)
    contrast : mean log(reflectance/background) in the visible bands (>0 = brighter than water)
    """
    H, W, C = cube.shape
    L = np.log(cube + EPS)
    h, w_ = H // scale, W // scale
    Ld = np.dstack([cv2.resize(L[..., c], (w_, h), interpolation=cv2.INTER_AREA) for c in range(C)])
    water_d = cv2.resize(water.astype(np.float32), (w_, h), interpolation=cv2.INTER_AREA) > 0.99
    w = water_d.astype(np.float32)

    for _ in range(iterations):          # the background is re-estimated WITHOUT the anomalies
        bg = _masked_blur(Ld, w, background_sigma / scale)
        bg = np.where(np.isnan(bg), np.nanmedian(Ld[water_d], axis=0), bg)
        d = _mahalanobis(Ld - bg, w)
        med = np.median(d[water_d]); mad = np.median(np.abs(d[water_d] - med)) * 1.4826
        z = (d - med) / (mad + EPS)
        w = (water_d & (z < 3)).astype(np.float32)

    bg_full = np.dstack([cv2.resize(bg[..., c], (W, H), interpolation=cv2.INTER_LINEAR) for c in range(C)])
    R = L - bg_full                                       # log(reflectance / background)

    Xw = R[water]
    mu = np.median(Xw, axis=0)
    cov = np.cov((Xw[::7] - mu).T); cov += 0.05 * np.trace(cov) / C * np.eye(C)
    inv = np.linalg.inv(cov)
    D = R - mu
    d = np.sqrt(np.maximum(np.einsum('hwc,cd,hwd->hw', D, inv, D), 0))
    med = np.median(d[water]); mad = np.median(np.abs(d[water] - med)) * 1.4826
    z = (d - med) / (mad + EPS)
    z[~water] = 0

    contrast = R[..., :3].mean(axis=2)                    # B02, B03, B04
    return z.astype(np.float32), contrast.astype(np.float32)
