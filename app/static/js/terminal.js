// Terminal pequeno que mostra o progresso real da análise.

import { clear, h } from "./dom.js";

export function createTerminal(node) {
  function line(text, kind) {
    node.append(h("span", { class: `term-line term-${kind}`, text }));
    node.scrollTop = node.scrollHeight;
  }
  return {
    clear: () => clear(node),
    command: (text) => line(`$ ${text}`, "cmd"),
    log: (text) => line(text, "out"),
    ok: (text) => line(`✓ ${text}`, "ok"),
    error: (text) => line(`✗ ${text}`, "err"),
  };
}
