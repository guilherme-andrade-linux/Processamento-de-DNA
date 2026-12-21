# bibliotecas
import json
import re
import os

# Tipos de início e fim
tipos_inicio = [
    "TTT", "TTC", "TTA", "TTG", "CTT", "CTC", "CTA", "CTG",
    "ATT", "ATC", "ATA", "ATG", "GTT", "GTC", "GTA", "GTG",
    "TCT", "TCC", "TCA", "TCG", "CCT", "CCC", "CCA", "CCG",
    "ACT", "ACC", "ACA", "ACG", "GCT", "GCC", "GCA", "GCG",
    "TAT", "TAC", "CAT", "CAC", "CAA", "CAG", "AAT", "AAC",
    "AAA", "AAG", "GAT", "GAC", "GAA", "GAG", "TGT", "TGC",
    "TGG", "CGT", "CGC", "CGA", "CGG", "AGT", "AGC", "AGA",
    "AGG", "GGT", "GGC", "GGA", "GGG"
]
tipos_fim = ["TAA", "TAG", "TGA"]
codonPAminoacido = {
    # Aminoácidos
    "UUU": "Phe", "UUC": "Phe",  # Fenilalanina
    "UUA": "Leu", "UUG": "Leu", "CUU": "Leu", "CUC": "Leu", "CUA": "Leu", "CUG": "Leu",  # Leucina
    "AUU": "Ile", "AUC": "Ile", "AUA": "Ile",  # Isoleucina
    "AUG": "Met",  # Metionina (Códon de início)
    "GUU": "Val", "GUC": "Val", "GUA": "Val", "GUG": "Val",  # Valina
    "UCU": "Ser", "UCC": "Ser", "UCA": "Ser", "UCG": "Ser",  # Serina
    "CCU": "Pro", "CCC": "Pro", "CCA": "Pro", "CCG": "Pro",  # Prolina
    "ACU": "Thr", "ACC": "Thr", "ACA": "Thr", "ACG": "Thr",  # Treonina
    "GCU": "Ala", "GCC": "Ala", "GCA": "Ala", "GCG": "Ala",  # Alanina
    "UAU": "Tyr", "UAC": "Tyr",  # Tirosina
    "UAA": "Stop", "UAG": "Stop", "UGA": "Stop",  # Códons de parada
    "CAU": "His", "CAC": "His",  # Histidina
    "CAA": "Gln", "CAG": "Gln",  # Glutamina
    "AAU": "Asn", "AAC": "Asn",  # Asparagina
    "AAA": "Lys", "AAG": "Lys",  # Lisina
    "GAU": "Asp", "GAC": "Asp",  # Ácido Aspártico
    "GAA": "Glu", "GAG": "Glu",  # Ácido Glutâmico
    "UGU": "Cys", "UGC": "Cys",  # Cisteína
    "UGG": "Trp",  # Triptofano
    "CGU": "Arg", "CGC": "Arg", "CGA": "Arg", "CGG": "Arg", "AGA": "Arg", "AGG": "Arg",  # Arginina
    "AGU": "Ser", "AGC": "Ser",  # Serina
    "GGU": "Gly", "GGC": "Gly", "GGA": "Gly", "GGG": "Gly"  # Glicina
}

# metodos
def processar(nf, tipos_inicio, tipos_fim, ig=2):
    sequencias = []
    try:
        with open(nf, 'r') as ficheiro:
            # Ignorar as primeiras linhas
            if ig != 0 :
                for ç in range(ig):
                    next(ficheiro, None)
            
            # ler o ficheiro + organisar-lo
            dna = ''.join([linha.strip() for linha in ficheiro]).upper()
        
        comprimentoDNA = len(dna)
        
        
        i = 0
        while i < comprimentoDNA - 2:  # -2 para evitar erros
            codon_atual = dna[i:i+3]
            if codon_atual in tipos_inicio:
                inicio = i
                encontrado_fim = False
                # Procurar o próximo codão de fim após o início encontrado
                for j in range(i + 3, comprimentoDNA - 2, 3):
                    codon_fim = dna[j:j+3]
                    if codon_fim in tipos_fim:
                        fim = j + 3
                        sequencia = dna[inicio:fim]
                        sequencias.append(sequencia)
                        i = fim  # Avançar o índice para após o fim encontrado
                        encontrado_fim = True
                        break
                if not encontrado_fim:
                    # Se não encontrar um codão de fim, avançar o índice para evitar loop infinito
                    i += 3
            else:
                i += 1
            
    except FileNotFoundError:
        print(f"Erro: O ficheiro '{nf}' não foi encontrado.")
    except Exception as e:
        print(f"Ocorreu um erro durante o processamento: {e}")
    
    return sequencias

