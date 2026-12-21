// Painel: separadores, estatísticas, gráficos, tabelas e pesquisa.

import { clear, fmtInt, fmtPct, h } from "./dom.js";
import { search } from "./api.js";
import { barChart, donutChart } from "./charts.js";
import { paginatedTable, repeatsTable } from "./tables.js";

const $ = (id) => document.getElementById(id);

function activateTab(tab, focus = false) {
  const tabs = [...document.querySelectorAll('[role="tab"]')];
  for (const item of tabs) {
    const selected = item === tab;
    item.setAttribute("aria-selected", String(selected));
    item.tabIndex = selected ? 0 : -1;
    $(item.getAttribute("aria-controls")).hidden = !selected;
  }
  if (focus) tab.focus();
}

export function initTabs() {
  const tabs = [...document.querySelectorAll('[role="tab"]')];
  tabs.forEach((tab, index) => {
    tab.addEventListener("click", () => activateTab(tab));
    tab.addEventListener("keydown", (event) => {
      const moves = { ArrowRight: 1, ArrowLeft: -1, Home: -index, End: tabs.length - 1 - index };
      if (!(event.key in moves)) return;
      event.preventDefault();
      activateTab(tabs[(index + moves[event.key] + tabs.length) % tabs.length], true);
    });
  });
}

function stat(label, value, unit) {
  return h("div", {},
    h("dt", { text: label }),
    h("dd", {}, value, unit ? h("small", { text: ` ${unit}` }) : null),
  );
}

export function resetDashboard() {
  $("dashboard").hidden = true;
  $("empty").hidden = false;
  $("result-name").textContent = "";
  clear($("search-results"));
  $("search-form").reset();
}

export function renderDashboard(payload) {
  const s = payload.summary;
  $("stats").replaceChildren(
    stat("Sequências extraídas", fmtInt(s.sequences)),
    stat("Proteínas", fmtInt(s.proteins)),
    stat("Sequências repetidas", fmtInt(s.repeated)),
    stat("Bases extraídas", fmtInt(s.totalBases)),
    stat("Comprimento médio", s.avgLength.toLocaleString("pt-PT"), "bases"),
    stat("Códons totais", fmtInt(s.totalCodons)),
  );

  donutChart($("donut"), payload.composition);
  barChart($("aa-chart"), payload.aminoAcids.slice(0, 10), {
    labelKey: "aa",
    format: (row) => `${fmtPct(row.percent)} · ${fmtInt(row.count)}`,
    colorFor: () => "var(--ochre)",
  });
  barChart($("codon-chart"), payload.codons.slice(0, 12), {
    labelKey: "codon",
    format: (row) => `${fmtPct(row.percent)} · ${fmtInt(row.count)}`,
    colorFor: (row) => (row.aa === "Stop" ? "var(--terracotta)" : "var(--green-700)"),
  });

  const codonRows = payload.codons.map((row, i) => h("tr", {},
    h("td", { class: "num", text: i + 1 }),
    h("td", { class: "seq-cell", text: row.codon }),
    h("td", { text: row.aa }),
    h("td", { class: "num", text: fmtInt(row.count) }),
    h("td", { class: "num", text: `${row.percent.toLocaleString("pt-PT", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} %` }),
  ));
  $("codon-table").replaceChildren(h("table", {},
    h("caption", { class: "sr-only", text: "Frequência de todos os códons" }),
    h("thead", {}, h("tr", {},
      h("th", { scope: "col", text: "#" }),
      h("th", { scope: "col", text: "Códon" }),
      h("th", { scope: "col", text: "Aminoácido" }),
      h("th", { scope: "col", text: "Frequência" }),
      h("th", { scope: "col", text: "Percentagem" }))),
    h("tbody", {}, codonRows),
  ));

  paginatedTable($("sequences-table"), {
    result: payload.id,
    type: "sequences",
    columns: ["#", "Comprimento (bases)", "Sequência"],
    pageSize: 15,
    caption: "Sequências extraídas",
    renderRow: (row) => h("tr", {},
      h("td", { class: "num", text: fmtInt(row.index) }),
      h("td", { class: "num", text: fmtInt(row.length) }),
      h("td", { class: "seq-cell", text: row.sequence }),
    ),
  });
  repeatsTable($("repeats-table"), payload);

  paginatedTable($("proteins-table"), {
    result: payload.id,
    type: "proteins",
    columns: ["#", "Nº aminoácidos", "Proteína (abreviações)"],
    pageSize: 15,
    caption: "Proteínas traduzidas",
    renderRow: (row) => h("tr", {},
      h("td", { class: "num", text: fmtInt(row.index) }),
      h("td", { class: "num", text: fmtInt(row.length) }),
      h("td", { class: "seq-cell", text: row.abbr }),
    ),
  });

  clear($("search-results"));
  activateTab($("tab-resumo"));
}

function markedSequence(value, query) {
  const pos = value.indexOf(query);
  if (pos === -1) return h("p", { class: "seq-cell", text: value });
  return h("p", { class: "seq-cell" },
    value.slice(0, pos),
    h("mark", { text: value.slice(pos, pos + query.length) }),
    value.slice(pos + query.length),
  );
}

export function bindSearch(getResult) {
  const form = $("search-form");
  const results = $("search-results");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const result = getResult();
    const query = $("search-query").value.trim();
    if (!result || !query) return;
    const kind = new FormData(form).get("search-kind");
    const button = form.querySelector("button");
    button.disabled = true;
    results.replaceChildren(h("p", { class: "empty-note", text: "A pesquisar…" }));
    try {
      const data = await search(result.id, query, kind);
      const label = kind === "dna" ? "ADN" : "ARN";
      if (!data.total) {
        results.replaceChildren(h("p", { class: "empty-note", text: `Nenhuma sequência de ${label} contém "${data.query}".` }));
        return;
      }
      const nodes = [h("p", { class: "empty-note", text: `${fmtInt(data.total)} correspondência(s) para "${data.query}" em ${label}.` })];
      for (const match of data.matches) {
        nodes.push(h("article", { class: "search-result" },
          h("header", { text: `Sequência #${fmtInt(match.index)} · posição ${fmtInt(match.position)}` }),
          markedSequence(match.value, data.query),
        ));
      }
      if (data.total > data.matches.length) {
        nodes.push(h("p", { class: "empty-note", text: `A mostrar as primeiras ${data.matches.length} correspondências.` }));
      }
      results.replaceChildren(...nodes);
    } catch (error) {
      results.replaceChildren(h("p", { class: "error-text", role: "alert", text: error.message }));
    } finally {
      button.disabled = false;
    }
  });
}
