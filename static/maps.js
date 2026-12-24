// Draws the two side-by-side wiring maps with Cytoscape.js.
// Partners sit in the same place in both maps so the sexes can be compared.
(function () {
  const data = JSON.parse(document.getElementById("graph-data").textContent);
  const boxes = document.querySelectorAll(".map");
  if (typeof cytoscape === "undefined") {
    boxes.forEach(b => b.innerHTML = '<p class="map-error">The map library could not be loaded (it needs an internet connection). The tables below show the same data.</p>');
    return;
  }

  const css = getComputedStyle(document.documentElement);
  const color = name => css.getPropertyValue(name).trim();
  const colors = { out: color("--out"), in: color("--in"), gap: color("--gap") };

  // Fixed circle positions: the centre neuron in the middle, partners around it.
  const partners = data.nodes.filter(n => !n.center);
  const radius = Math.max(170, partners.length * 11);
  const position = {};
  data.nodes.forEach(n => { if (n.center) position[n.id] = { x: 0, y: 0 }; });
  partners.forEach((n, i) => {
    const angle = (2 * Math.PI * i) / partners.length - Math.PI / 2;
    position[n.id] = { x: radius * Math.cos(angle), y: radius * Math.sin(angle) };
  });

  const maps = [];
  boxes.forEach(box => {
    const sex = box.dataset.sex;
    const elements = data.nodes.map(n => ({
      data: { id: n.id, label: n.id, present: n[sex] ? "yes" : "no", center: n.center ? "yes" : "no" },
      position: position[n.id],
    })).concat(data.edges.filter(e => e.sex === sex).map((e, i) => ({
      data: { id: sex + i, source: e.source, target: e.target, direction: e.direction,
              weight: e.weight, width: 1 + Math.log2(e.weight) },
    })));

    const cy = cytoscape({
      container: box,
      elements: elements,
      layout: { name: "preset", fit: true, padding: 30 },
      style: [
        { selector: "node", style: {
            "label": "data(label)", "font-size": 13, "color": color("--text"),
            "text-valign": "center", "text-halign": "center",
            "width": 44, "height": 44, "background-color": color("--card"),
            "border-width": 1.5, "border-color": color("--text-2") } },
        { selector: "node[center = 'yes']", style: {
            "width": 62, "height": 62, "font-size": 15, "font-weight": "bold", "border-width": 3, "border-color": color("--text") } },
        { selector: "node[present = 'no']", style: {
            "border-style": "dashed", "border-color": color("--absent"), "color": color("--absent"),
            "background-opacity": 0 } },
        { selector: "edge", style: {
            "width": "data(width)", "curve-style": "bezier", "opacity": 0.85,
            "target-arrow-shape": "triangle", "arrow-scale": 0.9 } },
        { selector: "edge[direction = 'out']", style: { "line-color": colors.out, "target-arrow-color": colors.out } },
        { selector: "edge[direction = 'in']", style: { "line-color": colors.in, "target-arrow-color": colors.in } },
        { selector: "edge[direction = 'gap']", style: {
            "line-color": colors.gap, "line-style": "dashed", "target-arrow-shape": "none" } },
        { selector: ".hidden", style: { "display": "none" } },
      ],
    });

    cy.on("tap", "node", evt => {
      const id = evt.target.id();
      if (id !== data.nodes.find(n => n.center).id) window.location = "/neuron/" + encodeURIComponent(id);
    });
    // Tooltip-style title on hover: name and connection weights.
    cy.on("mouseover", "edge", evt => {
      const e = evt.target.data();
      box.title = `${e.source} → ${e.target}: ${e.weight} (${e.direction === "gap" ? "gap junction" : "chemical"})`;
    });
    cy.on("mouseover", "node", evt => {
      const n = evt.target;
      const parts = n.connectedEdges().map(e => `${e.data("direction")} ${e.data("weight")}`);
      box.title = n.data("present") === "no" ? `${n.id()}: not in ${sex} data` : `${n.id()}: ${parts.join(", ") || "no connection"}`;
    });
    cy.on("mouseout", () => { box.title = ""; });
    maps.push(cy);
  });

  // Weight filter: hide weak edges, then hide partners left with no edges in any map.
  const slider = document.getElementById("min-weight");
  const label = document.getElementById("min-weight-value");
  function applyFilter() {
    const min = Number(slider.value);
    label.textContent = min;
    const visible = new Set();
    maps.forEach(cy => cy.edges().forEach(e => {
      const show = e.data("weight") >= min;
      e.toggleClass("hidden", !show);
      if (show) { visible.add(e.data("source")); visible.add(e.data("target")); }
    }));
    maps.forEach(cy => cy.nodes().forEach(n => {
      n.toggleClass("hidden", n.data("center") !== "yes" && !visible.has(n.id()));
    }));
  }
  slider.addEventListener("input", applyFilter);
})();
