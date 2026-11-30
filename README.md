# Replicação: *When Code Fails: Operational Trust Shocks and Liquidity Scarring in Decentralized Finance*

Este repositório reúne os scripts de replicação empírica e os testes automatizados para o artigo **"When Code Fails: Operational Trust Shocks and Liquidity Scarring in Decentralized Finance"** (Zouari, Alon & Shtudiner, *Finance Research Letters*, 2026).

O objetivo do projeto é reproduzir, por meio de modelos de regressão (OLS com efeitos fixos por incidente e erros-padrão clusterizados), os principais resultados sobre perda de liquidez neutra ao preço (*CAF*), persistência (*scarring*) em 180 dias, gradiente de severidade e efeitos de transbordamento (*spillovers*) em protocolos DeFi após ataques e falhas em contratos inteligentes.

---

## 📁 Estrutura do Repositório

```text
.
├── core/
│   ├── __init__.py        # Inicialização do pacote core
│   └── data.py            # Carregamento, filtragem, winsorização e preparo das bases
├── data/                  # Arquivos CSV do painel e amostras pareadas (não versionados / locais)
├── docs/                  # Artigo principal e Apêndice Online (PDF/DOCX)
├── tests/                 # Testes unitários e de validação dos coeficientes (pytest)
│   ├── test_data.py
│   ├── test_h1_ols.py
│   ├── test_h2_ols.py
│   └── test_h3_ols.py
|   └── test_h4_ols.py
├── h1_ols.py              # Hipótese 1: Perda imediata e acumulada de liquidez (7, 30 e 90 dias)
├── h2_ols.py              # Hipótese 2: Recuperação e comprometimento severo em 180 dias
├── h3_ols.py              # Hipótese 3: Relação entre severidade do ataque e perda de liquidez
├── h4_ols.py              # Hipótese 4: Efeitos de transbordamento (spillovers) em pares pareados
├── requirements.txt       # Bibliotecas utilizadas
└── README.md
```

---

## 🧪 Hipóteses Reproduzidas

* **H1 (`h1_ols.py`) — Perda anormal imediata de liquidez:** Compara fluxos anormais acumulados neutros ao preço (`CAF[0,7]`, `CAF[0,30]` e `CAF[0,90]`) entre protocolos explorados e controles pareados, tanto na amostra expandida (133 incidentes) quanto na amostra *core* (78 incidentes) (Tabela 1).
* **H2 (`h2_ols.py`) — Persistência e *liquidity scarring* em 180 dias:** Estima as diferenças ajustadas de probabilidade de recuperação ($PNR_{180} \ge 0{,}80$) e de comprometimento severo ($PNR_{180} \le 0{,}20$) na amostra qualificada por cobertura de fluxo (Tabela 2 e Tabela A.15).
* **H3 (`h3_ols.py`) — Gradiente de severidade:** Avalia como a perda de liquidez em 7 dias escala com a severidade relativa do ataque (`sev_cap`, `log_sev` e `severity_frac`) (Tabela A.15).
* **H4 (`h4_ols.py`) — *Spillovers* limitados entre pares:** Estima a resposta média em 7 dias dos protocolos de controle pareados na amostra *core* e verifica a equivalência estatística dentro da margem pré-especificada de $\pm 5$ pontos percentuais (Tabela A.6).

---

## 🚀 Como Executar

### 1. Pré-requisitos
Certifique-se de ter o **Python 3.10+** instalado junto com as bibliotecas utilizadas nos scripts:

```bash
pip install requirements.txt
```

### 2. Rodando os modelos de cada hipótese
Execute cada script diretamente a partir da raiz do repositório:

```bash
python h1_ols.py
python h2_ols.py
python h3_ols.py
python h4_ols.py
```

### 3. Executando os testes automatizados
Para validar as amostras, filtros e coeficientes estimados contra os valores publicados nas tabelas do artigo e do apêndice:

```bash
pytest
```

---

## 📚 Documentação de Referência

Os textos completos com a metodologia, definição das variáveis e tabelas suplementares estão disponíveis na pasta `docs/`:
* **Artigo principal:** *When code fails: Operational trust shocks and liquidity scarring in decentralized finance* (*Finance Research Letters*, 113, 2026).
* **Apêndice Online:** Detalhamento da construção da amostra, auditoria de cobertura de fluxo (180 dias) e testes de robustez (Apêndices A–H, Tabelas A.1–A.17).