def contarSeq(dna, tamanho=3):
    dnaF = re.sub(r'[^ATCG]', '', dna)  # Filtrar apenas nucleotídeos válidos
    total_codons = len(dnaF) // tamanho

    frequencias = {}
    for i in range(0, len(dnaF) - tamanho + 1, tamanho):
        codon = dnaF[i:i + tamanho]
        if len(codon) == tamanho:
            frequencias[codon] = frequencias.get(codon, 0) + 1

    # Calcular presentagem
    for codon in frequencias:
        frequencias[codon] = {
            "frequencia": frequencias[codon],
            "precentagem": (frequencias[codon] / total_codons) * 100
        }

    return frequencias

def contarSeq2(dna, tamanho=3):
    # Filtrar apenas nucleotídeos válidos (A, T, C, G)
    dnaF = re.sub(r'[^ATCG]', '', dna)

    # Contar códons válidos
    frequencias = {}
    for i in range(0, len(dnaF) - tamanho + 1, tamanho):
        codon = dnaF[i:i + tamanho]
        if len(codon) == tamanho:
            frequencias[codon] = frequencias.get(codon, 0) + 1

    return frequencias

def PComposicao(sequencias):
    tNucleos = 0
    composicao = {'A': 0, 'T': 0, 'C': 0, 'G': 0}
    for seq in sequencias:
        for nucleotideo in seq:
            if nucleotideo in composicao:
                composicao[nucleotideo] += 1
                tNucleos += 1
    # Converter contagem em presentagem
    for nucleotideo in composicao:
        composicao[nucleotideo] = (composicao[nucleotideo] / tNucleos) * 100
    return composicao

def identificarRepetidas(sequencias):
    contador = {}
    resultado = []

    # Contar ocorrências de cada sequência
    for i, seq in enumerate(sequencias):
        if seq not in contador:
            contador[seq] = {"primeira_aparicao": i + 1, "contador": 1}
        else:
            contador[seq]["contador"] += 1

    # Filtrar apenas sequências repetidas
    for seq, dados in contador.items():
        if dados["contador"] > 1:
            resultado.append({
                "primeira_aparicao": dados["primeira_aparicao"],
                "sequencia": seq,
                "contador": dados["contador"]
            })

    return resultado

## Exportar / Componente grafica
def exportarJSON(dados, nf="Json/dados.json"):
    try:
        with open(nf, 'w') as ficheiro:
            json.dump({
                "sequencias": dados.get("sequencias", []),
                "repetidas": dados.get("repetidas", []),
                "composicao": dados.get("composicao", {}),
                "freqTotal": dados.get("freqTotal", {}),
                "proteinas": dados.get("proteinas", [])
            }, ficheiro, indent=4)
        print(f"Dados exportados para o ficheiro {nf}.")
    except Exception as e:
        print(f"Erro ao exportar dados para JSON: {e}")

def sequenciasHTML(sequencias, nf="HTMLs/sequencias.html"):
    try:
        with open(nf, 'w') as ficheiro:
            ficheiro.write("<html><head><title>Sequências de DNA</title></head><body>")
            ficheiro.write("<h1>Sequências de DNA</h1>")
            ficheiro.write("<table border='1'><tr><th>Índice</th><th>Sequência</th></tr>")
            for i, seq in enumerate(sequencias, start=1):
                ficheiro.write(f"<tr><td>{i}</td><td>{seq}</td></tr>")
            ficheiro.write("</table></body></html>")
        print(f"Tabela de sequências salva em {nf}.")
    except Exception as e:
        print(f"Erro ao gerar tabela de sequências: {e}")

