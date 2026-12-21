"""Executa a análise completa e guarda resultados em memória para consulta."""

import hashlib
import threading
import time
from collections import OrderedDict

from . import biology

_CACHE = OrderedDict()
_CACHE_LIMIT = 3
_LOCK = threading.Lock()


def _result_id(name, mtime):
    raw = f"{name}:{mtime}".encode()
    return hashlib.sha1(raw).hexdigest()[:12]


def analyze(name, records, mtime, log):
    """Analisa os registos, escreve progresso com log() e devolve o resultado."""
    started = time.perf_counter()
    steps = {}
    bases = sum(len(record["sequence"]) for record in records)
    log(f"[1/6] Extrair sequências (ORFs) de {len(records)} registo(s), {bases} bases...")
    t = time.perf_counter()
    orfs = []
    for record in records:
        orfs.extend(biology.extract_orfs(record["sequence"]))
    steps["orfs"] = time.perf_counter() - t
    log(f"      → {len(orfs)} sequências extraídas ({steps['orfs']:.2f}s)")

    log("[2/6] Transcrever ADN para ARN...")
    rnas = biology.to_rna(orfs)
    log(f"      → {len(rnas)} sequências de ARN")

    log("[3/6] Traduzir ARN para proteínas...")
    t = time.perf_counter()
    protein_rnas = biology.extract_proteins(rnas)
    abbrs = [biology.translate_rna(rna) for rna in protein_rnas]
    log(f"      → {len(protein_rnas)} proteínas ({time.perf_counter() - t:.2f}s)")

    log("[4/6] Calcular composição de nucleótidos e frequência de códons...")
    composition = biology.nucleotide_stats(orfs)
    codons, total_codons = biology.codon_stats(orfs)

    log("[5/6] Identificar sequências repetidas...")
    repeats = biology.find_repeated(orfs)
    log(f"      → {len(repeats)} sequência(s) repetida(s)")

    log("[6/6] Preparar dados do painel...")
    lengths = [len(seq) for seq in orfs]
    rid = _result_id(name, mtime)
    payload = {
        "id": rid,
        "source": {"name": name, "records": len(records), "bases": bases},
        "summary": {
            "sequences": len(orfs),
            "proteins": len(protein_rnas),
            "repeated": len(repeats),
            "totalBases": sum(lengths),
            "avgLength": round(sum(lengths) / len(lengths), 1) if lengths else 0,
            "maxLength": max(lengths, default=0),
            "minLength": min(lengths, default=0),
            "totalCodons": total_codons,
        },
        "composition": composition,
        "codons": codons,
        "aminoAcids": biology.amino_acid_stats(abbrs),
        "seqSample": [
            {"index": i, "length": len(seq), "preview": seq[:80] + ("…" if len(seq) > 80 else "")}
            for i, seq in enumerate(orfs[:25], start=1)
        ],
        "repeatSample": repeats[:25],
        "proteinSample": [
            {"index": i, "abbr": abbr, "length": len(abbr.split("-"))}
            for i, abbr in enumerate(abbrs[:25], start=1)
        ],
    }
    result = {
        "payload": payload,
        "orfs": orfs,
        "rnas": rnas,
        "repeats": repeats,
        "proteins": abbrs,
    }
    with _LOCK:
        _CACHE[rid] = result
        _CACHE.move_to_end(rid)
        while len(_CACHE) > _CACHE_LIMIT:
            _CACHE.popitem(last=False)
    log(f"Análise concluída em {time.perf_counter() - started:.2f}s.")
    return result


def get_result(rid):
    with _LOCK:
        return _CACHE.get(rid)


def items(result_id, kind, offset=0, limit=25):
    result = get_result(result_id)
    if result is None:
        raise ValueError("Resultado expirado. Volta a executar a análise.")
    offset = max(0, int(offset))
    limit = max(1, min(int(limit), 100))
    rows = []
    if kind == "sequences":
        chunk = result["orfs"][offset:offset + limit]
        rows = [
            {"index": offset + i + 1, "length": len(seq), "sequence": seq}
            for i, seq in enumerate(chunk)
        ]
        total = len(result["orfs"])
    elif kind == "proteins":
        chunk = result["proteins"][offset:offset + limit]
        rows = [
            {"index": offset + i + 1, "abbr": abbr, "length": len(abbr.split("-"))}
            for i, abbr in enumerate(chunk)
        ]
        total = len(result["proteins"])
    elif kind == "repeated":
        chunk = result["repeats"][offset:offset + limit]
        rows = [{"index": offset + i + 1, **row} for i, row in enumerate(chunk)]
        total = len(result["repeats"])
    else:
        raise ValueError("Tipo de lista desconhecido.")
    return {"total": total, "offset": offset, "limit": limit, "items": rows}


def search(result_id, query, kind):
    result = get_result(result_id)
    if result is None:
        raise ValueError("Resultado expirado. Volta a executar a análise.")
    query = query.strip().upper()
    if not query:
        raise ValueError("Escreve uma sequência para pesquisar.")
    source = result["orfs"] if kind == "dna" else result["rnas"]
    matches, total = [], 0
    for index, seq in enumerate(source, start=1):
        pos = seq.find(query)
        if pos != -1:
            total += 1
            if len(matches) < 50:
                matches.append({"index": index, "position": pos + 1, "value": seq})
    return {"total": total, "query": query, "matches": matches}
