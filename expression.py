"""Load gene expression from CeNGEN L4 (Taylor et al. 2021), hermaphrodites only.

The table has one row per gene and one column per neuron class. This is
the 'medium' threshold (2) version: a 0 means the gene was below the
detection threshold in that class. A class that is not in the table was
not measured.
"""

import pandas as pd

from names import to_cengen


class Expression:
    def __init__(self, path):
        table = pd.read_csv(path)
        table = table.drop(columns=table.columns[0])  # unnamed row numbers
        self.genes = table[["gene_name", "Wormbase_ID"]]
        self.values = table.drop(columns=["gene_name", "Wormbase_ID"])
        self.values.index = table["gene_name"]
        self.classes = list(self.values.columns)

    def classes_for(self, neuron):
        """CeNGEN classes of a wiring neuron (empty list if not measured)."""
        return to_cengen(neuron, self.classes)

    def genes_in_class(self, cengen_class):
        """Genes detected in one class, highest first, as a list of dicts."""
        column = self.values[cengen_class]
        detected = column[column > 0].sort_values(ascending=False)
        ids = dict(zip(self.genes["gene_name"], self.genes["Wormbase_ID"]))
        return [{"gene": gene, "wormbase_id": ids[gene], "expression": float(value)}
                for gene, value in detected.items()]

    def find_genes(self, text, limit=20):
        """Gene names that contain the search text (case ignored)."""
        text = text.strip().lower()
        if not text:
            return []
        names = self.values.index
        exact = [n for n in names if n.lower() == text]
        partial = [n for n in names if text in n.lower() and n.lower() != text]
        return (exact + sorted(partial))[:limit]

    def gene_across_classes(self, gene):
        """Expression of one gene in every class, highest first."""
        if gene not in self.values.index:
            return None
        row = self.values.loc[gene].sort_values(ascending=False)
        return [{"class": c, "expression": float(v)} for c, v in row.items()]
