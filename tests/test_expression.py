"""Gene expression tests, including the README value."""

import pytest


def test_readme_flp18_in_ava(expression):
    assert expression.values.loc["flp-18", "AVA"] == pytest.approx(9159, abs=1)
    genes = {g["gene"]: g["expression"] for g in expression.genes_in_class("AVA")}
    assert genes["flp-18"] == pytest.approx(9159, abs=1)


def test_neuron_to_class(expression):
    assert expression.classes_for("AVAL") == ["AVA"]
    assert expression.classes_for("DD01") == ["VD_DD"]
    assert expression.classes_for("VD05") == ["VD_DD"]
    assert expression.classes_for("AWCL") == ["AWC_ON", "AWC_OFF"]


def test_male_only_neuron_not_measured(expression):
    assert expression.classes_for("CEMDL") == []


def test_every_cengen_class_is_reachable(wiring, expression):
    """No CeNGEN column is lost because of a naming difference."""
    reached = set()
    for name in wiring.neurons("hermaphrodite"):
        reached |= set(expression.classes_for(name))
    assert set(expression.classes) - reached == set()


def test_genes_sorted_and_detected_only(expression):
    genes = expression.genes_in_class("AVA")
    values = [g["expression"] for g in genes]
    assert values == sorted(values, reverse=True)
    assert min(values) > 0


def test_gene_search(expression):
    assert expression.find_genes("flp-18")[0] == "flp-18"
    assert all("flp-1" in g for g in expression.find_genes("FLP-1"))
    assert expression.find_genes("") == []


def test_gene_across_classes(expression):
    rows = expression.gene_across_classes("flp-18")
    assert len(rows) == len(expression.classes)
    assert expression.gene_across_classes("not-a-gene") is None
