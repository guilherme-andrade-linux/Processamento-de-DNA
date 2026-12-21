"""Fontes de dados: ficheiros em DataSet/, geração aleatória e NCBI E-utilities."""

import random
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

from .biology import parse_records

ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT / "DataSet"
GENERATED_DIR = DATASET_DIR / "Generated"
ALLOWED_SUFFIXES = {".txt", ".fasta", ".fa"}

_NCBI_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
_ACCESSION = re.compile(r"^[A-Za-z0-9_]{1,40}(\.\d+)?$")


def _resolve_dataset(name):
    path = (DATASET_DIR / name).resolve()
    if not path.is_relative_to(DATASET_DIR.resolve()) or not path.is_file():
        raise ValueError("Conjunto de dados não encontrado.")
    if path.suffix.lower() not in ALLOWED_SUFFIXES:
        raise ValueError("Formato não suportado. Usa .txt, .fasta ou .fa.")
    return path


def list_datasets():
    DATASET_DIR.mkdir(exist_ok=True)
    items = []
    for path in sorted(DATASET_DIR.rglob("*")):
        if path.is_file() and path.suffix.lower() in ALLOWED_SUFFIXES:
            rel = path.relative_to(DATASET_DIR).as_posix()
            stat = path.stat()
            items.append({
                "name": rel,
                "label": rel.replace("/", " / "),
                "size": stat.st_size,
                "generated": rel.startswith("Generated/"),
            })
    items.sort(key=lambda item: (item["generated"], item["label"].lower()))
    return items


def load_records(name):
    path = _resolve_dataset(name)
    records = parse_records(path.read_text(encoding="utf-8", errors="ignore"))
    if not records:
        raise ValueError("O ficheiro não contém sequências de ADN válidas (A, T, C, G).")
    return records, path.stat().st_mtime


def _save_generated(filename, header, sequence):
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    lines = [f">{header}"] + [sequence[i:i + 70] for i in range(0, len(sequence), 70)]
    (GENERATED_DIR / filename).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return f"Generated/{filename}"


def generate_random(length=6000):
    length = max(30, min(int(length), 300000))
    sequence = "".join(random.choices("ACGT", k=length))
    stamp = time.strftime("%Y%m%d-%H%M%S")
    name = _save_generated(
        f"random-{stamp}.fasta",
        f"Sequência aleatória com {length} bases",
        sequence,
    )
    return name, [f"Sequência aleatória de {length} bases gerada.", f"Guardada em DataSet/{name}."]


def fetch_ncbi(accession):
    accession = accession.strip()
    if not _ACCESSION.match(accession):
        raise ValueError("Número de acesso inválido. Exemplo: NM_000546.")
    params = urllib.parse.urlencode({
        "db": "nuccore",
        "id": accession,
        "rettype": "fasta",
        "retmode": "text",
        "tool": "proc_dna_web",
    })
    request = urllib.request.Request(f"{_NCBI_URL}?{params}", headers={"User-Agent": "proc_dna_web"})
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            text = response.read(5_000_000).decode("utf-8", errors="ignore")
    except Exception as error:
        raise ValueError(f"Não foi possível obter a sequência do NCBI: {error}") from error
    if not text.lstrip().startswith(">"):
        raise ValueError("O NCBI não devolveu nenhuma sequência para esse acesso.")
    records = parse_records(text)
    if not records:
        raise ValueError("A sequência recebida não tem bases A, T, C, G válidas.")
    header = text.lstrip().splitlines()[0][1:].strip()
    safe = accession.replace(".", "_")
    name = _save_generated(f"ncbi-{safe}.fasta", header, records[0]["sequence"])
    log = [
        f"Pedido ao NCBI E-utilities: {accession}.",
        f"Recebidas {len(records[0]['sequence'])} bases.",
        f"Guardada em DataSet/{name}.",
    ]
    return name, log
