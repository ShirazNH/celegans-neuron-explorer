"""Load the wiring (connectome) of both sexes from Cook et al. 2019.

In the chemical sheets, rows are presynaptic and columns postsynaptic.
Gap junctions use the symmetric sheets, so they have no direction.
An empty cell means no synapse was seen (zero). A neuron that is not in
a sheet at all was not measured in that sex: that is reported as None,
never as zero.
"""

import pandas as pd

SEXES = ("hermaphrodite", "male")
SHEETS = {
    "chemical": "{sex} chemical",
    "gap": "{sex} gap jn symmetric",
}


def _read_sheet(raw):
    """Turn one raw sheet into a matrix with neuron names on both axes."""
    # Row 3 holds the column names (from column D on), column C holds the
    # row names (from row 4 on). Rows/columns with no name are the repeated
    # labels at the bottom and right edge of the sheet, so they are dropped.
    matrix = raw.iloc[3:, 3:]
    matrix.index = raw.iloc[3:, 2]
    matrix.columns = raw.iloc[2, 3:]
    matrix = matrix.loc[matrix.index.notna(), matrix.columns.notna()]
    matrix = matrix.apply(pd.to_numeric, errors="raise")
    return matrix.fillna(0).astype(int)


class Wiring:
    def __init__(self, path):
        sheets = pd.read_excel(path, sheet_name=None, header=None)
        # self.matrices[sex][kind] -> DataFrame
        self.matrices = {
            sex: {kind: _read_sheet(sheets[name.format(sex=sex)])
                  for kind, name in SHEETS.items()}
            for sex in SEXES
        }
        self._names = {}
        for sex in SEXES:
            names = set()
            for matrix in self.matrices[sex].values():
                names |= set(matrix.index) | set(matrix.columns)
            self._names[sex] = names

    def neurons(self, sex):
        """All cell names that appear in any sheet of this sex."""
        return self._names[sex]

    def all_names(self):
        return self.neurons("hermaphrodite") | self.neurons("male")

    def has_neuron(self, neuron, sex):
        return neuron in self.neurons(sex)

    def weight(self, pre, post, kind, sex):
        """Synapse weight between two cells, or None if not measured.

        For chemical synapses `pre` sends and `post` receives. For gap
        junctions the order does not matter.
        """
        matrix = self.matrices[sex][kind]
        if pre in matrix.index and post in matrix.columns:
            return int(matrix.loc[pre, post])
        return None

    def partners(self, neuron, sex):
        """Connections of one neuron in one sex, as a list of dicts.

        Each dict has partner, direction ('out', 'in' or 'gap') and weight.
        Only connections with weight above zero are listed.
        """
        chemical = self.matrices[sex]["chemical"]
        gap = self.matrices[sex]["gap"]
        found = []
        if neuron in chemical.index:
            row = chemical.loc[neuron]
            found += [("out", p, w) for p, w in row[row > 0].items()]
        if neuron in chemical.columns:
            col = chemical[neuron]
            found += [("in", p, w) for p, w in col[col > 0].items()]
        if neuron in gap.index:
            row = gap.loc[neuron]
            found += [("gap", p, w) for p, w in row[row > 0].items()]
        return [{"partner": p, "direction": d, "weight": int(w)}
                for d, p, w in found]

    def compare(self, neuron):
        """Table comparing the partners of a neuron in both sexes.

        One row per partner and direction, with a column per sex. A value
        of None means the pair could not be measured in that sex (one of
        the two cells is not in that sex's data).
        """
        keys = set()
        for sex in SEXES:
            keys |= {(c["partner"], c["direction"]) for c in self.partners(neuron, sex)}
        rows = []
        for partner, direction in sorted(keys, key=lambda k: (k[1], k[0])):
            row = {"partner": partner, "direction": direction}
            for sex in SEXES:
                if direction == "out":
                    row[sex] = self.weight(neuron, partner, "chemical", sex)
                elif direction == "in":
                    row[sex] = self.weight(partner, neuron, "chemical", sex)
                else:
                    row[sex] = self.weight(neuron, partner, "gap", sex)
            rows.append(row)
        return rows