def sequenciasHTML2(sequencias, nf="HTMLs/sequencias2.html"):
    try:
        with open(nf, 'w') as ficheiro:
            ficheiro.write("<html><head><title>Sequências de DNA</title></head><body>")
            ficheiro.write("<h1>Sequências de DNA</h1>")
            ficheiro.write("<table border='1' cellpadding='5' cellspacing='0'>")
            ficheiro.write("<tr><th>Índice</th><th>Sequência</th><th>Códons Totais</th><th>Info dos Códons</th></tr>")

            for i, seq in enumerate(sequencias, start=1):
                # Contar códons na sequência
                frequencia = contarSeq2(seq, tamanho=3)
                total = sum(frequencia.values())  # Somar somente os valores (frequências dos códons)
                codons_detalhes = ", ".join([f"{codon}: {freq}" for codon, freq in frequencia.items()])

                # Escrever linha da tabela
                ficheiro.write(f"<tr><td>{i}</td><td>{seq}</td><td>{total}</td><td>{codons_detalhes}</td></tr>")

            ficheiro.write("</table></body></html>")
        print(f"Tabela de sequências com códons salva em {nf}.")
    except Exception as e:
        print(f"Erro ao gerar tabela de sequências: {e}")

def composicaoHTML(composicao, nf="HTMLs/composicao.html"):
    try:
        with open(nf, 'w') as ficheiro:
            ficheiro.write("<html><head><title>Composição de Nucleotídeos</title></head><body>")
            ficheiro.write("<h1>Composição de Nucleotídeos</h1>")
            ficheiro.write("<table border='1'><tr><th>Nucleotídeo</th><th>Precentagem (%)</th></tr>")
            for nuc, perc in composicao.items():
                ficheiro.write(f"<tr><td>{nuc}</td><td>{perc:.2f}</td></tr>")
            ficheiro.write("</table></body></html>")
        print(f"Tabela de composição salva em {nf}.")
    except Exception as e:
        print(f"Erro ao gerar tabela de composição: {e}")

def frequenciaHTML(freqTotal, nf="HTMLs/frequencia.html"):
    try:
        with open(nf, 'w') as ficheiro:
            ficheiro.write("<html><head><title>Frequência de Códons</title></head><body>")
            ficheiro.write("<h1>Frequência e Precentagem de Códons</h1>")
            ficheiro.write("<table border='1' cellpadding='5' cellspacing='0'>")
            ficheiro.write("<tr><th>Códon</th><th>Frequência</th><th>Precentagem (%)</th></tr>")

            for codon, dados in sorted(freqTotal.items()):
                ficheiro.write(f"<tr><td>{codon}</td><td>{dados['frequencia']}</td><td>{dados['precentagem']:.2f}</td></tr>")

            ficheiro.write("</table></body></html>")
        print(f"Tabela de frequência com presentagens salva em {nf}.")
    except Exception as e:
        print(f"Erro ao gerar tabela de frequência: {e}")

def repetidasHTML(repetidas, nf="HTMLs/repetidas.html"):
    try:
        with open(nf, 'w') as ficheiro:
            ficheiro.write("<html><head><title>Sequências Repetidas</title></head><body>")
            ficheiro.write("<h1>Sequências Repetidas</h1>")
            if not repetidas:
                ficheiro.write("<p>Nenhuma sequência repetida encontrada.</p>")
            else:
                ficheiro.write("<table border='1' cellpadding='5' cellspacing='0'>")
                ficheiro.write("<tr><th>Primeira Aparisão</th><th>Sequência</th><th>Número de Repetições</th></tr>")
                for item in repetidas:
                    ficheiro.write(f"<tr><td>{item['primeira_aparicao']}</td><td>{item['sequencia']}</td><td>{item['contador']}</td></tr>")
                ficheiro.write("</table>")
            ficheiro.write("</body></html>")
        print(f"Tabela de sequências repetidas salva em {nf}.")
    except Exception as e:
        print(f"Erro ao gerar tabela de sequências repetidas: {e}")

