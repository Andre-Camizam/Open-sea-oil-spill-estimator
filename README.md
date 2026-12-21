#  Open-sea Oil Spill Estimator

<p align="center">
  <b>Oil slick delineation and scenario-based volume estimation from Sentinel-2 L2A imagery</b>
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-green.svg"></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-blue.svg">
  <img alt="Sentinel-2" src="https://img.shields.io/badge/data-Sentinel--2-2b6cb0.svg">
</p>

---

## Overview

**Open-sea Oil Spill Estimator** is a command-line Python application designed to delineate candidate oil slicks over open water using Sentinel-2 Level-2A (L2A) multispectral imagery and estimate their surface area and scenario-based volume ranges.

The software combines multispectral anomaly detection, adaptive background estimation, hysteresis thresholding and morphological filtering to identify candidate oil slicks.

It separates two processing decisions:

1. **Slick delineation:** determining which pixels belong to a candidate oil slick.
2. **Thickness assignment:** assigning assumed oil film thickness intervals to the segmented pixels using relative spectral contrast and categories based on the Bonn Agreement Oil Appearance Code (BAOAC).

This separation allows users to modify segmentation parameters and thickness assumptions independently and evaluate their influence on the resulting estimates.

> [!IMPORTANT]
> Volume estimates are scenarios based on assumed film thickness intervals, not direct measurements of oil volume. Neither the candidate slick delineation nor the thickness classification has been independently validated against reference measurements. The results should therefore be interpreted as exploratory estimates rather than quantitative measurements of an actual spill. See [Limitations](#limitations).

## Example results

The following example illustrates the processing results obtained for the Zakynthos scene (7 August 2017).

<p align="center">
  <img src="results/37.60,%2020.85_070817/detected_oil.png" width="49%" alt="Candidate oil slick delineation near Zakynthos">
  <img src="results/37.60,%2020.85_070817/thickness_per_pixel.png" width="49%" alt="Modelled oil film thickness distribution near Zakynthos">
</p>

<p align="center">
  <i>Zakynthos, Greece, 7 August 2017. Candidate slick delineation (left) and modelled thickness distribution (right).</i>
</p>

The software generates georeferenced outputs and quantitative estimates that can be further examined using GIS software and other remote-sensing tools.

## Features

- Processing of ten Sentinel-2 L2A spectral bands.
- Automatic validation of band dimensions, spatial alignment and coordinate reference systems.
- Exclusion of land and shallow-water areas.
- Adaptive spectral background estimation.
- Multispectral anomaly detection using regularised Mahalanobis distance.
- Candidate slick segmentation using hysteresis thresholding.
- Morphological filtering and removal of coastal artifacts.
- Relative thickness classification using spectral contrast.
- Scenario-based volume estimation using assumed BAOAC thickness intervals.
- Generation of georeferenced GeoTIFF products.
- Export of numerical results in CSV and TXT formats.
- Configurable processing parameters.
- Reproducibility scripts for the figures and sensitivity analysis presented in the accompanying article.

## How it works

The processing workflow consists of the following stages:

1. **Input validation:** loads the ten Sentinel-2 bands and verifies their spatial compatibility.
2. **Water masking:** identifies and excludes land and shallow-water regions.
3. **Spectral anomaly detection:** estimates the local spectral background and calculates a robust Mahalanobis-distance anomaly score.
4. **Slick segmentation:** applies hysteresis thresholding and morphological operations to delineate candidate oil slicks.
5. **Thickness classification:** divides the detected pixels into low, medium and high relative thickness classes using visible-band spectral contrast.
6. **Area and volume estimation:** calculates the segmented area and minimum and maximum volume scenarios from the assumed thickness intervals.
7. **Output generation:** saves georeferenced masks, thickness maps, figures and numerical summaries.

The complete methodology is described in the accompanying SoftwareX article.

## Installation

### Requirements

- Python 3.11 or later.
- Windows (development and testing environment).
- NumPy.
- Matplotlib.
- OpenCV.
- Rasterio.
- scikit-image.

### 1. Clone the repository

```bash
git clone https://github.com/Andre-Camizam/Open-sea-oil-spill-estimator.git

cd Open-sea-oil-spill-estimator
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows:**

```bash
.venv\Scripts\activate
```

**Linux/macOS:**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Input data

The software requires Sentinel-2 Level-2A imagery containing the following ten spectral bands in GeoTIFF (`.tiff`) format:

| Band | Spectral region |
|---|---|
| B02 | Blue |
| B03 | Green |
| B04 | Red |
| B05 | Vegetation Red Edge 1 |
| B06 | Vegetation Red Edge 2 |
| B07 | Vegetation Red Edge 3 |
| B08 | Near Infrared (NIR) |
| B8A | Narrow Near Infrared |
| B11 | Shortwave Infrared 1 (SWIR 1) |
| B12 | Shortwave Infrared 2 (SWIR 2) |

### Data preparation

Sentinel-2 imagery can be obtained from the [Copernicus Browser](https://browser.dataspace.copernicus.eu/).

The downloaded bands must meet the following conditions:

- Each band must be provided as an individual GeoTIFF file.
- The band identifier (e.g., B02) must appear in the filename.
- All ten bands must have identical dimensions and spatial extents.
- All bands must share the same affine transformation.
- The coordinate reference system (CRS) must be projected, preferably using metric coordinates (e.g., UTM).
- All bands must be downloaded or resampled to a common spatial grid before processing.

The software automatically checks the spatial compatibility of the input bands. However, image acquisition, band selection and resampling must be performed externally.

The pixel area is obtained directly from the geospatial metadata of the input rasters.

### Scene organization

Each scene must be placed inside its own directory under `data/`.

The two case-study scenes used in the accompanying article are:

```text
data/
├── 29.2167, 50.2667_060526/
│   ├── Sentinel-2_L2A_B02.tiff
│   ├── Sentinel-2_L2A_B03.tiff
│   └── ...
│
└── 37.60, 20.85_070817/
    ├── Sentinel-2_L2A_B02.tiff
    ├── Sentinel-2_L2A_B03.tiff
    └── ...
```

The actual filenames may follow the naming convention provided by Copernicus Browser, provided that the corresponding band identifiers are included.

**Note:** The original Sentinel-2 band files are not tracked in this repository because of their storage requirements. Users must obtain the corresponding imagery and place it in the appropriate scene directories.

## Usage

Run all commands from the repository root.

### Process the default scene

```bash
python code/main.py
```

By default, the software processes the Zakynthos scene:

```text
37.60, 20.85_070817
```

The default scene can be changed in `code/config.py`.

### Process a specific scene

```bash
python code/main.py "data/<scene_folder>"
```

For example:

```bash
python code/main.py "data/29.2167, 50.2667_060526"
```

### Display the resulting figures

To process a scene and display the generated figures on screen:

```bash
python code/main.py "data/37.60, 20.85_070817" --show
```

The figures are saved automatically regardless of whether the `--show` option is used.

### Console output

After processing, the program reports:

- Estimated surface area.
- Minimum estimated volume.
- Maximum estimated volume.
- Volume values expressed in cubic metres and barrels.

## Output files

For each processed scene, the software creates an output directory under:

```text
results/<scene_folder>/
```

The generated files are:

| File | Description |
|---|---|
| `oil_mask.tif` | Georeferenced binary mask of the candidate oil slick. |
| `thickness_um.tif` | Georeferenced map of the assumed thickness per pixel, expressed in µm. |
| `detected_oil.png` | RGB composite showing the candidate slick delineation in red. |
| `thickness_per_pixel.png` | Spatial distribution of the assumed thickness on a logarithmic colour scale. |
| `results_summary.csv` | Numerical results in CSV format. |
| `results_summary.txt` | Human-readable summary of the processing results. |

The GeoTIFF products preserve the spatial reference and transformation of the input imagery and can be imported into GIS applications such as QGIS.

## Example results

The following table presents the baseline results obtained for the two case studies described in the accompanying article.

| Scene | Date | Pixel area (m²) | Candidate pixels | Area (km²) | Volume (m³) | Volume (bbl) |
|---|---|---:|---:|---:|---:|---:|
| Persian Gulf (Kharg Island) | 6 May 2026 | 608.29 | 94,787 | 57.6575 | 80.55–855.65 | 506.63–5,381.84 |
| Zakynthos (natural seepage) | 7 August 2017 | 81.09 | 10,291 | 0.8345 | 1.17–12.38 | 7.33–77.90 |

The volume ranges correspond to the assumed thickness intervals assigned to the detected pixels. They are not independently measured oil volumes or statistical confidence intervals.

## Configuration

The processing parameters are defined in:

[`code/config.py`](code/config.py)

Each parameter includes a comment describing its function and possible adjustment.

The main parameters are summarized below:

| Parameter | Default value | Function |
|---|---:|---|
| `K_SWIR` | 3.5 | SWIR-based land and shallow-water masking. |
| `K_SHALLOW` | 1.8 | Shallow-water exclusion criterion. |
| `BUFFER_PX` | 17 | Exclusion margin around non-water regions. |
| `Z_HIGH` | 8.0 | Upper hysteresis threshold. |
| `Z_LOW` | 2.5 | Lower hysteresis threshold. |
| `MIN_AREA_PX` | 150 | Minimum connected-component size. |
| `CLOSING_PX` | 10 | Morphological closing radius. |
| `MAX_HOLE_PX` | 5000 | Maximum hole size considered for filling. |
| `MAX_ASPECT` | 15 | Maximum aspect ratio used in stripe filtering. |
| `MIN_WIDTH_PX` | 40 | Minimum width criterion for coastal artifact filtering. |
| `COAST_DIST_PX` | 12 | Coastal proximity criterion. |
| `THRESHOLD_MODE` | `'percentile'` | Selects percentile-based or fixed thickness classification. |
| `P_MEDIUM` | 30 | Lower contrast percentile. |
| `P_HIGH` | 75 | Upper contrast percentile. |

### Thickness intervals

The assumed thickness intervals are defined in micrometres:

| Relative class | BAOAC appearance | Assumed thickness interval |
|---|---|---:|
| Low | Sheen | 0.04–0.30 µm |
| Medium | Rainbow | 0.30–5 µm |
| High | Metallic | 5–50 µm |

The default classification uses the 30th and 75th percentiles of the absolute visible-band contrast within the candidate slick mask.

Alternatively, fixed contrast thresholds can be selected by changing:

```python
THRESHOLD_MODE = 'fixed'
```

The thickness intervals should only be modified when supported by appropriate scientific references or measurements.

With the default percentile settings, the three classes occupy approximately 30%, 45% and 25% of the segmented area, respectively. Consequently, the resulting volume bounds depend strongly on the segmented area and the assumed thickness intervals.

## Reproducing the article figures

The repository includes a dedicated script to reproduce the figures and numerical tables presented in the accompanying SoftwareX article.

The script is located at:

```text
paper_figures/make_paper_figures.py
```

It requires the Sentinel-2 band files for both case studies to be available under `data/`.

### Generate all figures and tables

```bash
python paper_figures/make_paper_figures.py
```

### Generate selected figures

```bash
python paper_figures/make_paper_figures.py --only fig3 fig4
```

### Run the sensitivity analysis

```bash
python paper_figures/make_paper_figures.py --only fig6
```

The sensitivity analysis evaluates 34 parameter configurations across the two case-study scenes.

### Generated files

The outputs are written to:

```text
paper_figures/output/
```

The main generated products include:

| File | Description |
|---|---|
| `fig3_persian_gulf.png` | Persian Gulf case study. |
| `fig4_zakynthos.png` | Zakynthos case study. |
| `fig4_zakynthos_zoom.png` | Enlarged view of the Zakynthos scene. |
| `fig6_sensitivity.png` | Sensitivity analysis plots. |
| `scene_results.csv` | Numerical results for both case studies. |
| `sensitivity_results.csv` | Results of the parameter sensitivity analysis. |

Additional TIFF versions of the figures are also generated.

Figure 5 is generated only when the corresponding independent reference masks are available.

## Repository structure

```text
Open-sea-oil-spill-estimator/
│
├── code/
│   ├── main.py
│   ├── config.py
│   ├── io_bands.py
│   ├── water_mask.py
│   ├── anomaly.py
│   ├── segmentation.py
│   ├── thickness.py
│   └── outputs.py
│
├── data/
│   ├── 29.2167, 50.2667_060526/
│   └── 37.60, 20.85_070817/
│
├── results/
│   ├── 29.2167, 50.2667_060526/
│   └── 37.60, 20.85_070817/
│
├── paper_figures/
│   ├── make_paper_figures.py
│   └── output/
│
├── requirements.txt
├── LICENSE
└── README.md
```

## Limitations

The software is intended as an exploratory tool for candidate oil slick delineation and scenario-based volume estimation. Its results must be interpreted considering the following limitations:

- **Volume assumptions:** Estimated volumes are based on predefined thickness intervals and should not be interpreted as direct measurements.
- **Thickness classification:** Assigning thickness intervals from relative spectral contrast is a modelling assumption that requires independent validation.
- **Segmentation validation:** The candidate slick delineation has not been quantitatively validated against independent reference masks.
- **Optical limitations:** Sentinel-2 multispectral imagery does not directly measure oil film thickness. Spectral responses may be influenced by observation conditions and other surface characteristics.
- **Spatial resolution:** Processing parameters expressed in pixels correspond to different physical distances when scenes have different pixel sizes.
- **Relative classification:** Percentile-based classification defines relative thickness classes within each detected slick. Therefore, the resulting class proportions depend on the selected percentiles.
- **Operational scope:** The software is not designed as a real-time monitoring system or an operational emergency-response tool.

Further research should include independent validation of the segmentation results, comparison with in situ thickness measurements and evaluation of alternative thickness estimation models.

## Citation

If you use this software in academic research, please cite the accompanying article:

> Ato Camizan, D. A. *Open-sea Oil Spill Estimator: A Python-based tool for oil spill delineation and scenario-based volume estimation using Sentinel-2 imagery*. SoftwareX, 2026.

A DOI and complete publication details should be added when they become available.

## License

This project is released under the [MIT License](LICENSE).

## Data attribution

Contains modified Copernicus Sentinel data (2017 and 2026), processed with this software.

Sentinel-2 imagery is provided by the European Union's Copernicus Programme.

## Contact

**Developer:** Ato Camizan Diego Andre

**Institution:** School of Electronic and Telecommunications Engineering, Faculty of Sciences, Universidad Nacional de Piura, Peru.

**Email:** 1332023057@alumnos.unp.edu.pe

**Repository:** [Open-sea Oil Spill Estimator](https://github.com/Andre-Camizam/Open-sea-oil-spill-estimator)