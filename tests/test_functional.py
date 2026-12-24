"""Functional connectivity tests, including the README value."""


def test_readme_aval_stimulated(functional):
    [result] = functional.responses("AVAL", "stimulated")
    assert result["tested"] == 152
    assert result["significant"] == 9


def test_self_is_not_counted(functional):
    [result] = functional.responses("AVAL", "stimulated")
    assert all(r["partner"] != "AVAL" for r in result["rows"])


def test_direction_matters(functional):
    [stim] = functional.responses("AVAL", "stimulated")
    [resp] = functional.responses("AVAL", "responding")
    assert (resp["tested"], resp["significant"]) != (stim["tested"], stim["significant"])


def test_untested_pairs_have_no_values(functional):
    [result] = functional.responses("AVAL", "stimulated")
    for r in result["rows"]:
        if r["status"] == "not tested":
            assert r["trials"] == 0 and r["q"] is None and r["dff"] is None


def test_significant_means_q_below_005(functional):
    [result] = functional.responses("AVAL", "stimulated")
    for r in result["rows"]:
        assert (r["status"] == "significant") == (r["q"] is not None and r["q"] < 0.05 and r["trials"] > 0)


def test_partner_names_use_wiring_spelling(functional):
    [result] = functional.responses("AVAL", "stimulated")
    partners = {r["partner"] for r in result["rows"]}
    assert "DA05" in partners and "DA5" not in partners


def test_wiring_name_with_leading_zero_is_found(functional):
    [result] = functional.responses("DA05", "stimulated")
    assert result["recorded_as"] == "DA5"


def test_awc_gives_on_and_off(functional):
    results = functional.responses("AWCL", "stimulated")
    assert [r["recorded_as"] for r in results] == ["AWCON", "AWCOF"]


def test_male_only_neuron_not_measured(functional):
    assert functional.responses("CEMDL", "stimulated") == []
