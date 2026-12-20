# oil-spill-estimator

Estimate the area of an oil spill and its volume range from Sentinel-2 L2A imagery.

The program detects bright slicks on open water using a robust spectral anomaly (median/MAD background and Mahalanobis distance), segments them with hysteresis thresholding, classifies them into low / medium / high relative thickness from the spectral contrast, and converts area and thickness ranges into a minimum and maximum volume.

## Repository structure

```
oil-spill-estimator/
├── README.md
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
pip install -r requirements.txt
```

## Usage

Put the ten Sentinel-2 L2A bands (`.tiff`) of a scene in `data/<scene>/` and set `SCENE` in `code/config.py`.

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

## Parameters

Each spill has a different date, time and weather, so the parameters in `code/config.py` (`K_SWIR`, `K_SHALLOW`, `BUFFER_PX`, `Z_HIGH`, `Z_LOW`, ...) should be adjusted for every scene. Comments in the file indicate which way to move each one.

The thickness ranges per class (Bonn Agreement) are an assumption, not a measurement: thickness is estimated from the spectral response and is not measured directly.
