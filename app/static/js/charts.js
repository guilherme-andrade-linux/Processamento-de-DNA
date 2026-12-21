// Gráficos simples em SVG/CSS, sem bibliotecas externas.

import { h } from "./dom.js";

const NS = "http://www.w3.org/2000/svg";
const BASE_COLORS = { A: "#b5532c", T: "#2f7d5b", C: "#c08a2e", G: "#2c6f7d" };

function svg(tag, attrs = {}) {
  const node = document.createElementNS(NS, tag);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  return node;
}

export function donutChart(container, rows, centerLabel = "ADN") {
  const size = 140, radius = 52, stroke = 22;
  const circumference = 2 * Math.PI * radius;
  const chart = svg("svg", { viewBox: `0 0 ${size} ${size}`, "aria-hidden": "true", focusable: "false" });

  let offset = 0;
  for (const row of rows) {
    const length = (row.percent / 100) * circumference;
    const color = BASE_COLORS[row.base] || "#6b8f3f";
    const circle = svg("circle", {
      cx: size / 2, cy: size / 2, r: radius,
      fill: "none", stroke: color, "stroke-width": stroke,
      "stroke-dasharray": `${length} ${circumference - length}`,
      "stroke-dashoffset": -offset,
      transform: `rotate(-90 ${size / 2} ${size / 2})`,
    });
    chart.append(circle);
    offset += length;
  }
  const label = svg("text", {
    x: "50%", y: "54%", "text-anchor": "middle",
    "font-family": "Georgia, serif", "font-size": "18", "font-weight": "600", fill: "#17493a",
  });
  label.textContent = centerLabel;
  chart.append(label);

  const legend = h("ul", { class: "donut-legend" },
    rows.map((row) => h("li", {},
      h("span", { class: "swatch", style: `background:${BASE_COLORS[row.base] || "#6b8f3f"}`, "aria-hidden": "true" }),
      h("strong", { text: row.base }),
      h("span", { class: "percent", text: `${row.percent.toLocaleString("pt-PT", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} %` }),
      h("span", { class: "count", text: `${row.count.toLocaleString("pt-PT")} bases` }),
    )),
  );
  container.replaceChildren(h("div", { class: "donut-wrap" }, chart, legend));
}

export function barChart(container, rows, { labelKey, format, colorFor }) {
  const max = Math.max(...rows.map((row) => row.count), 1);
  const list = h("ul", { class: "bars" },
    rows.map((row) => {
      const width = Math.max((row.count / max) * 100, 1).toFixed(2);
      const color = colorFor ? colorFor(row) : "var(--green-700)";
      return h("li", { class: "bar-row" },
        h("span", { class: "bar-label", text: row[labelKey] }),
        h("span", { class: "bar-track", "aria-hidden": "true" },
          h("span", { class: "bar-fill", style: `width:${width}%;background:${color}` })),
        h("span", { class: "bar-value", text: format(row) }),
      );
    }),
  );
  container.replaceChildren(list);
}
