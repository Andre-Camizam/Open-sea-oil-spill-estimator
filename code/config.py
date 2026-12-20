"""General configuration. Each spill has a different date, time and weather:
adjust these parameters for every scene."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent   # repository root

# --- scene ---
SCENE      = '29.2167, 50.2667_060526'    # folder name inside data/
DATA_DIR   = ROOT / 'data' / SCENE        # Sentinel-2 L2A bands (.tiff)
OUTPUT_DIR = ROOT / 'results' / SCENE     # georeferenced mask and figures

# --- bands (order of the spectral cube) ---
CUBE_BANDS = ['B02', 'B03', 'B04', 'B05', 'B06', 'B07', 'B08', 'B8A', 'B11', 'B12']
IDX = {b: i for i, b in enumerate(CUBE_BANDS)}
EPS = 1e-6

# --- land / shallow-water mask ---
K_SWIR    = 3.5   # If it eats the slick -> increase (steps of 0.1)
K_SHALLOW = 1.8   # If it excludes water it should not -> increase (steps of 0.1)
BUFFER_PX = 17    # If it eats the slick next to the island -> decrease (steps of 1)

# --- segmentation ---
Z_HIGH        = 8.0   # Wave false positives -> increase (steps of 0.5)
Z_LOW         = 2.5   # Incomplete slick -> decrease (steps of 0.1)
MIN_AREA_PX   = 150   # smaller slicks are discarded
CLOSING_PX    = 10    # closes cracks inside the slick. Holes -> increase
MAX_HOLE_PX   = 5000  # interior holes smaller than this are filled
MAX_ASPECT    = 15    # removes straight stripes (image seams)

# --- coastal artifacts (thin rings around islands) ---
MIN_WIDTH_PX  = 40    # If it deletes a real slick -> decrease
COAST_DIST_PX = 12    # Removes slicks near the coast according to MIN_WIDTH_PX

# --- thickness ---
THRESHOLD_MODE = 'percentile'   # 'percentile' (relative to this slick) | 'fixed'
P_MEDIUM, P_HIGH = 30, 75       # contrast percentiles separating low | medium | high
FIXED_THRESHOLD_MEDIUM, FIXED_THRESHOLD_HIGH = 0.10, 0.30

# Thickness per class in µm (Bonn Agreement). Change only if a source or measurement justifies it
THICKNESS_LOW_UM    = (0.04, 0.3)   # sheen: very thin film
THICKNESS_MEDIUM_UM = (0.3, 5)      # rainbow
THICKNESS_HIGH_UM   = (5, 50)       # metallic

M3_TO_BARREL = 6.28981
