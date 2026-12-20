# Open-sea-oil-spill-estimator

Estimate the area of an open-sea oil spill and its volume range from Sentinel-2 L2A imagery.

The program detects bright slicks on open water using a robust spectral anomaly (median/MAD background and Mahalanobis distance), segments them with hysteresis thresholding, classifies them into low / medium / high relative thickness from the spectral contrast, and converts area and thickness ranges into a minimum and maximum volume.

## Repository structure

```
Open-sea-oil-spill-estimator/
├── README.md
├── LICENSE
├── requirements.txt
├── data/
│   └── <scene>/             # .tiff bands: B02 B03 B04 B05 B06 B07 B08 B8A B11 B12
├── results/
│   └── <scene>/             # oil_mask.tif, detected_oil.png, thickness_per_pixel.png
└── code/
    ├── main.py              # main program: calls the other modules
    ├── config.py            # parameters (thresholds, thicknesses, scene folder)
    ├── io_bands.py          # band reading and validation
    ├── water_mask.py        # land / shallow-water mask
    ├── anomaly.py           # robust background and spectral anomaly
    ├── segmentation.py      # hysteresis, morphology, coastal filter
    ├── thickness.py         # thickness classes, area and volume
    └── outputs.py           # figures and GeoTIFF export
```

## Installation

Tested with Python 3.11.

```bash
git clone https://github.com/Andre-Camizam/Open-sea-oil-spill-estimator.git
cd Open-sea-oil-spill-estimator
pip install -r requirements.txt
```

## Data

The example scene is not stored in this repository because of its size. Download it from Zenodo: **[DOI to be added]**, and extract it into `data/` so that the ten bands of a scene are in `data/<scene>/`.

Each scene needs the ten Sentinel-2 L2A bands as `.tiff` files (B02, B03, B04, B05, B06, B07, B08, B8A, B11, B12) with the same size, CRS and transform.

## Usage

Put the bands of a scene in `data/<scene>/` and set `SCENE` in `code/config.py`.

```bash
python code/main.py                   # scene defined in config.py
python code/main.py "data/my_scene"   # another folder of bands
python code/main.py --show            # also display both figures in one window
```

Console output:

```
Estimated area: ... m²

Estimated volume by range
Minimum: ... m³  |  ... barrels
Maximum: ... m³  |  ... barrels
```

Files saved in `results/<scene>/`: `oil_mask.tif` (georeferenced mask, opens in QGIS), `detected_oil.png` and `thickness_per_pixel.png`.

## Example

Scene: Kharg Island (Persian Gulf), Sentinel-2 L2A, 6 May 2026 (`29.2167, 50.2667`), with the default parameters in `code/config.py`:

```
Estimated area: 57,657,539.41 m²

Estimated volume by range
Minimum: 80.55 m³  |  506.63 barrels
Maximum: 855.65 m³  |  5381.84 barrels
```

## Parameters

Each spill has a different date, time and weather, so the parameters in `code/config.py` (`K_SWIR`, `K_SHALLOW`, `BUFFER_PX`, `Z_HIGH`, `Z_LOW`, ...) should be adjusted for every scene. Comments in the file indicate which way to move each one.

The thickness ranges per class (Bonn Agreement) are an assumption, not a measurement: thickness is estimated from the spectral response and is not measured directly.
