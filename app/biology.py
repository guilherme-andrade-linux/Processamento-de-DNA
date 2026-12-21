"""Regras e cálculos biológicos: leitura, ORFs, transcrição e tradução."""

import re

STOP_DNA = {"TAA", "TAG", "TGA"}

_AA_CODONS = {
    "Phe": "UUU UUC",
    "Leu": "UUA UUG CUU CUC CUA CUG",
    "Ile": "AUU AUC AUA",
    "Met": "AUG",
    "Val": "GUU GUC GUA GUG",
    "Ser": "UCU UCC UCA UCG AGU AGC",
    "Pro": "CCU CCC CCA CCG",
    "Thr": "ACU ACC ACA ACG",
    "Ala": "GCU GCC GCA GCG",
    "Tyr": "UAU UAC",
    "Stop": "UAA UAG UGA",
    "His": "CAU CAC",
    "Gln": "CAA CAG",
    "Asn": "AAU AAC",
    "Lys": "AAA AAG",
    "Asp": "GAU GAC",
    "Glu": "GAA GAG",
    "Cys": "UGU UGC",
    "Trp": "UGG",
    "Arg": "CGU CGC CGA CGG AGA AGG",
    "Gly": "GGU GGC GGA GGG",
}

CODON_TO_AA = {codon: aa for aa, codons in _AA_CODONS.items() for codon in codons.split()}

_SEQ_LINE = re.compile(r"^[ACGTNacgtn\s]+$")


def parse_records(text):
    """Lê texto FASTA ou sequência simples e devolve registos com DNA só A/T/C/G."""
    records, parts, name = [], [], None

    def flush():
        seq = "".join(parts)
        if seq:
            records.append({"name": name or f"Sequência {len(records) + 1}", "sequence": seq})
        parts.clear()

    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith((";", "//")):
            continue
        if line.startswith(">"):
            flush()
            name = line[1:].strip() or None
        elif _SEQ_LINE.match(line):
            seq = re.sub(r"[^ACGT]", "", line.upper())
            if seq:
                parts.append(seq)
    flush()
    return records


def extract_orfs(dna):
    """Divide o DNA em sequências terminadas em códon de paragem (leitura frame 0)."""
    orfs, start = [], 0
    limit = len(dna) - len(dna) % 3
    for i in range(0, limit, 3):
        if dna[i:i + 3] in STOP_DNA:
            if i >= start + 3:
                orfs.append(dna[start:i + 3])
            start = i + 3
    return orfs


def to_rna(orfs):
    return [seq.replace("T", "U") for seq in orfs]


def extract_proteins(rnas):
    """Encontra nas sequências de ARN os trechos AUG ... Stop."""
    proteins = []
    for rna in rnas:
        n, i = len(rna), 0
        while i < n - 2:
            if CODON_TO_AA.get(rna[i:i + 3]) == "Met":
                for j in range(i + 3, n - 2, 3):
                    if CODON_TO_AA.get(rna[j:j + 3]) == "Stop":
                        proteins.append(rna[i:j + 3])
                        i = j + 3
                        break
                else:
                    i += 3
            else:
                i += 1
    return proteins


def translate_rna(rna):
    """Traduz ARN para abreviações de aminoácidos, terminando no primeiro Stop."""
    parts = []
    for i in range(0, len(rna) - 2, 3):
        codon = rna[i:i + 3]
        aa = CODON_TO_AA.get(codon)
        if aa is None:
            parts.append(f"({codon})")
            continue
        parts.append(aa)
        if aa == "Stop":
            break
    return "-".join(parts)


def _percent(value, total):
    return round(value / total * 100, 2) if total else 0.0


def nucleotide_stats(orfs):
    counts = {base: 0 for base in "ATCG"}
    total = 0
    for seq in orfs:
        for base in "ATCG":
            counts[base] += seq.count(base)
        total += len(seq)
    return [
        {"base": base, "count": counts[base], "percent": _percent(counts[base], total)}
        for base in "ATCG"
    ]


def codon_stats(orfs):
    counts = {}
    for seq in orfs:
        for i in range(0, len(seq) - 2, 3):
            codon = seq[i:i + 3]
            counts[codon] = counts.get(codon, 0) + 1
    total = sum(counts.values())
    rows = [
        {
            "codon": codon,
            "aa": CODON_TO_AA.get(codon.replace("T", "U"), "?"),
            "count": count,
            "percent": _percent(count, total),
        }
        for codon, count in counts.items()
    ]
    rows.sort(key=lambda row: (-row["count"], row["codon"]))
    return rows, total


def amino_acid_stats(abbrs):
    counts = {}
    for abbr in abbrs:
        for aa in abbr.split("-"):
            if aa and aa != "Stop" and not aa.startswith("("):
                counts[aa] = counts.get(aa, 0) + 1
    total = sum(counts.values())
    rows = [{"aa": aa, "count": n, "percent": _percent(n, total)} for aa, n in counts.items()]
    rows.sort(key=lambda row: (-row["count"], row["aa"]))
    return rows


def find_repeated(orfs):
    seen = {}
    for index, seq in enumerate(orfs, start=1):
        if seq in seen:
            seen[seq]["count"] += 1
        else:
            seen[seq] = {"first": index, "sequence": seq, "count": 1}
    return [row for row in seen.values() if row["count"] > 1]
