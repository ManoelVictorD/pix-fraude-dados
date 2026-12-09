# Metodologia — pix-fraude-dados

## Pergunta

Quanto das fraudes confirmadas no Pix volta às vítimas — e por que tão pouco volta?

## Dado

Estatísticas mensais de suspeitas de fraude registradas no Mecanismo Especial de
Devolução (MED), publicadas pelo Banco Central do Brasil em dados abertos
(API Olinda, serviço `Pix_DadosAbertos`, recurso `EstatisticasFraudesPix`).

- **Cobertura:** jan/2022–out/2026 (58 meses, sem lacunas).
- **Granularidade:** 1 linha por mês, agregada nacionalmente (o BCB não publica
  o recorte por estado neste recurso).
- **Licença:** ODbL (dados abertos do BCB).

## Método

1. **Coleta** (`scripts/fetch_bcb.py`): uma chamada por data-base mensal
   (`Database='AAAAMM'`), em paralelo (4 workers), com timeout de 30 s,
   3 tentativas e teto de 5 MB por resposta. O BCB devolve uma janela de meses
   por chamada; as janelas são deduplicadas por `AnoMes` — se o mesmo mês vier
   com valores diferentes em duas janelas, a coleta aborta.
2. **Validação** (`validate.py`, fail-closed): campos obrigatórios, tipos,
   faixas (valores ≥ 0, `PercentualdeDevolucao` em [0, 100]), consistência
   interna (aceitas + rejeitadas ≈ contestados, tolerância de 10 unidades;
   devolvido ≤ aceito). Linha inválida aborta o pipeline.
3. **Medallion** (`build.py`): Bronze (como chegou) → Silver (tipado, com
   colunas derivadas) → Gold (agregado por ano em SQL versionado). Checagens
   de qualidade na Silver: sem nulos, sem duplicatas, `ano_mes` único.
4. **Métricas** (`metrics.py`): cálculo puro e determinístico — totais,
   por ano, série mensal, bloqueios cautelares, cobertura.
5. **Relatório** (`report.py` + `charts.py`): HTML estático com SVG inline,
   sem JavaScript.

## Definições operacionais

| Métrica | Definição |
|---|---|
| Fraude confirmada (valor aceito) | Soma de `ValorPixcontestadosaceitos` no período |
| Taxa de devolução | `valor devolvido (integral + parcial) ÷ valor aceito` (ponderada pelo valor; o percentual mensal publicado pelo BCB é exibido apenas como referência da fonte) |
| Taxa de aceitação | `contestações aceitas ÷ contestações registradas` |
| Ticket médio | `valor aceito ÷ contestações aceitas` |
| Fraudes por 100 mil Pix | Indicador publicado pelo próprio BCB (`Qtdecontestacoesaceitasacada100mil`) — controla o crescimento do Pix |
| Não devolvido | Saldo insuficiente + conta encerrada + motivos diversos (+ residual, que é o valor ainda em disputa no fechamento do mês) |

## Verificação independente

A janela jan/2022–abr/2026 foi recalculada a partir do dado aberto e comparada
com a compilação publicada pelo O Povo+ em 24/07/2026:

| Item | O Povo+ (jul/2026) | Recalculado aqui | Diferença |
|---|---|---|---|
| Valor aceito | R$ 24,52 bi | R$ 24,49 bi | R$ 0,03 bi (0,1%) |
| Taxa de devolução | 8,9% | 9,0% | 0,1 p.p. |
| Contestações aceitas | 14,12 mi | 14,13 mi | 0,01 mi |
| Contestações registradas | 53 mi | 53,11 mi | 0,11 mi |
| Ticket médio | ~R$ 1.735 | R$ 1.734 | R$ 1 |

A diferença é compatível com arredondamento da matéria e com a revisão mensal
que o BCB faz da série. A compilação está confirmada pelo dado aberto.

## Qualidade do dado (achados da coleta de 2026-12-09)

- Três meses trazem divergência de poucas unidades entre
  (aceitas + rejeitadas) e contestados: 202602 (+1), 202604 (+4), 202605 (+2),
  em volumes de ~2,8 milhões de contestações. Registradas em
  `data/raw/manifest.json` (`discrepancias_dentro_da_tolerancia`); o pipeline
  tolera até 10 unidades e aborta acima disso.
- A série é republicada com revisões: re-coletar pode alterar centavos nos meses
  antigos. Cada coleta gera um novo `manifest.json` com hashes SHA-256.

## Limites

- **Não é o total de fraudes no Brasil:** só contestações registradas no MED e
  aceitas pelos bancos. Golpe não contestado, contestação rejeitada e fraude fora
  do Pix não aparecem.
- A taxa de aceitação caiu ao longo da série (72,5% em 2022 → 9,1% em 2026):
  o volume de contestações cresceu muito mais rápido que o de aceites — o número
  de “fraudes confirmadas” depende do julgamento de cada banco.
- Valores nominais, sem correção inflacionária — a comparação entre anos mistura
  crescimento real com inflação.
- Sem recorte geográfico ou por tipo de golpe neste recurso do BCB.
- O endpoint de transações totais do BCB não foi usado (devolve dezenas de MB sem
  paginação prática); a normalização usa o indicador por 100 mil publicado pelo BCB.