def catalogo(nf="HTMLs/catalogo.html"):
    # Mapeamento dos aminoácidos, seus códons e uma breve descrição
    catalogo = {
        "Phe": (["UUU", "UUC"], "Fenilalanina: aminoácido essencial"),
        "Leu": (["UUA", "UUG", "CUU", "CUC", "CUA", "CUG"], "Leucina: importante no metabolismo proteico"),
        "Ile": (["AUU", "AUC", "AUA"], "Isoleucina: essencial para crescimento muscular"),
        "Met": (["AUG"], "Metionina: inicia a tradução"),
        "Val": (["GUU", "GUC", "GUA", "GUG"], "Valina: recuperação muscular"),
        "Ser": (["UCU", "UCC", "UCA", "UCG", "AGU", "AGC"], "Serina: síntese de proteínas"),
        "Pro": (["CCU", "CCC", "CCA", "CCG"], "Prolina: saúde da pele e tecidos"),
        "Thr": (["ACU", "ACC", "ACA", "ACG"], "Treonina: metabolismo lipídico"),
        "Ala": (["GCU", "GCC", "GCA", "GCG"], "Alanina: metabolismo energético"),
        "Tyr": (["UAU", "UAC"], "Tirosina: precursor de neurotransmissores"),
        "Stop": (["UAA", "UAG", "UGA"], "Termina a tradução"),
        "His": (["CAU", "CAC"], "Histidina: síntese de histamina"),
        "Gln": (["CAA", "CAG"], "Glutamina: reparação celular"),
        "Asn": (["AAU", "AAC"], "Asparagina: síntese proteica"),
        "Lys": (["AAA", "AAG"], "Lisina: essencial para crescimento"),
        "Asp": (["GAU", "GAC"], "Ácido Aspártico: metabolismo celular"),
        "Glu": (["GAA", "GAG"], "Ácido Glutâmico: função cerebral"),
        "Cys": (["UGU", "UGC"], "Cisteína: formação de enzimas"),
        "Trp": (["UGG"], "Triptofano: precursor de serotonina"),
        "Arg": (["CGU", "CGC", "CGA", "CGG", "AGA", "AGG"], "Arginina: vasodilatação"),
        "Gly": (["GGU", "GGC", "GGA", "GGG"], "Glicina: saúde articular")
    }

    try:
        with open(nf, 'w') as ficheiro:
            ficheiro.write("<html><head><title>Catálogo de Aminoácidos</title></head><body>")
            ficheiro.write("<h1>Catálogo de Aminoácidos e Códons</h1>")
            ficheiro.write("<table border='1' cellpadding='5' cellspacing='0'>")
            ficheiro.write("<tr><th>Aminoácido</th><th>Códons</th><th>Descrição</th></tr>")

            for aminoacido, (codons, descricao) in catalogo.items():
                ficheiro.write(f"<tr><td>{aminoacido}</td><td>{', '.join(codons)}</td><td>{descricao}</td></tr>")

            ficheiro.write("</table>")
            ficheiro.write("</body></html>")
        print(f"Catálogo gerado com sucesso em {nf}.")
    except Exception as e:
        print(f"Erro ao gerar o catálogo: {e}")

def ProteinasHTML(proteinas, nf="HTMLs/proteinas.html"):
    try:
        with open(nf, 'w') as ficheiro:
            ficheiro.write("<html><head><title>Proteínas</title></head><body>")
            ficheiro.write("<h1>Catalogo de Proteínas</h1>")
            ficheiro.write("<table border='1' cellpadding='5' cellspacing='0'>")
            ficheiro.write("<tr><th>Índice</th><th>Sequencia de Proteína</th></tr>")

            for i, proteina in enumerate(proteinas, start=1):
                ficheiro.write(f"<tr><td>{i}</td><td>{proteina}</td></tr>")

            ficheiro.write("</table>")
            ficheiro.write("</body></html>")
        print(f"Tabela de proteínas salva com sucesso em {nf}.")
    except Exception as e:
        print(f"Erro ao salvar proteínas: {e}")

