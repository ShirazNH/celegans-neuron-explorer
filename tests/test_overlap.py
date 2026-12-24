"""Tests for the chemical vs functional comparison (Venn diagram)."""

from overlap import overlap


def test_aval_downstream_regions(wiring, functional):
    o = overlap(wiring, functional, "AVAL", "stimulated")
    assert o["available"]
    assert o["both"] == ["AVEL"]
    # all 9 significant responses are accounted for: 8 compared + AWCON left out
    assert len(o["both"]) + len(o["functional_only"]) + len(o["awc_left_out"]) == 9
    assert o["awc_left_out"] == ["AWCON"]


def test_regions_do_not_overlap(wiring, functional):
    for role in ("stimulated", "responding"):
        o = overlap(wiring, functional, "AVAL", role)
        both, f_only, c_only, left = (set(o[k]) for k in ("both", "functional_only", "chemical_only", "left_out"))
        assert not (both & f_only) and not (both & c_only) and not (f_only & c_only)
        assert not (left & (both | c_only))


def test_chemical_partners_all_accounted_for(wiring, functional):
    o = overlap(wiring, functional, "AVAL", "stimulated")
    chemical_out = {c["partner"] for c in wiring.partners("AVAL", "hermaphrodite")
                    if c["direction"] == "out" and c["partner"] != "AVAL"}
    assert set(o["both"]) | set(o["chemical_only"]) | set(o["left_out"]) == chemical_out


def test_untested_partner_is_left_out_not_chemical_only(wiring, functional):
    o = overlap(wiring, functional, "AVAL", "stimulated")
    [result] = functional.responses("AVAL", "stimulated")
    untested = {r["partner"] for r in result["rows"] if r["status"] == "not tested"}
    assert not (untested & set(o["chemical_only"]))


def test_upstream_uses_incoming_synapses(wiring, functional):
    o = overlap(wiring, functional, "AVAL", "responding")
    assert "ASHL" in o["both"]  # ASHL -> AVAL synapse, and stimulating ASHL makes AVAL respond
    assert wiring.weight("ASHL", "AVAL", "chemical", "hermaphrodite") > 0


def test_not_available_cases(wiring, functional):
    assert not overlap(wiring, functional, "CEMDL", "stimulated")["available"]
    assert not overlap(wiring, functional, "AWCL", "stimulated")["available"]
