# C. elegans Neuron Explorer

Search for a *C. elegans* neuron and see its wiring, gene expression and functional connectivity on one page, for both sexes.

> **Status:** first working version. Planned next: expression in both sexes (see Data).

## What does it do?

Information about a single neuron is spread over several websites, and some cover only one sex. For example, [NemaNode](https://nemanode.org/) shows hermaphrodite wiring but not male wiring. This small web application runs on your computer and combines the public data.

**Input:** a neuron name (`AVAL`) or class (`AVA`).

**Output:** one page with:

- **Connectivity:** hermaphrodite and male maps side by side, and a table comparing their partners.
- **Gene expression:** the genes expressed in the neuron's class, with a gene search.
- **Functional connectivity:** which neurons respond when this one is stimulated, and the reverse.

Tables can be downloaded as CSV.

## Install and run

You need Python 3.11 or newer.

```bash
git clone https://github.com/ShirazNH/celegans-neuron-explorer.git
cd celegans-neuron-explorer
pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:5000>. The first run downloads the data (about 36 MB) automatically.

The data files are saved in `data/` (not tracked by git). To download them without starting the app: `python download.py`.

To run the tests: `pytest`

In the downloaded CSV files, `NA` means not measured; it is never written as 0.

## Data

| Data | Sexes | File |
|---|---|---|
| Wiring, [Cook et al. 2019](https://github.com/openworm/ConnectomeToolbox) | Both | `cect/data/SI 5 Connectome adjacency matrices, corrected July 2020.xlsx` |
| Functional connectivity, [Randi et al. 2023](https://github.com/francescorandi/wormneuroatlas) | Hermaphrodite only | `wormneuroatlas/data/funatlas.h5` |
| Gene expression, [CeNGEN L4](https://github.com/francescorandi/wormneuroatlas) (Taylor et al. 2021) | Hermaphrodite only | `wormneuroatlas/data/cengen_021821_medium_threshold2.csv` |

**Planned next:** expression in both sexes from [CeNGEN adult](https://www.cengen.org/single-cell-rna-seq/), [Dimorgena](https://www.weizmann.ac.il/dimorgena/) and [CeSTAAN](https://cestaan.princeton.edu/).

## Implementation notes

- Use Flask, pandas and Cytoscape.js. Keep the code simple, with data loading separate from the web pages.
- **Missing data is not zero.** If a neuron, sex or pair was not measured, say so on the page.
- **Direction:** in the wiring sheets, rows are presynaptic and columns are postsynaptic. In `funatlas.h5` it is the opposite: the first index is the responding neuron and the second is the stimulated one. Use the `wt` group. A response is significant when `q` < 0.05, and a pair was not tested when `occ1` is 0.
- **Names differ between files:** `DA05` in the wiring is `DA5` in the functional data. CeNGEN uses classes (`AVAL` is in `AVA`, and all DD and VD are in `VD_DD`). `AWCL` and `AWCR` appear as AWC ON and OFF, and the side varies between animals, so show both.
- **Tests must reproduce these values:** chemical `AVAL` → `PVCL` is 21 in hermaphrodites and 8 in males. `CEMDL` exists only in males. Stimulating `AVAL` gives 9 significant responses among 152 tested neurons, not counting `AVAL` itself. `flp-18` in `AVA` is about 9159.

## Credits

The data belong to the authors of the original papers. See those papers for how each dataset was made and what it covers, and cite them if you use the results.