def proteinasTxtHTML(RNAs, nf="HTMLs/proteinasTXT.html"):
    try:
        with open(nf, 'w') as ficheiro:
            ficheiro.write("<html><head><title>Proteínas Abreviadas</title></head><body>")
            ficheiro.write("<h1>Proteínas (Abreviações)</h1>")
            ficheiro.write("<table border='1' cellpadding='5' cellspacing='0'>")
            ficheiro.write("<tr><th>Índice</th><th>Proteína (Abreviações)</th></tr>")

            for i, rna in enumerate(RNAs, start=1):
                proteina = []
                for j in range(0, len(rna) - 2, 3):
                    codon = rna[j:j+3]
                    aminoacido = codonPAminoacido.get(codon, None)  # Procura o códon no dicionário
                    if aminoacido:  # Adiciona o aminoácido se encontrado
                        proteina.append(aminoacido)
                        if aminoacido == "Stop":  # Interrompe a sequência ao encontrar "Stop"
                            break
                    else:  # Trata códons não encontrados no dicionário
                        proteina.append(f"({codon})")
                proteina_str = "-".join(proteina)
                ficheiro.write(f"<tr><td>{i}</td><td>{proteina_str}</td></tr>")

            ficheiro.write("</table></body></html>")
        print(f"Tabela de proteínas abreviadas salva em {nf}.")
    except Exception as e:
        print(f"Erro ao salvar proteínas abreviadas: {e}")

## RNA
def DNAtoRNA(sequencias):
    rna = [seq.replace('T', 'U') for seq in sequencias]
    return rna

def RNAtoProteinas(RNAs):
    sequencias = []
    for rna in RNAs:
        comprimentoRNA = len(rna)
        i = 0
        while i < comprimentoRNA - 2:  # -2 para evitar erros
            codon_atual = rna[i:i+3]
            if codonPAminoacido.get(codon_atual) == "Met":  # Início da sequência
                inicio = i
                encontrado_fim = False
                # Procurar o próximo codão de parada
                for j in range(i + 3, comprimentoRNA - 2, 3):
                    codon_fim = rna[j:j+3]
                    if codonPAminoacido.get(codon_fim) == "Stop":  # Fim da sequência
                        fim = j + 3
                        sequencia = rna[inicio:fim]
                        sequencias.append(sequencia)
                        i = fim  # Avançar o índice para após o fim encontrado
                        encontrado_fim = True
                        break
                if not encontrado_fim:
                    # Se não encontrar um codão de parada, avançar o índice
                    i += 3
            else:
                i += 1
    return sequencias

# treminal
def menu():
    print("-"*100)
    print("1 - Info geral")
    print("2 - Pesquisar sequencia")
    print("3 - Pesquisar RNA (sequencias)")
    print("4 - Sequencias repetidas")
    print("5 - Presentagem de nucleos")
    print("* - Sair")
    print("-"*100)

def clear(op):
    if op == "1" :
        os.system('cls') # windows
    elif op == "2":
        os.system('clear') # linux

def info(sequencias):
    print("\n--- Informações Gerais ---")
    try:
        print(f"Número de sequências carregadas: {len(sequencias)}")
        tamanhos = [len(seq) for seq in sequencias]
        print(f"Tamanho médio: {sum(tamanhos) / len(tamanhos):.2f}")
        print(f"Tamanho máximo: {max(tamanhos)}")
        print(f"Tamanho mínimo: {min(tamanhos)}")
    except Exception as e:
        print(f"Erro ao obter informações gerais: {e}")

def pesquisarS(sequencias):
    print("\n--- Pesquisa de Sequência ---")
    sequencia = input("Digite a sequência a ser pesquisada: ").strip()
    try:
        indices = [i for i, seq in enumerate(sequencias) if sequencia in seq]
        if indices:
            print(f"A sequência foi encontrada nas posições: {indices}")
        else:
            print("A sequência não foi encontrada.")
    except Exception as e:
        print(f"Erro ao pesquisar a sequência: {e}")

