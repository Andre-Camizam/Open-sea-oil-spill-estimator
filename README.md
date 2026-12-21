Open-sea Oil Spill Estimator

Open-sea Oil Spill Estimator is a command-line Python tool that delineates candidate oil slicks over open water in Sentinel-2 L2A imagery and estimates their area and a volume range under assumed film thicknesses. It keeps two decisions separate, so that each can be varied on its own:

Which pixels belong to a candidate slick (segmentation).
Which thickness range is assigned to those pixels (thickness classes based on the Bonn Agreement Oil Appearance Code).

Important. Volumes are scenarios based on assumed film thicknesses, not measurements. Neither the delineation nor the thickness classes have been validated against in situ data. See Limitations.

What it produces

For each scene the program writes, to results/<scene folder name>/:

File	Content
oil_mask.tif	Georeferenced candidate-slick mask (same grid and CRS as the input bands)
thickness_um.tif	Georeferenced map of the assumed thickness per pixel (µm)
detected_oil.png	RGB composite with the candidate slick in red
thickness_per_pixel.png	Thickness map on a logarithmic colour scale
results_summary.csv, results_summary.txt	Pixel area, detected pixels, area, minimum and maximum volume (m³ and barrels)

The GeoTIFF outputs can be opened in a GIS and overlaid on independent reference layers.

How it works
Input and checks. Ten Sentinel-2 L2A bands are read and checked for equal size, alignment and a projected CRS. The pixel area is taken from the file's own transform.
Non-water mask. Land and shallow water are excluded using SWIR and related thresholds (K_SWIR, K_SHALLOW, BUFFER_PX).
Spectral anomaly. Water pixels are analysed in the logarithmic domain against an iteratively estimated background, and a robust Mahalanobis-distance score is computed per pixel.
Segmentation. Hysteresis thresholding (Z_HIGH, Z_LOW), morphological closing, hole filling and removal of small objects, straight stripes and thin coastal rings.
Thickness classes. Pixels in the mask are split into low, medium and high classes from their visible-band contrast, using percentiles (P_MEDIUM, P_HIGH) or fixed thresholds. Each class is given a thickness interval from the Bonn Agreement code.
Area and volume. Area is the number of mask pixels times the pixel area. The minimum and maximum volumes sum, over the three classes, class area times the lower and upper thickness of the interval.

The algorithm is described in detail in the accompanying article (see Citation).

Requirements
Python 3.11 or later (developed and tested with 3.11 on Windows)
numpy, matplotlib, opencv-python-headless, rasterio, scikit-image
bash
git clone https://github.com/Andre-Camizam/Open-sea-oil-spill-estimator.git
cd Open-sea-oil-spill-estimator
python -m venv .venv
# Windows: .venv\Scripts\activate      Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
Input data

Each scene is a folder under data/ with one GeoTIFF (.tiff) per band for these ten Sentinel-2 L2A bands:

B02, B03, B04, B05, B06, B07, B08, B8A, B11, B12

Requirements for the files:

The band name (for example B02) must appear in the file name. Files exported from the Copernicus Browser, such as 2017-08-07-00_00_2017-08-07-23_59_Sentinel-2_L2A_B02_(Raw).tiff, follow this pattern.
All bands must have the same size, extent and CRS, and the CRS must be projected (for example UTM).
Download every band of a scene with the same extent and resolution. The Copernicus Browser resamples all bands to a single grid, so the pixel area depends on the area you select and the resolution you choose. The program reads the real pixel area from each file, and the example scenes have different pixel areas (see below).

The band files themselves are not stored in this repository because of their size. The two example scenes used in the article are archived at [Zenodo DOI to be added]. Download them and place each scene folder under data/.

Usage

Run from the repository root:

bash
python code/main.py "data/<scene folder>"          # process a scene folder
python code/main.py "data/<scene folder>" --show   # also display the figures
python code/main.py                                # use the scene set in code/config.py

For example:

bash
python code/main.py "data/37.60, 20.85_070817"

The console prints the estimated area and the minimum and maximum volume. Results are written to results/<scene folder name>/.

Configuration

All parameters are in code/config.py, each with a comment on which way to adjust it. The most relevant ones:

Parameter	Default	Role
K_SWIR, K_SHALLOW, BUFFER_PX	3.5, 1.8, 17	Land and shallow-water masking
Z_HIGH, Z_LOW	8.0, 2.5	Upper and lower hysteresis thresholds
CLOSING_PX	10	Morphological closing radius (pixels)
MIN_AREA_PX	150	Smaller objects are discarded
MIN_WIDTH_PX, COAST_DIST_PX	40, 12	Removal of thin coastal rings
THRESHOLD_MODE	'percentile'	'percentile' (relative to each slick) or 'fixed'
P_MEDIUM, P_HIGH	30, 75	Contrast percentiles separating low, medium and high classes
THICKNESS_*_UM	(0.04–0.3), (0.3–5), (5–50)	Thickness interval per class (µm)

Change the thickness intervals only if a source or measurement justifies it. With the default percentiles, the three classes occupy approximately 30 %, 45 % and 25 % of the mask, so the volume range depends mainly on the segmented area and the assumed thickness intervals.

Example results

Outputs for the two scenes used in the article are in results/.

Scene	Date	Pixel area (m²)	Candidate pixels	Area (km²)	Volume (m³)	Volume (bbl)
Persian Gulf (Kharg Island)	6 May 2026	608.29	94,787	57.6575	80.55–855.65	506.63–5,381.84
Zakynthos (natural seepage)	7 Aug 2017	81.09	10,291	0.8345	1.17–12.38	7.33–77.90
Reproducing the article figures

paper_figures/make_paper_figures.py regenerates the figures and tables of the article from the example scenes (it needs the band files in data/):

bash
python paper_figures/make_paper_figures.py                    # everything
python paper_figures/make_paper_figures.py --only fig3 fig4   # selected figures
python paper_figures/make_paper_figures.py --only fig6        # sensitivity analysis (34 runs)

Outputs go to paper_figures/output/. The numbers reported in the article are in scene_results.csv and sensitivity_results.csv.

Repository structure
code/             main.py and the processing modules (config, io_bands, water_mask,
                  anomaly, segmentation, thickness, outputs)
data/             Sentinel-2 band files (not tracked; see Input data)
results/          outputs for the example scenes
paper_figures/    script and tables that reproduce the article figures
requirements.txt  Python dependencies
Limitations
Volumes are scenarios bounded by the assumed thickness intervals. Assigning thickness classes from spectral contrast is a modelling assumption that requires validation with in situ measurements.
The delineation has not been validated against independent reference masks.
No atmospheric correction beyond the L2A product is applied.
With THRESHOLD_MODE = 'percentile' the classes are relative to each slick, which fixes their approximate proportions.
Parameters are expressed in pixels, so the same values correspond to different distances on scenes with different pixel areas.
The tool is intended for slicks over open water and is not a real-time or operational response system.
Citation

If you use this software, please cite the article:

[Authors]. Open-sea Oil Spill Estimator: [article title]. SoftwareX, [year]. [DOI to be added]

and the archived software version: [Zenodo DOI to be added].

License

Released under the MIT License.

Data attribution

Contains modified Copernicus Sentinel data (2017, 2026), processed with this software.