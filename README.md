# pix-fraude-dados — Fraudes no Pix: quanto some, quanto volta

> **A dor:** fraudes via Pix somaram **R$ 28,32 bilhões** em valores confirmados
> entre janeiro de 2022 e outubro de 2026 (Banco Central) — e só **9,4%** desse
> valor voltou às vítimas. O número circula em manchetes, mas não existia uma
> análise pública e reproduzível dele: qualquer pessoa que quisesse conferir
> precisava acreditar na manchete.
>
> **O que este projeto faz:** baixa o dado aberto do BCB, valida cada linha,
> processa em DuckDB + Polars (arquitetura medallion) e publica um relatório
> HTML com os números, mês a mês — e um notebook que qualquer pessoa pode
> re-executar para chegar aos mesmos números.

## Captura de tela

![Captura de tela da interface do projeto](tests/visual/baselines/desktop-1440.png)

## O resultado em 1 minuto

| Pergunta | Resposta (BCB, jan/2022–out/2026) |
|---|---|
| Quanto foi confirmado como fraude no Pix? | **R$ 28,32 bilhões** |
| Quanto voltou às vítimas (MED)? | **R$ 2,67 bilhões (9,4%)** |
| Quantas fraudes confirmadas? | **15,9 milhões** de contestações aceitas |
| Ticket médio por fraude | **R$ 1.787** |
| Por que o dinheiro não volta? | **84,6%** do valor com motivo de não devolução registrado é saldo insuficiente — o dinheiro já saiu quando o bloqueio chegou |
| A devolução está melhorando? | Sim, devagar: 6,3% em 2022 → 13,2% em 2026 (10 meses) |

Verificação independente: recalculando a janela jan/2022–abr/2026, o projeto encontra
**R$ 24,49 bilhões** e **9,0%** devolvidos — contra R$ 24,52 bilhões e 8,9% publicados
pelo O Povo+ em julho de 2026 a partir do mesmo dado. Diferença de 0,1%, compatível
com arredondamento e com a revisão mensal da série pelo BCB.

## Como usar

```bash
# 1. Ambiente (Python 3.12; o runtime local usado foi o 3.12.3 — ver "Versão do Python")
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2. Baixar o dado aberto do BCB (API Olinda, sem chave)
.venv/bin/python scripts/fetch_bcb.py

# 3. Construir o dataset (Bronze -> Silver -> Gold, DuckDB + Polars)
.venv/bin/python scripts/build_dataset.py

# 4. Recalcular as métricas e regenerar o relatório
.venv/bin/python scripts/analyze.py
.venv/bin/python scripts/render_report.py

# 5. Abrir o relatório
open report/index.html   # ou abra o arquivo no navegador
```

O relatório é HTML + CSS puro — sem JavaScript, sem recurso externo, abre offline.

### Interface demonstrável (por que não há site publicado)

A interface deste projeto é o `report/index.html` gerado (mais o notebook
re-executável). Ele **não** é publicado via GitHub Pages de propósito: os
números só valem junto da proveniência da coleta (`data/raw/manifest.json`,
hashes e data), e uma página solta envelheceria em silêncio a cada revisão
mensal do BCB — quem abre o repositório roda o pipeline acima (ou só abre o
`report/index.html` já gerado e commitado) e vê exatamente o dado coletado,
com a janela declarada no topo do relatório. A janela de coleta não é fixa
no código: o teto é derivado da data com a defasagem de publicação do BCB
(`ano_mes_final()` em `src/pix_fraude_dados/bcb.py`).

### Notebook

`notebooks/analise-pix-fraude.ipynb` executa a mesma análise, célula a célula.
Ele é **gerado** por `scripts/make_notebook.py` (nunca editado à mão) para não
divergir do pacote.

## Stack

| Camada | Ferramenta | Por quê |
|---|---|---|
| Coleta | API Olinda do BCB (HTTPS, sem chave) | Dado oficial, público, licenciado (ODbL) |
| Validação | `src/pix_fraude_dados/validate.py` | Fail-closed: linha fora do contrato aborta o pipeline |
| Armazenamento analítico | DuckDB 2.0.1 | Analytics em processo, SQL versionado (Gold) |
| DataFrames | Polars 2.2.0 + PyArrow 26.0.1 | Rápido, tipado, sem servidor |
| Relatório | HTML + CSS + SVG gerado em Python | Estático, offline, console silencioso |
| Testes | pytest 9.2.0 | 34 testes (validação, métricas, build, relatório, notebook) |

## Estrutura

