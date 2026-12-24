"""Wiring tests, including the values the README asks for."""

import pandas as pd


def test_readme_aval_to_pvcl_chemical(wiring):
    assert wiring.weight("AVAL", "PVCL", "chemical", "hermaphrodite") == 21
    assert wiring.weight("AVAL", "PVCL", "chemical", "male") == 8


def test_direction_rows_are_presynaptic(wiring):
    # The reverse direction is a different number, so the axes matter.
    assert wiring.weight("PVCL", "AVAL", "chemical", "hermaphrodite") != 21


def test_readme_cemdl_only_in_males(wiring):
    assert wiring.has_neuron("CEMDL", "male")
    assert not wiring.has_neuron("CEMDL", "hermaphrodite")


def test_wiring_uses_leading_zeros(wiring):
    assert wiring.has_neuron("DA05", "hermaphrodite")
    assert not wiring.has_neuron("DA5", "hermaphrodite")


def test_matrices_are_numbers_with_names(wiring):
    for sex, kinds in wiring.matrices.items():
        for kind, matrix in kinds.items():
            assert all(isinstance(n, str) for n in matrix.index), (sex, kind)
            assert all(isinstance(n, str) for n in matrix.columns), (sex, kind)
            assert pd.api.types.is_integer_dtype(matrix.values.dtype), (sex, kind)
            assert (matrix.values >= 0).all()


def test_gap_junctions_are_symmetric(wiring):
    for sex in ("hermaphrodite", "male"):
        gap = wiring.matrices[sex]["gap"]
        assert gap.equals(gap.T.loc[gap.index, gap.columns]), sex


def test_unmeasured_pair_is_none_not_zero(wiring):
    assert wiring.weight("CEMDL", "AVAL", "chemical", "hermaphrodite") is None
    assert wiring.weight("CEMDL", "AVAL", "chemical", "male") is not None


def test_partners_list(wiring):
    partners = wiring.partners("AVAL", "hermaphrodite")
    assert {"partner": "PVCL", "direction": "out", "weight": 21} in partners
    assert all(p["weight"] > 0 for p in partners)
    assert {p["direction"] for p in partners} == {"out", "in", "gap"}


def test_compare_table(wiring):
    rows = wiring.compare("AVAL")
    pvc = next(r for r in rows if r["partner"] == "PVCL" and r["direction"] == "out")
    assert pvc["hermaphrodite"] == 21 and pvc["male"] == 8


def test_compare_male_only_partner_is_none_in_hermaphrodite(wiring):
    rows = wiring.compare("AVAL")
    male_only = [r for r in rows if not wiring.has_neuron(r["partner"], "hermaphrodite")]
    assert male_only, "AVAL should have some male-only partners"
    assert all(r["hermaphrodite"] is None for r in male_only)
