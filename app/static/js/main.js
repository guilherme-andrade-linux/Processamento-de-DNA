// Arranque da aplicação: ligações de UI e fluxo de análise.

import { analyze, fetchNcbi, generateRandom, getDatasets } from "./api.js";
import { fmtInt, fmtSize } from "./dom.js";
import { bindSearch, initTabs, renderDashboard, resetDashboard } from "./dashboard.js";
import { createTerminal } from "./terminal.js";

const $ = (id) => document.getElementById(id);
const els = {
  select: $("dataset"),
  run: $("run"),
  status: $("status"),
  resultName: $("result-name"),
};

const term = createTerminal($("terminal"));
let busy = false;
let currentResult = null;

function updateRunButton() {
  els.run.disabled = busy || !els.select.value;
  els.run.querySelector(".btn-label").textContent = busy ? "A executar…" : "Executar análise";
}

function setBusy(value) {
  busy = value;
  updateRunButton();
}

async function loadDatasets(selected) {
  const list = await getDatasets();
  els.select.replaceChildren(
    ...list.map((item) => new Option(`${item.label} (${fmtSize(item.size)})`, item.name)),
  );
  if (selected && list.some((item) => item.name === selected)) els.select.value = selected;
  updateRunButton();
}

async function runAnalysis(name) {
  if (!name || busy) return;
  setBusy(true);
  els.status.textContent = `A analisar "${name}"…`;
  term.command(`analisar "${name}"`);
  currentResult = null;
  resetDashboard();
  try {
    const payload = await analyze(name, (text) => term.log(text));
    currentResult = payload;
    renderDashboard(payload);
    $("empty").hidden = true;
    $("dashboard").hidden = false;
    els.resultName.textContent = `${payload.source.name} · ${fmtInt(payload.source.records)} registo(s) · ${fmtInt(payload.source.bases)} bases`;
    els.status.textContent = `Análise concluída · ${fmtInt(payload.summary.sequences)} sequências extraídas.`;
    term.ok("Dashboard atualizado.");
  } catch (error) {
    term.error(error.message);
    els.status.textContent = `Erro: ${error.message}`;
  } finally {
    setBusy(false);
  }
}

async function generate(mode) {
  if (busy) return;
  setBusy(true);
  let data;
  try {
    if (mode === "random") {
      const length = $("random-length").value;
      term.command(`gerar-aleatoria --comprimento ${length}`);
      data = await generateRandom(length);
    } else {
      const accession = $("ncbi-accession").value.trim();
      term.command(`obter-ncbi --acesso ${accession}`);
      data = await fetchNcbi(accession);
    }
    data.log.forEach((line) => term.ok(line));
    await loadDatasets(data.dataset);
    setBusy(false);
    await runAnalysis(data.dataset);
  } catch (error) {
    term.error(error.message);
    els.status.textContent = `Erro: ${error.message}`;
    setBusy(false);
  }
}

async function start() {
  initTabs();
  bindSearch(() => currentResult);
  $("clear-terminal").addEventListener("click", () => term.clear());
  els.select.addEventListener("change", updateRunButton);
  els.run.addEventListener("click", () => runAnalysis(els.select.value));
  $("form-random").addEventListener("submit", (event) => {
    event.preventDefault();
    generate("random");
  });
  $("form-ncbi").addEventListener("submit", (event) => {
    event.preventDefault();
    generate("ncbi");
  });
  term.command("iniciar aplicação");
  try {
    await loadDatasets();
    term.ok(`DataSet/ carregado (${els.select.options.length} conjunto(s) de dados).`);
  } catch (error) {
    term.error(error.message);
    els.status.textContent = `Erro: ${error.message}`;
  }
}

start();
