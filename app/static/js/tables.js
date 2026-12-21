// Tabelas com paginação e lista de sequências repetidas.

import { fmtInt, h } from "./dom.js";
import { getItems } from "./api.js";

export function paginatedTable(container, { result, type, columns, pageSize, renderRow, caption }) {
  const tbody = h("tbody");
  const table = h("table", {},
    h("caption", { class: "sr-only", text: caption }),
    h("thead", {}, h("tr", {}, columns.map((col) => h("th", { scope: "col", text: col })))),
    tbody,
  );
  const info = h("span", { class: "pager-info", "aria-live": "polite" });
  let page = 0;

  async function go(nextPage) {
    const data = await getItems(result, type, nextPage * pageSize, pageSize);
    page = nextPage;
    const pages = Math.max(1, Math.ceil(data.total / pageSize));
    tbody.replaceChildren(...data.items.map(renderRow));
    info.textContent = `Página ${page + 1} de ${pages} · ${fmtInt(data.total)} no total`;
    prev.disabled = page === 0;
    next.disabled = page >= pages - 1;
  }

  const prev = h("button", { type: "button", class: "btn btn-small", text: "← Anterior", onclick: () => go(page - 1).catch(showError) });
  const next = h("button", { type: "button", class: "btn btn-small", text: "Seguinte →", onclick: () => go(page + 1).catch(showError) });

  function showError(error) {
    tbody.replaceChildren(h("tr", {}, h("td", { colspan: columns.length, class: "error-text", text: error.message })));
  }

  container.replaceChildren(h("div", { class: "table-scroll" }, table), h("div", { class: "pager" }, prev, info, next));
  go(0).catch(showError);
}

export function repeatsTable(container, payload) {
  const total = payload.summary.repeated;
  if (!total) {
    container.replaceChildren(h("p", { class: "empty-note", text: "Nenhuma sequência repetida encontrada." }));
    return;
  }
  const rows = payload.repeatSample.map((row) => h("tr", {},
    h("td", { class: "num", text: fmtInt(row.first) }),
    h("td", { class: "seq-cell", text: row.sequence }),
    h("td", { class: "num", text: `${fmtInt(row.count)}×` }),
  ));
  const table = h("table", {},
    h("caption", { class: "sr-only", text: "Sequências repetidas" }),
    h("thead", {}, h("tr", {},
      h("th", { scope: "col", text: "Primeira aparição" }),
      h("th", { scope: "col", text: "Sequência" }),
      h("th", { scope: "col", text: "Repetições" }))),
    h("tbody", {}, rows),
  );
  const nodes = [h("div", { class: "table-scroll" }, table)];
  if (total > payload.repeatSample.length) {
    nodes.push(h("p", { class: "empty-note", text: `A mostrar as primeiras ${payload.repeatSample.length} de ${fmtInt(total)} sequências repetidas.` }));
  }
  container.replaceChildren(...nodes);
}
