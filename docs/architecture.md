# Arquitetura — pix-fraude-dados

## Visão geral

Pipeline de análise de dados 100% local e reproduzível:

```
API Olinda (BCB, HTTPS) ──► fetch_bcb.py ──► data/raw/*.json (+ manifest.json)
        │                                        │
        │                              validate.py (fail-closed)
        ▼                                        ▼
build_dataset.py ──► DuckDB (Bronze → Silver → Gold) ──► CSVs Gold + metricas.json
        │                                                          │
        ▼                                                          ▼
analyze.py (recalcula metricas.json)        render_report.py ──► report/index.html
```

Não há servidor, banco remoto, conta ou dado de usuário. O único acesso à rede
é a coleta (`scripts/fetch_bcb.py`), contra um host fixo (`olinda.bcb.gov.br`),
com timeout de 30 s, 3 tentativas e teto de resposta de 5 MB.

## Camadas (medallion)

| Camada | Onde | Conteúdo | Regra |
|---|---|---|---|
| Bronze | `bronze_fraudes_pix` (DuckDB) | Linhas do BCB como chegaram, após validação | Nada é alterado; só a validação |
| Silver | `silver_fraudes_pix` (DuckDB) + `fraudes_mensal.csv` | Tipagem explícita + colunas derivadas (ano, mês, taxas, ticket médio) | Sem nulos; sem duplicatas; `ano_mes` único |
| Gold | `gold_fraudes_por_ano` (DuckDB, SQL versionado) + `fraudes_por_ano.csv`, `serie_mensal.csv`, `metricas.json` | Agregados prontos para consumo | O agregado por ano é SQL, não código ad hoc |

O arquivo DuckDB (`data/processed/pix_fraude.duckdb`) é um artefato gerado e
**não** é commitado — ele é reconstruído do zero pelo `build_dataset.py`. O que
é commitado são os CSVs Gold e o `metricas.json`: legíveis sem nenhuma ferramenta.

## Módulos (`src/pix_fraude_dados/`)

| Módulo | Responsabilidade |
|---|---|
| `bcb.py` | Cliente da API Olinda: URLs fixas, timeout/retry, teto de tamanho, deduplicação por `AnoMes` com detecção de divergência |
| `validate.py` | Contrato do dado: campos obrigatórios, tipos, faixas, consistência interna (aceitas + rejeitadas ≈ contestados, tolerância de 10 un.) |
| `build.py` | Medallion: Silver tipada (Polars) + Gold em SQL (DuckDB) + exports CSV/JSON |
| `metrics.py` | Cálculo puro e determinístico (sem I/O): totais, por ano, série mensal, bloqueios cautelares, cobertura |
| `charts.py` | Gráficos SVG gerados em Python puro (sem dependência de plotagem) |
| `report.py` | Relatório HTML estático (sem JS, sem recurso externo, CSP via meta) |

## Decisões registradas

1. **DuckDB + Polars (e não pandas):** padrão 2026 de analytics em processo
   (ver `conhecimento-engenharia.md` §6 e o arsenal: `duckdb/duckdb`,
   `pola-rs/polars`). Polars é o DataFrame moderno; DuckDB guarda o SQL versionado.
2. **PyArrow como dependência explícita:** o `to_arrow()` do Polars para o DuckDB
   exige PyArrow; fixado em `requirements.txt` em vez de depender de instalação implícita.
3. **Sem `pandas`, sem `matplotlib`, sem `jupyter` como dependência:** o notebook
   é executado pelos testes via `exec` das células (sem kernel Jupyter), e os
   gráficos são SVG gerados à mão — o ambiente fica leve (VM com 1,5 CPU / 6 GB).
4. **Tolerância de 10 unidades na consistência interna:** o BCB revisa a série e
   três meses trazem divergência de 1–4 unidades em milhões (202602: +1; 202604: +4;
   202605: +2). A divergência é registrada em `data/raw/manifest.json`; acima de 10
   unidades o pipeline aborta.
5. **Relatório sem JavaScript:** o console do navegador fica silencioso por
   construção (regra 24 / A39). O único CSS é local (`report/styles.css`).
6. **Sem endpoint de transações totais:** o recurso `EstatisticasTransacoesPix`
   devolve dezenas de MB sem paginação prática; a normalização usa o indicador
   “contestações aceitas a cada 100 mil Pix” publicado pelo próprio BCB.
7. **Estudos citados isolados:** os números de INCC/Gasa, GASA e O Povo+ vivem em
   `data/raw/contexto_estudos.json`, nunca se misturam às métricas calculadas —
   o relatório os exibe numa seção separada, marcada como “citado, não calculado”.
8. **Python 3.12.3 local / 3.12 no CI:** a VM só tem o 3.12.3; o CI usa o último
   patch da série 3.12 (≥ 3.12.16, conforme a baseline A32). Ver README.

## Reprodutibilidade

```
fetch_bcb.py → build_dataset.py → analyze.py → render_report.py
```

- Mesmos dados de entrada → mesmos números de saída (cálculo determinístico).
- O CI re-executa `build_dataset.py` + `analyze.py` sobre o dado commitado e
  compara o `metricas.json` gerado com o commitado: divergência falha o build.
- O notebook (`notebooks/analise-pix-fraude.ipynb`) é gerado por
  `scripts/make_notebook.py` a partir do pacote e executado pelos testes.

## Referências do arsenal usadas

- **duckdb/duckdb** (★ 43.855, verificado 2026-12-08) — analytics local embutido.
- **pola-rs/polars** (★ 40.796, verificado 2026-12-08) — DataFrames modernos.
- **gitleaks/gitleaks**, **semgrep/semgrep** (via CodeQL), **aquasecurity/trivy**
  (conceito de SCA) — cadeia de segurança do CI, conforme a baseline.
