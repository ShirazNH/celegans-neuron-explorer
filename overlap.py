"""Compare chemical synapses with functional connectivity for one neuron.

Hermaphrodites only, because there are no functional data for males.
Only partners that have both kinds of data are compared: a pair that was
not tested functionally (or has no q-value) is left out and listed
separately, instead of being counted as "no functional connection".
"""

from names import AWC_FUNCTIONAL, AWC_NEURONS

SEX = "hermaphrodite"

# role in the functional data -> matching chemical direction
DIRECTIONS = {
    "stimulated": "out",   # this neuron is stimulated / sends synapses: downstream
    "responding": "in",    # this neuron responds / receives synapses: upstream
}


def overlap(wiring, functional, neuron, role):
    """Return the three Venn regions and what was left out, or a reason why not.

    The result is a dict with 'available' (bool). If available, it has
    'both', 'functional_only', 'chemical_only' (sorted name lists),
    'compared' (number of neurons with both kinds of data) and
    'left_out' (chemical partners without a functional result) and
    'awc_left_out' (significant AWC ON/OFF responses, which cannot be
    matched to AWCL or AWCR).
    """
    direction = DIRECTIONS[role]
    if neuron in AWC_NEURONS:
        return {"available": False,
                "reason": "AWCL and AWCR are recorded as AWC ON and OFF in the functional data, "
                          "and the side varies between animals, so they cannot be matched to the wiring."}
    if not wiring.has_neuron(neuron, SEX):
        return {"available": False, "reason": f"{neuron} is not in the hermaphrodite wiring data."}
    results = functional.responses(neuron, role)
    if not results:
        return {"available": False, "reason": f"{neuron} was not in the functional connectivity experiment."}
    [result] = results

    chemical = {c["partner"] for c in wiring.partners(neuron, SEX)
                if c["direction"] == direction and c["partner"] != neuron}
    comparable, significant, awc_left_out = set(), set(), []
    for row in result["rows"]:
        if row["partner"] in AWC_FUNCTIONAL:
            # AWC ON/OFF cannot be matched to AWCL/AWCR
            if row["status"] == "significant":
                awc_left_out.append(row["partner"])
            continue
        if row["status"] in ("significant", "not significant"):
            comparable.add(row["partner"])
            if row["status"] == "significant":
                significant.add(row["partner"])
    chemical_compared = chemical & comparable
    return {
        "available": True,
        "both": sorted(chemical_compared & significant),
        "functional_only": sorted(significant - chemical_compared),
        "chemical_only": sorted(chemical_compared - significant),
        "compared": len(comparable),
        "left_out": sorted(chemical - comparable),
        "awc_left_out": awc_left_out,
    }
