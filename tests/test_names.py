from names import find_neurons, to_cengen, to_functional

KNOWN = ["AVAL", "AVAR", "AVL", "DA01", "DA05", "DA09", "IL2DL", "IL2L", "RMED", "RMEL", "CEMDL"]
CENGEN = ["AVA", "AVL", "AWC_ON", "AWC_OFF", "DA", "DA9", "VD_DD", "IL2_DV", "IL2_LR",
          "RME_DV", "RME_LR", "CEP", "AS", "ASEL", "ASER", "VC", "VC_4_5", "I2"]


def test_find_exact_neuron_ignores_case():
    assert find_neurons("aval", KNOWN) == ["AVAL"]


def test_find_class_gives_its_neurons():
    assert find_neurons("AVA", KNOWN) == ["AVAL", "AVAR"]
    assert find_neurons("DA", KNOWN) == ["DA01", "DA05", "DA09"]


def test_exact_name_wins_over_class():
    # AVL is a neuron, not the class of some "AVLx" neurons
    assert find_neurons("AVL", KNOWN) == ["AVL"]


def test_find_nothing():
    assert find_neurons("XYZ", KNOWN) == []
    assert find_neurons("", KNOWN) == []


def test_functional_names_drop_leading_zeros():
    assert to_functional("DA05") == ["DA5"]
    assert to_functional("AVAL") == ["AVAL"]


def test_awc_maps_to_on_and_off():
    assert to_functional("AWCL") == ["AWCON", "AWCOF"]
    assert to_cengen("AWCR", CENGEN) == ["AWC_ON", "AWC_OFF"]


def test_cengen_classes():
    assert to_cengen("AVAL", CENGEN) == ["AVA"]
    assert to_cengen("AVL", CENGEN) == ["AVL"]
    assert to_cengen("DD03", CENGEN) == ["VD_DD"]
    assert to_cengen("VD11", CENGEN) == ["VD_DD"]
    assert to_cengen("DA05", CENGEN) == ["DA"]
    assert to_cengen("DA09", CENGEN) == ["DA9"]
    assert to_cengen("IL2DL", CENGEN) == ["IL2_DV"]
    assert to_cengen("IL2R", CENGEN) == ["IL2_LR"]
    assert to_cengen("RMEV", CENGEN) == ["RME_DV"]
    assert to_cengen("CEPDL", CENGEN) == ["CEP"]
    assert to_cengen("AS01", CENGEN) == ["AS"]
    assert to_cengen("ASEL", CENGEN) == ["ASEL"]
    assert to_cengen("VC04", CENGEN) == ["VC_4_5"]
    assert to_cengen("I2L", CENGEN) == ["I2"]


def test_cengen_unmeasured_neuron_gives_empty_list():
    assert to_cengen("CEMDL", CENGEN) == []


def test_class_members(wiring):
    from names import class_members
    names = wiring.all_names()
    assert class_members("AVAL", names) == ["AVAL", "AVAR"]
    assert class_members("AVDL", names) == ["AVDL", "AVDR"]   # AVD, not "AV"
    assert class_members("AVL", names) == ["AVL"]             # a single neuron
    assert len(class_members("AS10", names)) == 11            # AS01..AS11
    assert class_members("CEPDL", names) == ["CEPDL", "CEPDR", "CEPVL", "CEPVR"]
    assert len(class_members("RMDDL", names)) == 6
    assert class_members("I3", names) == ["I3"]


def test_find_accepts_name_without_leading_zero():
    assert find_neurons("DA5", KNOWN) == ["DA05"]
    assert find_neurons("da05", KNOWN) == ["DA05"]
