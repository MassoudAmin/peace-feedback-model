# Credits and terms

## Covered by the MIT license

The Python code in this folder.

## Data included here

| File | Source | Terms |
|---|---|---|
| `mead.csv` | Lake Mead, elevation at Hoover Dam at the end of each month, January 2000 to November 2026, U.S. Bureau of Reclamation, https://www.usbr.gov/lc/region/g4000/hourly/mead-elv.html | U.S. government data; cite the Bureau of Reclamation |
| `rhode/rhode_curves.csv`, `rhode/head.csv` | Read by the author from the charts printed in Pipeline and Hazardous Materials Safety Administration, *Summary Report: Rhode Island Natural Gas Outage, January 21, 2019*, August 13, 2019 | Cite the report. The error of reading is a few pounds per square inch. The original records belong to the pipeline company |

## Data to download

`get_data.py` fetches these from the addresses below, at the version used for the book. They are not copied here, and the MIT license does not cover them. Read the terms of each source before you use its data in other work.

| Group | What | Source | Cite |
|---|---|---|---|
| war | Correlates of War: interstate wars, militarized disputes, contiguity, major powers, capabilities; ATOP alliances; distances between borders; UCDP/PRIO conflicts | as packaged in peacesciencer 1.2.9, https://github.com/svmiller/peacesciencer (package license GPL-2; each dataset has its own terms) | Miller 2022, and the source of each dataset: Sarkees and Wayman 2010; Palmer et al. 2022; Stinnett et al. 2002; Singer, Bremer, and Stuckey 1972; Leeds et al. 2002 |
| reservoirs | Lake Powell, 1980 to 2013 | https://github.com/esmyers/LakePowellLevels | U.S. Bureau of Reclamation |
| reservoirs | Lake Powell, Flaming Gorge, Navajo, and Blue Mesa, 2015 to 2026 | https://github.com/steps-re/colorado-river, from the Bureau of Reclamation | U.S. Bureau of Reclamation |
| reservoirs | Storage of fourteen water-resource regions, monthly | https://github.com/jsteyaert/ResOpsUS_Analysis | Steyaert et al. 2022 |
| household | One house in Sceaux, France, one-minute power, 2006 to 2010 | UCI Machine Learning Repository, https://doi.org/10.24432/C58K54 (CC BY 4.0) | Hebrail and Berard 2006 |
| frequency | Frequency of the Continental European grid, one value a second, 2017 to April 2019, measured by TransnetBW | https://github.com/philbox2/Power-Grid-Frequency-Data | Rydin Gorjão et al. 2020 |

`peace_continuous_time.py` reads the panels at the top of this repository. Their sources and terms are in `../data/README.md`.

## What the license does not grant

The MIT license applies to the code in this folder and to nothing else. It grants no rights in the author's proprietary tools, in the names Energy Policy & Security Associates and EPS Associates, or in the text and figures of *The Coupled World*, including the images in `fig/`. Later versions may be released under other terms.
