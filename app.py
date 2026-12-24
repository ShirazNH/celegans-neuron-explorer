"""The web application: run `python app.py` and open http://127.0.0.1:5000.

This file only builds web pages. Reading the data is done by wiring.py,
functional.py and expression.py.
"""

import argparse
import csv
import io
import threading
import webbrowser

from flask import Flask, Response, abort, redirect, render_template, request, url_for

import download
from expression import Expression
from functional import Functional
from names import class_members, find_neurons
from overlap import overlap
from wiring import SEXES, Wiring

STATUS_ORDER = {"significant": 0, "not significant": 1, "tested, no q-value": 2}


def create_app(wiring, functional, expression):
    app = Flask(__name__)
    all_names = sorted(wiring.all_names())
    known = set(all_names)

    @app.route("/")
    def index():
        query = request.args.get("q", "").strip()
        matches = find_neurons(query, all_names) if query else []
        if len(matches) == 1:
            return redirect(url_for("neuron_page", name=matches[0]))
        return render_template("index.html", query=query, matches=matches)

    @app.route("/neuron/<name>")
    def neuron_page(name):
        if name not in known:
            abort(404)
        page = neuron_data(name)
        page["gene_query"] = request.args.get("gene", "").strip()
        page["gene_results"] = gene_search(page["gene_query"], page["classes"])
        return render_template("neuron.html", **page)

    @app.route("/neuron/<name>/<table>.csv")
    def download_csv(name, table):
        """Download one table of a neuron page. Missing values are written as NA."""
        if name not in known:
            abort(404)
        if table == "wiring":
            header = ["partner", "connection", "hermaphrodite", "male"]
            rows = [[r["partner"], r["direction"], na(r["hermaphrodite"]), na(r["male"])]
                    for r in wiring.compare(name)]
        elif table in ("functional-stimulated", "functional-responding"):
            role = table.split("-")[1]
            other = "responding_neuron" if role == "stimulated" else "stimulated_neuron"
            header = ["recorded_as", other, "result", "q", "mean_dFF", "trials"]
            rows = [[res["recorded_as"], r["partner"], r["status"], na(r["q"]), na(r["dff"]), r["trials"]]
                    for res in functional.responses(name, role) for r in res["rows"]]
        elif table.startswith("expression-") and table[11:] in expression.classes_for(name):
            header = ["gene", "wormbase_id", "expression"]
            rows = [[g["gene"], g["wormbase_id"], g["expression"]]
                    for g in expression.genes_in_class(table[11:])]
        else:
            abort(404)
        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
        return Response(out.getvalue(), mimetype="text/csv", headers={
            "Content-Disposition": f'attachment; filename="{name}_{table}.csv"'})

    def neuron_data(name):
        present = {sex: wiring.has_neuron(name, sex) for sex in SEXES}
        comparison = wiring.compare(name)
        classes = expression.classes_for(name)
        return {
            "name": name,
            "all_names": known,
            "present": present,
            "class_members": class_members(name, all_names),
            "comparison": comparison,
            "graph": graph_data(name, comparison),
            "stimulated": sorted_responses(functional.responses(name, "stimulated")),
            "responding": sorted_responses(functional.responses(name, "responding")),
            "classes": classes,
            "genes": {c: expression.genes_in_class(c) for c in classes},
            "overlap_down": overlap(wiring, functional, name, "stimulated"),
            "overlap_up": overlap(wiring, functional, name, "responding"),
        }

    def graph_data(name, comparison):
        """Nodes and edges for the two side-by-side maps."""
        partners = sorted({row["partner"] for row in comparison} - {name})
        nodes = [{"id": name, "center": True,
                  **{sex: wiring.has_neuron(name, sex) for sex in SEXES}}]
        nodes += [{"id": p, "center": False,
                   **{sex: wiring.has_neuron(p, sex) for sex in SEXES}}
                  for p in partners]
        edges = []
        for row in comparison:
            for sex in SEXES:
                if row[sex]:
                    source, target = ((row["partner"], name) if row["direction"] == "in"
                                      else (name, row["partner"]))
                    edges.append({"sex": sex, "source": source, "target": target,
                                  "direction": row["direction"], "weight": row[sex]})
        return {"nodes": nodes, "edges": edges}

    def sorted_responses(results):
        for result in results:
            tested = [r for r in result["rows"] if r["status"] != "not tested"]
            result["tested_rows"] = sorted(
                tested, key=lambda r: (STATUS_ORDER[r["status"]], r["q"] if r["q"] is not None else 2))
            result["untested"] = [r["partner"] for r in result["rows"] if r["status"] == "not tested"]
        return results

    def gene_search(text, classes):
        """Matching genes, with their value in this neuron's class(es)."""
        if not text:
            return None
        found = expression.find_genes(text)
        return {
            "genes": [{"gene": g,
                       "values": {c: float(expression.values.loc[g, c]) for c in classes},
                       "top": expression.gene_across_classes(g)[:5]}
                      for g in found],
        }

    return app


def na(value):
    """Write missing values as NA, never as 0."""
    return "NA" if value is None else value


def main():
    parser = argparse.ArgumentParser(description="C. elegans Neuron Explorer")
    parser.add_argument("--port", type=int, default=5000, help="port to serve on (default 5000)")
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser tab")
    args = parser.parse_args()

    download.download_all()
    print("Loading data ...", flush=True)
    wiring = Wiring(download.WIRING_FILE)
    functional = Functional(download.FUNCTIONAL_FILE, wiring.all_names())
    expression = Expression(download.EXPRESSION_FILE)
    app = create_app(wiring, functional, expression)
    url = f"http://127.0.0.1:{args.port}"
    print(f"\nReady: open {url} in your browser.")
    print("Keep this window open while you use the app. Press Ctrl+C here to stop it.\n", flush=True)
    if not args.no_browser:
        # Open the browser a moment after the server starts.
        threading.Timer(1.5, webbrowser.open, args=[url]).start()
    app.run(host="127.0.0.1", port=args.port)


if __name__ == "__main__":
    main()
