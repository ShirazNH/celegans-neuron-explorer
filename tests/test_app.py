"""Web page tests: run the app without a browser and check what it shows."""

import csv
import io
import json
import re


def page(client, url):
    response = client.get(url)
    assert response.status_code == 200, url
    return response.get_data(as_text=True)


def read_csv(client, url):
    response = client.get(url)
    assert response.status_code == 200, url
    assert response.mimetype == "text/csv"
    return list(csv.DictReader(io.StringIO(response.get_data(as_text=True))))


def test_home_page_has_big_search(client):
    html = page(client, "/")
    assert "Find a neuron" in html
    assert 'class="hero"' in html and 'name="q"' in html


def test_search_neuron_redirects_to_its_page(client):
    response = client.get("/?q=aval")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/neuron/AVAL")


def test_search_class_lists_members(client):
    html = page(client, "/?q=AVA")
    assert "/neuron/AVAL" in html and "/neuron/AVAR" in html


def test_search_unknown(client):
    assert "No neuron called" in page(client, "/?q=NOTANEURON")


def test_unknown_neuron_page_is_404(client):
    assert client.get("/neuron/NOTANEURON").status_code == 404


def test_aval_page_has_all_three_sections(client):
    html = page(client, "/neuron/AVAL")
    assert "Connectivity" in html and "Gene expression" in html and "Functional connectivity" in html
    assert "<strong>9</strong> significant responses" in html
    assert "<strong>152</strong> tested neurons" in html
    assert "flp-18" in html


def test_aval_page_compares_pvcl(client):
    html = page(client, "/neuron/AVAL")
    assert re.search(r"PVCL</a></td><td class=\"num\">21</td><td class=\"num\">8</td>", html)


def test_aval_graph_data(client):
    html = page(client, "/neuron/AVAL")
    data = json.loads(re.search(r'<script id="graph-data" type="application/json">(.*?)</script>', html, re.S).group(1))
    edge = {(e["sex"], e["source"], e["target"], e["direction"]): e["weight"] for e in data["edges"]}
    assert edge[("hermaphrodite", "AVAL", "PVCL", "out")] == 21
    assert edge[("male", "AVAL", "PVCL", "out")] == 8
    assert all(e["weight"] > 0 for e in data["edges"])


def test_male_only_neuron_says_what_is_missing(client):
    html = page(client, "/neuron/CEMDL")
    assert "CEMDL is not in the hermaphrodite wiring data" in html
    assert "CEMDL is not in CeNGEN" in html
    assert "was not in the functional connectivity experiment" in html


def test_missing_pairs_say_not_in_data(client):
    html = page(client, "/neuron/AVAL")
    assert "not in data" in html


def test_awc_shows_on_and_off(client):
    html = page(client, "/neuron/AWCL")
    assert "Recorded as AWCON" in html and "Recorded as AWCOF" in html
    assert "Class AWC_ON" in html and "Class AWC_OFF" in html


def test_dd_neuron_uses_vd_dd_class(client):
    assert "Class VD_DD" in page(client, "/neuron/DD01")


def test_gene_search(client):
    html = page(client, "/neuron/AVAL?gene=flp-18")
    assert "9159.3" in html
    assert "No gene in CeNGEN matches" in page(client, "/neuron/AVAL?gene=zzzz")


def test_class_members_shown(client):
    html = page(client, "/neuron/AVAL")
    assert 'href="/neuron/AVAR"' in html


def test_wiring_csv(client):
    rows = read_csv(client, "/neuron/AVAL/wiring.csv")
    pvc = next(r for r in rows if r["partner"] == "PVCL" and r["connection"] == "out")
    assert (pvc["hermaphrodite"], pvc["male"]) == ("21", "8")
    # missing values are NA, never 0
    assert any(r["hermaphrodite"] == "NA" for r in rows)


def test_functional_csv(client):
    rows = read_csv(client, "/neuron/AVAL/functional-stimulated.csv")
    assert sum(r["result"] == "significant" for r in rows) == 9
    assert sum(r["result"] != "not tested" for r in rows) == 152
    assert all(r["q"] == "NA" for r in rows if r["result"] == "not tested")


def test_expression_csv(client):
    rows = read_csv(client, "/neuron/AVAL/expression-AVA.csv")
    flp18 = next(r for r in rows if r["gene"] == "flp-18")
    assert round(float(flp18["expression"])) == 9159


def test_bad_csv_requests_are_404(client):
    assert client.get("/neuron/AVAL/nonsense.csv").status_code == 404
    assert client.get("/neuron/AVAL/expression-AVB.csv").status_code == 404


def test_availability_box(client):
    html = page(client, "/neuron/AVAL")
    assert "Data available for AVAL" in html
    assert "✓ Yes, class AVA" in html
    male_only = page(client, "/neuron/CEMDL")
    assert male_only.count("✗ Not in this dataset") == 3  # hermaphrodite wiring, expression, functional


def test_overlap_section(client):
    html = page(client, "/neuron/AVAL")
    assert 'id="overlap"' in html
    assert "AVAL → other neurons" in html and "Other neurons → AVAL" in html
    assert "Both: AVEL" in html  # hover text of the overlap region
    assert "AWCON left out" in html


def test_overlap_not_available_explains_why(client):
    html = page(client, "/neuron/CEMDL")
    assert "Not shown: CEMDL is not in the hermaphrodite wiring data." in html
