"""Download the public data files into the data/ folder.

Run it on its own with `python download.py`, or let app.py call it on
the first run. Files that are already there are not downloaded again.
"""

import sys
import urllib.request
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"

CONNECTOME = "https://raw.githubusercontent.com/openworm/ConnectomeToolbox/main/cect/data/"
ATLAS = "https://raw.githubusercontent.com/francescorandi/wormneuroatlas/main/wormneuroatlas/data/"
CENGEN = "https://cengen.org/storage/"

# local file name -> download address
FILES = {
    "SI 5 Connectome adjacency matrices, corrected July 2020.xlsx":
        CONNECTOME + "SI%205%20Connectome%20adjacency%20matrices%2C%20corrected%20July%202020.xlsx",
    "funatlas.h5": ATLAS + "funatlas.h5",
    # Straight from the CeNGEN website (the same file is also in wormneuroatlas).
    "cengen_021821_medium_threshold2.csv": CENGEN + "021821_medium_threshold2.csv",
}

WIRING_FILE = DATA_DIR / "SI 5 Connectome adjacency matrices, corrected July 2020.xlsx"
FUNCTIONAL_FILE = DATA_DIR / "funatlas.h5"
EXPRESSION_FILE = DATA_DIR / "cengen_021821_medium_threshold2.csv"


def download_all():
    DATA_DIR.mkdir(exist_ok=True)
    for name, url in FILES.items():
        target = DATA_DIR / name
        if target.exists():
            continue
        print(f"Downloading {name} ...", flush=True)
        partial = target.with_name(target.name + ".part")
        urllib.request.urlretrieve(url, partial)
        partial.replace(target)  # only keep complete files
    print("All data files are in", DATA_DIR)


if __name__ == "__main__":
    try:
        download_all()
    except OSError as error:
        sys.exit(f"Download failed: {error}")