def repetidasTreminal(sequencias):
    print("\n--- Sequências Repetidas ---")
    try:
        repetidas = {}
        for seq in sequencias:
            repetidas[seq] = repetidas.get(seq, 0) + 1
        repetidas = {seq: count for seq, count in repetidas.items() if count > 1}
        if repetidas:
            print("Sequências repetidas:")
            for seq, count in repetidas.items():
                print(f"{seq}: {count} vezes")
        else:
            print("Não há sequências repetidas.")
    except Exception as e:
        print(f"Erro ao identificar sequências repetidas: {e}")

def pesquisarR(rna):
    print("\n--- Pesquisa de RNA ---")
    sequencia = input("Digite a sequência a ser pesquisada: ").strip()
    try:
        indices = [i for i, seq in enumerate(rna) if sequencia in seq]
        if indices:
            print(f"A sequência foi encontrada nas posições: {indices}")
        else:
            print("A sequência não foi encontrada.")
    except Exception as e:
        print(f"Erro ao pesquisar a sequência: {e}")

def nucleotidosTreminal(sequencias):
    """
    Calcula a percentagem de nucleótidos (A, T, C, G) em todas as sequências.
    """
    print("\n--- Percentagem de Nucleótidos ---")
    try:
        
        total_nucleotidos = sum(len(seq) for seq in sequencias)
        contagem = {"A": 0, "T": 0, "C": 0, "G": 0}
        for seq in sequencias:
            for nucleo in contagem.keys():
                contagem[nucleo] += seq.count(nucleo)
        print("Percentagem de Nucleótidos:")
        for nucleo, count in contagem.items():
            print(f"{nucleo}: {count / total_nucleotidos * 100:.2f}%")
    except Exception as e:
        print(f"Erro ao calcular a percentagem de nucleótidos: {e}")

def main():
    print()  

    # Nome do ficheiro
    nf = "DataSet/Random DNA Sequence PDI.txt"
    
    # Número de linhas a ignorar
    ignorar = 2

    # Processar o ficheiro e obter as sequências
    sequencias = processar(nf, tipos_inicio, tipos_fim, ig=ignorar)
    
    # Metodos
    ###############################################################################################
    # Frequências 
    freqTotal = {}
    for sequencia in sequencias:
        frequencias = contarSeq(sequencia, tamanho=3)
        for codon, dados in frequencias.items():
            if codon not in freqTotal:
                freqTotal[codon] = {"frequencia": 0, "precentagem": 0.0}
            freqTotal[codon]["frequencia"] += dados["frequencia"]
    
    # Composição 
    composicao = PComposicao(sequencias)
    total_codons = sum(dados["frequencia"] for dados in freqTotal.values())
    for codon in freqTotal:
        freqTotal[codon]["precentagem"] = (freqTotal[codon]["frequencia"] / total_codons) * 100
    
    # repetidas
    repetidas = identificarRepetidas(sequencias)
    
    # RNA
    rna = DNAtoRNA(sequencias)
    proteinas = RNAtoProteinas(rna)

    # Treminal
    ###############################################################################################
    sair = False
    so = "3"
    while so != "1" and so != "2":
        so = input("Systema operativo?\n 1 - Windows \n 2 - Linux \n Opeção --> ")
    clear(so)
    
    while sair is False : 
        menu()
        op = input("Opeção --> ")
        clear(so)
        if op == "1" :
            info(sequencias)
        elif op == "2" :
            pesquisarS(sequencias)
        elif op == "3" :
            pesquisarR(rna)
        elif op == "4" :
            repetidasTreminal(sequencias)
        elif op == "5" :
            nucleotidosTreminal(sequencias)        
        else:
            sair = True
       
    
    # Esportar    
    ###############################################################################################
    clear(so)
    print("-"*100)

    sequenciasHTML(sequencias)
    sequenciasHTML2(sequencias)
    repetidasHTML(repetidas)
    composicaoHTML(composicao)
    frequenciaHTML(freqTotal)
    ProteinasHTML(proteinas)
    proteinasTxtHTML(proteinas)

    catalogo()

    dados = {
        "sequencias": sequencias,
        "repetidas": repetidas,
        "composicao": composicao,
        "freqTotal": freqTotal,
        "proteinas": proteinas
    }
    exportarJSON(dados)

    print("-"*100)
    ###############################################################################################

if __name__ == "__main__":
    main()