```
pix-fraude-dados/
├── data/
│   ├── raw/                  # dado bruto do BCB + manifesto de proveniência
│   │   ├── bcb_fraudes_pix.json        # série mensal (58 meses)
│   │   ├── bcb_usuarios_dict.json      # usuários no DICT (73 meses)
│   │   ├── contexto_estudos.json       # estudos citados (INCC/Gasa, GASA, O Povo+)
│   │   └── manifest.json               # quando foi coletado, hashes, divergências
│   └── processed/            # Gold commitado (CSVs + metricas.json)
│       ├── fraudes_mensal.csv
│       ├── fraudes_por_ano.csv
│       ├── serie_mensal.csv
│       └── metricas.json
├── docs/
│   ├── architecture.md       # arquitetura medallion, decisões
│   ├── fontes.md             # todas as fontes, com URLs e datas
│   └── metodologia.md        # definições, método e limites
├── notebooks/analise-pix-fraude.ipynb
├── report/index.html         # relatório gerado (abrir no navegador)
├── report/styles.css
├── scripts/                  # fetch_bcb, build_dataset, analyze, render_report, make_notebook
├── src/pix_fraude_dados/     # pacote: bcb, validate, build, metrics, charts, report
└── tests/                    # pytest (34 testes)
```

## Fontes (resumo — detalhe em `docs/fontes.md`)

- **Banco Central do Brasil** — Estatísticas de Fraudes no Pix (MED), API de Dados
  Abertos (Olinda), serviço `Pix_DadosAbertos`. Dataset: `dadosabertos.bcb.gov.br/dataset/pix`.
  Cobertura: jan/2022–out/2026, 58 meses, sem lacunas.
- **INCC/Gasa** — *Cibercrime no Brasil: do golpe ao impacto na economia*, 2ª ed.,
  divulgado 04/12/2026 (contexto econômico, citado — não calculado aqui).
- **Gasa** — *O Estado dos Golpes no Brasil 2026* (divulgado ago/2026).
- **O Povo+** — compilação dos dados do BCB, 24/07/2026 (verificação independente).

## Limites honestos

- **Isto não é o total de fraudes no Brasil.** O dataset conta contestações
  registradas no MED e aceitas pelos bancos. Golpe não contestado, contestação
  rejeitada e fraude fora do Pix não aparecem aqui.
- A taxa de aceitação das contestações caiu ao longo da série (72,5% em 2022 →
  9,1% em 2026): o número de fraudes confirmadas depende do julgamento de cada banco.
- A série é revisada mensalmente pelo BCB; re-coletar pode mudar centavos nos meses
  antigos. O manifesto registra cada coleta.
- Valores nominais, sem correção inflacionária.
- O endpoint de transações do BCB devolve dezenas de MB sem paginação prática; por
  isso a normalização usa o indicador “por 100 mil Pix” publicado pelo próprio BCB.
- **Este projeto informa, não aconselha.** Não é orientação jurídica nem financeira.

## Segurança

- Nenhum segredo no código; CI com Gitleaks, `pip-audit`, CodeQL (security-extended)
  e dependency review — todos bloqueantes; actions fixadas por SHA + `actions.lock`.
- Sem rede em tempo de execução (só a coleta, com host fixo e teto de resposta);
  validação fail-closed de toda linha do BCB; sem dado pessoal (o dataset é agregado).
- Detalhes: `SECURITY.md` e `THREAT-MODEL.md`.
- **Canary token (A49):** tripwire de detecção — https://canarytokens.com/traffic/about/kz7lzfrkyvud0ce5g3bdpsf0v/contact.php — se alguém acessar essa URL, um alerta vai para o e-mail de monitoramento do mantenedor.
## Versão do Python

O runtime de desenvolvimento desta VM é o **Python 3.12.3** (o único disponível no
sistema). A baseline pede Python ≥ 3.12.16 (patches de dezembro/2026); o CI usa
`actions/setup-python` com `python-version: "3.12"` (último patch da série 3.12,
portanto ≥ 3.12.16). O pin `.python-version` fixa a série 3.12. Nenhuma
funcionalidade do projeto depende de patch posterior ao 3.12.3.

## Testes

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q   # 34 passed
```

## Roadmap

- [ ] Re-coleta mensal automática (cron) com alerta se a série mudar retroativamente
- [ ] Série de transações totais do Pix (quando o endpoint do BCB permitir paginação)
- [ ] Correção inflacionária (IPCA) nos valores anuais
- [ ] Comparação com os dados do Fórum Brasileiro de Segurança Pública

## Licença

MIT — ver `LICENSE`.


Matriz de camadas de testes (baseline A65): [docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md).
