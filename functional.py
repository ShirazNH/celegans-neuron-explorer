"""Load functional connectivity (Randi et al. 2023), hermaphrodites only.

In funatlas.h5 the first index is the responding neuron and the second
is the stimulated one (the opposite of the wiring sheets). Only the
wild-type ('wt') group is used. A pair was not tested when occ1 is 0;
a tested response is significant when q < 0.05.
"""

import math

import h5py
import numpy as np

from names import to_functional

SIGNIFICANT_Q = 0.05


class Functional:
    def __init__(self, path, wiring_names=()):
        with h5py.File(path, "r") as f:
            self.ids = [x.decode() for x in f["neuron_ids"][:]]
            self.q = f["wt/q"][:]
            self.occ1 = f["wt/occ1"][:]
            self.dff = f["wt/dFF"][:]
        self.index = {name: i for i, name in enumerate(self.ids)}
        # functional name -> wiring name, for display (DA5 -> DA05).
        self.display = {}
        for name in wiring_names:
            for functional_name in to_functional(name):
                if functional_name in self.index and name not in ("AWCL", "AWCR"):
                    self.display[functional_name] = name

    def names_for(self, neuron):
        """Functional names of a wiring neuron that exist in the data."""
        return [n for n in to_functional(neuron) if n in self.index]

    def _status(self, occ1, q):
        if occ1 == 0:
            return "not tested"
        if math.isnan(q):
            return "tested, no q-value"
        return "significant" if q < SIGNIFICANT_Q else "not significant"

    def responses(self, neuron, role):
        """Responses for one neuron.

        role='stimulated': this neuron is stimulated, list who responds.
        role='responding': list which stimulated neurons make this one respond.
        Returns one result per functional name (two for AWC, none if the
        neuron was not in the experiment).
        """
        results = []
        for name in self.names_for(neuron):
            i = self.index[name]
            if role == "stimulated":
                q, occ1, dff = self.q[:, i], self.occ1[:, i], self.dff[:, i]
            elif role == "responding":
                q, occ1, dff = self.q[i, :], self.occ1[i, :], self.dff[i, :]
            else:
                raise ValueError(f"unknown role {role!r}")
            rows = []
            for j, partner in enumerate(self.ids):
                if j == i:
                    continue  # a neuron's response to itself is not counted
                status = self._status(occ1[j], q[j])
                rows.append({
                    "partner": self.display.get(partner, partner),
                    "status": status,
                    "q": None if np.isnan(q[j]) else float(q[j]),
                    "dff": None if np.isnan(dff[j]) else float(dff[j]),
                    "trials": int(occ1[j]),
                })
            results.append({
                "recorded_as": name,
                "rows": rows,
                "tested": sum(r["status"] != "not tested" for r in rows),
                "significant": sum(r["status"] == "significant" for r in rows),
            })
        return results
