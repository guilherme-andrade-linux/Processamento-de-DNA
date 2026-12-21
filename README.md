# Processamento de DNA

## Introdução

Projeto desenvolvido no âmbito da disciplina de **Processamento de Informação**, da Licenciatura em Engenharia Informática do **Instituto Superior Politécnico de Gaia**.

A aplicação analisa sequências de ADN, extrai ORFs (sequências entre códons de início e de paragem), calcula estatísticas, transcreve ADN para ARN e traduz ARN para proteínas.

A versão original era um programa de terminal que gerava relatórios HTML. Esta versão é uma **aplicação web local**: escolhes um conjunto de dados, vês o programa a correr num terminal e exploras os resultados num dashboard.

## Funcionalidades

* **Fontes de dados**:
  * Ficheiros `.txt`, `.fasta` e `.fa` da pasta `DataSet/`.
  * Geração de sequência aleatória (indicando o comprimento).
  * Obtenção de sequências reais através do **NCBI E-utilities** (API gratuita, sem chave), por número de acesso (ex.: `NM_000546`).
* **Terminal**: mostra o progresso real da análise em direto, passo a passo.
* **Dashboard**:
  * Resumo: número de sequências, proteínas, repetidas, bases, comprimento médio e códons.
  * Composição de nucleótidos (A, T, C, G) em gráfico de anel.
  * Aminoácidos mais frequentes.
  * Frequência de todos os códons, com aminoácido correspondente.
  * Tabelas paginadas de sequências e proteínas.
  * Sequências repetidas.
  * Pesquisa de uma sequência em ADN ou ARN, com destaque da correspondência.

## Pré-requisitos

* **Python 3.10 ou superior** (sem bibliotecas externas).
* Ligação à Internet apenas para obter sequências do NCBI.

## Como executar

```bash
python3 -m app.server
```

Depois abre no browser: <http://127.0.0.1:8765>

Para usar outra porta: `DNA_PORT=9000 python3 -m app.server`

## Estrutura do Projeto

```text
/
├── app/
│   ├── server.py          # Servidor HTTP local, rotas da API e ficheiros estáticos
│   ├── biology.py         # Leitura de sequências, ORFs, transcrição e tradução
│   ├── datasets.py        # DataSet/, geração aleatória e NCBI
│   ├── analysis.py        # Análise completa, painel e pesquisa
│   └── static/
│       ├── index.html     # Página da aplicação
│       ├── css/styles.css # Tema "caderno de campo" e acessibilidade
│       └── js/
│           ├── main.js      # Arranque e fluxo da aplicação
│           ├── api.js       # Pedidos ao servidor e leitura do progresso
│           ├── terminal.js  # Terminal de progresso
│           ├── dashboard.js # Separadores, gráficos e pesquisa
│           ├── charts.js    # Gráficos em SVG/CSS
│           ├── tables.js    # Tabelas paginadas e repetidas
│           └── dom.js       # Utilitários de DOM e formatação
├── DataSet/
│   ├── a.txt
│   └── Random DNA Sequence PDI.txt
├── proc_DNA.py            # Versão original em terminal (mantida como referência)
├── HTMLs/                 # Relatórios gerados pela versão original
├── Json/                  # Dados gerados pela versão original
└── Relatorio_PDI.pdf      # Relatório original do projeto
```

As sequências geradas ou obtidas do NCBI são guardadas em `DataSet/Generated/` e ficam disponíveis na lista de conjuntos de dados.

## Decisões de interface

* **Tema**: cores inspiradas em biologia e caderno de campo (papel, verde botânico, terracota e ocre), sem temas escuros cromáticos.
* **Acessibilidade**: estrutura semântica com landmarks, link para saltar ao conteúdo, foco visível, contrastes WCAG AA, formulários com etiquetas, avisos com `aria-live`, separadores navegáveis por teclado e suporte a `prefers-reduced-motion`.
* **Código**: cada ficheiro tem uma responsabilidade pequena; o servidor usa apenas a biblioteca padrão do Python.

## Autores

| Nome | Número |
| --- | --- |
| Arnaldo Carvalho | 2023103185 |
| Diogo Ferra | 2023105868 |
| Guilherme Andrade | 2023103737 |

Trabalho orientado pelo Professor José Augusto de Araújo Monteiro, Instituto Superior Politécnico de Gaia, janeiro de 2025.

## Agradecimentos

Gostaríamos de agradecer a **Sofia Santos** por ter ajudado com os conceitos científicos usados no trabalho. Através do seu apoio, levou-nos a melhorar o programa, de um que apenas tratava a sequência como uma string normal, para um programa que trabalha com sequências de ADN, traduz para ARN e relaciona estas com proteínas.
