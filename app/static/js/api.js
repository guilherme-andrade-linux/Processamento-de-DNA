// Comunicação com o servidor local.

async function request(url, options) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({ error: "Resposta inválida do servidor." }));
  if (!response.ok) throw new Error(data.error || "O pedido falhou.");
  return data;
}

export function getDatasets() {
  return request("/api/datasets").then((data) => data.datasets);
}

function generate(body) {
  return request("/api/generate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export const generateRandom = (length) => generate({ mode: "random", length });
export const fetchNcbi = (accession) => generate({ mode: "ncbi", accession });

export const getItems = (result, type, offset, limit) =>
  request(`/api/items?result=${encodeURIComponent(result)}&type=${type}&offset=${offset}&limit=${limit}`);

export const search = (result, q, kind) =>
  request(`/api/search?result=${encodeURIComponent(result)}&q=${encodeURIComponent(q)}&kind=${kind}`);

export async function analyze(dataset, onLog) {
  const response = await fetch(`/api/analyze?dataset=${encodeURIComponent(dataset)}`);
  if (!response.ok || !response.body) {
    const data = await response.json().catch(() => ({}));
    throw new Error(data.error || "Não foi possível iniciar a análise.");
  }
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  let payload = null;
  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += value;
    const lines = buffer.split("\n");
    buffer = lines.pop();
    for (const line of lines) {
      if (!line.trim()) continue;
      const event = JSON.parse(line);
      if (event.type === "log") onLog(event.text);
      else if (event.type === "error") throw new Error(event.text);
      else if (event.type === "done") payload = event.payload;
    }
  }
  if (!payload) throw new Error("A análise terminou sem resultados.");
  return payload;
}
