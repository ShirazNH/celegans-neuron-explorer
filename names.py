"""Translate neuron names between the three datasets.

The wiring spreadsheet (Cook et al. 2019) is the reference: every name
on the web page is a wiring name, such as AVAL or DA05. The functions
here find the matching name in the other two datasets.
"""

import re

# Characters that can be stripped from the end of a neuron name to get
# its class: Left/Right, Dorsal/Ventral, and numbers (AVAL -> AVA,
# CEPDL -> CEP, AS01 -> AS).
_SUFFIX_CHARS = "LRDV0123456789"

# Names that end like a class: used to expand a class (AVA) into its neurons.
_MEMBER_SUFFIX = re.compile(r"^(L|R|D|V|DL|DR|VL|VR|\d+)$")

# AWCL and AWCR are recorded as AWC ON and AWC OFF in the functional and
# expression data. Which side is ON varies between animals, so both are shown.
AWC_NEURONS = {"AWCL", "AWCR"}
AWC_FUNCTIONAL = ["AWCON", "AWCOF"]
AWC_CENGEN = ["AWC_ON", "AWC_OFF"]


def find_neurons(query, known_names):
    """Return the neurons that a search text refers to.

    `query` is a neuron name (AVAL) or a class (AVA); case does not matter.
    `known_names` are all wiring names. Returns a sorted list, empty if
    nothing matches.
    """
    query = query.strip()
    by_upper = {to_functional(name)[0].upper(): name for name in known_names}  # DA5 -> DA05
    by_upper.update({name.upper(): name for name in known_names})
    if query.upper() in by_upper:
        return [by_upper[query.upper()]]
    members = [
        name for name in known_names
        if name.upper().startswith(query.upper())
        and _MEMBER_SUFFIX.match(name[len(query):].upper())
    ]
    return sorted(members) if query else []


def class_members(name, known_names):
    """All neurons in the same class as `name` (AVAL -> [AVAL, AVAR]).

    Tries removing a side (L/R), a position (D/V), both, or a number from
    the end of the name, and keeps the shortest class that still
    contains this neuron and at least one other. A side or position is
    only removed when the mirror neuron exists (AVAL needs AVAR, CEPDL
    needs CEPVL), so AVL is not grouped with AVDL.
    """
    known = set(known_names)
    swap = {"L": "R", "R": "L", "D": "V", "V": "D"}
    prefixes = []
    if name[-1:] in "LR" and name[:-1] + swap[name[-1]] in known:
        prefixes.append(name[:-1])
    if re.search(r"[DV][LR]$", name) and name[:-2] + swap[name[-2]] + name[-1] in known:
        prefixes.append(name[:-2])
    if name[-1:] in "DV" and name[:-1] + swap[name[-1]] in known:
        prefixes.append(name[:-1])
    if re.search(r"\d$", name):
        prefixes.append(re.sub(r"\d+$", "", name))
    best = [name]
    for prefix in sorted(set(prefixes), key=len, reverse=True):
        members = find_neurons(prefix, known_names) if len(prefix) >= 2 else []
        if name in members and len(members) > 1:
            best = members
    return best


def to_functional(wiring_name):
    """Names of this neuron in funatlas.h5 (a list, because of AWC)."""
    if wiring_name in AWC_NEURONS:
        return list(AWC_FUNCTIONAL)
    # The functional data has no leading zeros: DA05 -> DA5, AS01 -> AS1.
    return [re.sub(r"(?<=\D)0+(?=\d)", "", wiring_name)]


def to_cengen(wiring_name, cengen_classes):
    """CeNGEN class columns for this neuron (a list, empty if not measured).

    CeNGEN groups neurons into classes, and splits a few classes into
    smaller groups. The special cases come first; the rest are found by
    stripping L/R/D/V and numbers from the end of the name.
    """
    name = wiring_name
    classes = set(cengen_classes)
    number = re.search(r"\d+$", name)
    number = int(number.group()) if number else None

    if name in AWC_NEURONS:
        found = list(AWC_CENGEN)
    elif name in ("ASEL", "ASER"):
        found = [name]
    elif re.fullmatch(r"(DD|VD)\d+", name):
        found = ["VD_DD"]
    elif re.fullmatch(r"DA\d+", name):
        found = ["DA9"] if number == 9 else ["DA"]
    elif re.fullmatch(r"DB\d+", name):
        found = ["DB01"] if number == 1 else ["DB"]
    elif re.fullmatch(r"VA\d+", name):
        found = ["VA12"] if number == 12 else ["VA"]
    elif re.fullmatch(r"VB\d+", name):
        found = {1: ["VB01"], 2: ["VB02"]}.get(number, ["VB"])
    elif re.fullmatch(r"VC\d+", name):
        found = ["VC_4_5"] if number in (4, 5) else ["VC"]
    elif re.fullmatch(r"(IL2|RMD|RME)(D|V)[LR]?", name):
        found = [name[:3] + "_DV"]
    elif re.fullmatch(r"(IL2|RMD|RME)[LR]", name):
        found = [name[:3] + "_LR"]
    else:
        found = []
        candidate = name
        while candidate:
            if candidate in classes:
                found = [candidate]
                break
            if candidate[-1] not in _SUFFIX_CHARS:
                break
            candidate = candidate[:-1]
    return [c for c in found if c in classes]
