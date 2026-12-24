# C. elegans Neuron Explorer

Search for a *C. elegans* neuron and see its wiring, gene expression and functional connectivity on one page, for both sexes.

> **Status:** first working version. Gene expression is hermaphrodite L4 only for now (see Data).

## What does it do?

Information about a single neuron is spread over several websites, and some cover only one sex. For example, [NemaNode](https://nemanode.org/) shows hermaphrodite wiring but not male wiring. This small web application runs on your computer and combines the public data.

**Input:** a neuron name (`AVAL`) or class (`AVA`).

**Output:** one page with:

- **Data available:** which datasets include this neuron (wiring in each sex, gene expression, functional connectivity).
- **Connectivity:** hermaphrodite and male maps side by side, and a table comparing their partners.
- **Functional connectivity:** which neurons respond when this one is stimulated, and the reverse.
- **Chemical vs functional:** Venn diagrams showing how many chemical-synapse partners also respond functionally, in both directions (hermaphrodite only).
- **Gene expression:** the genes expressed in the neuron's class, with a gene search.

Tables can be downloaded as CSV.

## Install and run

You need [Python](https://www.python.org/downloads/) 3.11 or newer (Anaconda works too) and an internet connection.
The app runs only on your own computer; nothing is uploaded.

**1. Get the code.** Either clone it with git:

```bash
git clone https://github.com/ShirazNH/celegans-neuron-explorer.git
cd celegans-neuron-explorer
```

or, without git, click **Code → Download ZIP** on the [GitHub page](https://github.com/ShirazNH/celegans-neuron-explorer), unzip it, and open a terminal in the unzipped folder.

**2. Install the libraries** (once):

```bash
python -m pip install -r requirements.txt
```

Use `python -m pip` rather than plain `pip`, so the libraries go to the same Python that runs the app.
If you prefer to keep them separate from your other projects, first create a virtual environment:
`python -m venv .venv`, then activate it (`.venv\Scripts\activate` on Windows, `source .venv/bin/activate` on macOS and Linux).
On macOS and Linux, `python3` may be needed instead of `python`.

**3. Start the app:**

```bash
python app.py
```

The first run downloads the data (about 36 MB) into `data/`, which takes a minute. When the terminal says
`Ready: open http://127.0.0.1:5000`, your browser opens the page by itself; if it does not, open that address yourself.

- **Keep the terminal open** while you use the app: the page works only while `python app.py` is running.
- **To stop it,** press Ctrl+C in that terminal.
- **Options:** `python app.py --port 8000` uses another port; `python app.py --no-browser` does not open a browser tab.

### Troubleshooting

- **The app stops with an error about the address or port, or the page shows something else (such as "403 Forbidden"):** port 5000 is taken, often by AirPlay Receiver on macOS. Run `python app.py --port 8000` and open <http://127.0.0.1:8000>.
- **The maps are empty but the tables work:** the map library (Cytoscape.js) is loaded from the internet; check your connection.
- **`ModuleNotFoundError`:** the libraries were installed into a different Python. Repeat step 2 with the same `python` you use to start the app.
- **A download failed halfway:** run `python download.py` again; it only fetches the files that are missing.

### Tests and data files

To run the tests: `python -m pytest` (the first run downloads the data if needed).

The data files are saved in `data/` (not tracked by git). To download them without starting the app: `python download.py`.

In the downloaded CSV files, `NA` means not measured; it is never written as 0.

## Data

| Data | Sexes | File |
|---|---|---|
| Wiring, [Cook et al. 2019](https://github.com/openworm/ConnectomeToolbox) | Both | `cect/data/SI 5 Connectome adjacency matrices, corrected July 2020.xlsx` |
| Functional connectivity, [Randi et al. 2023](https://github.com/francescorandi/wormneuroatlas) | Hermaphrodite only | `wormneuroatlas/data/funatlas.h5` |
| Gene expression, [CeNGEN L4](https://www.cengen.org/downloads/) (Taylor et al. 2021), medium threshold (2) | Hermaphrodite only | `https://cengen.org/storage/021821_medium_threshold2.csv` |

The CeNGEN file is the processed (thresholded) table: 0 means the gene was below the detection threshold.
The same file is also in the wormneuroatlas repository; the two copies are identical.

**Planned next:** expression in both sexes from [CeNGEN adult](https://www.cengen.org/single-cell-rna-seq/), [Dimorgena](https://www.weizmann.ac.il/dimorgena/) and [CeSTAAN](https://cestaan.princeton.edu/).

## Implementation notes

- Use Flask, pandas and Cytoscape.js. Keep the code simple, with data loading separate from the web pages.
- **Missing data is not zero.** If a neuron, sex or pair was not measured, say so on the page.
- **Direction:** in the wiring sheets, rows are presynaptic and columns are postsynaptic. In `funatlas.h5` it is the opposite: the first index is the responding neuron and the second is the stimulated one. Use the `wt` group. A response is significant when `q` < 0.05, and a pair was not tested when `occ1` is 0.
- **Names differ between files:** `DA05` in the wiring is `DA5` in the functional data. CeNGEN uses classes (`AVAL` is in `AVA`, and all DD and VD are in `VD_DD`). `AWCL` and `AWCR` appear as AWC ON and OFF, and the side varies between animals, so show both.
- **Chemical vs functional comparison:** uses hermaphrodite chemical synapses only (no gap junctions), and only pairs that have both kinds of data. A chemical partner that was not tested functionally is listed as left out, not counted as "no response". AWC ON/OFF responses are left out because they cannot be matched to AWCL or AWCR.
- **Tests must reproduce these values:** chemical `AVAL` → `PVCL` is 21 in hermaphrodites and 8 in males. `CEMDL` exists only in males. Stimulating `AVAL` gives 9 significant responses among 152 tested neurons, not counting `AVAL` itself. `flp-18` in `AVA` is about 9159.

## Project files

| File | What it does |
|---|---|
| `app.py` | The web server: builds the pages and CSV downloads. |
| `download.py` | Downloads the data files into `data/`. |
| `names.py` | Translates neuron names between the datasets (`DA05` ↔ `DA5`, `AVAL` → `AVA`, AWC ON/OFF). |
| `wiring.py`, `functional.py`, `expression.py` | Read one dataset each. |
| `overlap.py` | Compares chemical synapses with functional responses (the Venn diagrams). |
| `templates/`, `static/` | The page layout, styles and the map drawing script. |
| `tests/` | Automatic checks, including the values listed above. |

## Credits

The data belong to the authors of the original papers. See those papers for how each dataset was made and what it covers, and cite them if you use the results.