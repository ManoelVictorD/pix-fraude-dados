# Especialistas por disciplina — pix-fraude-dados (A110/F93)

Produto: pix-fraude-dados — fraudes no Pix com dados abertos do BCB (quanto some, quanto volta). Identidade: relatório verde de dados públicos, números grandes, gráficos SVG próprios. Stack: Python (DuckDB/Polars) + relatório HTML estático reproduzível.
Superfície sensível: proveniência BCB/Olinda, cobertura declarada, nenhum número inventado.

Vereditos amarrados ao HEAD de partida `7989de109cd4aa6c870905904d008313d28d5320` e ao commit de fechamento
de 2026-12-17 (grupo 8): cada departamento aplicável foi reprovado com
evidência, corrigido na mesma frente e re-verificado (gate visual 3
viewports olhado, axe critical/serious = 0, console zero, estados
carregando/vazio/erro testados, CI do novo HEAD verde, reauditoria).
Repertório: arsenal de referências (374, varredura 17/12), baseline
A1–A110, matriz de cobertura e roster ESP-01–21. Método: critério
verificável por departamento (coluna Critério), ferramenta real
executada (coluna Evidência) — veredito sem repertório/método/critério
seria NÃO PASSA do próprio especialista.

| Departamento | Método | Critério verificável | Veredito | Evidência (referência → decisão → evidência) |
|---|---|---|---|---|
| ESP-01 Produto | Jobs-to-be-done + dor real nomeada | dor, usuário e promessa no README batem com a UI entregue | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-02 Arquitetura | fronteiras e fluxo de dados documentados (docs/architecture.md) | nenhum dado cruza fronteira sem registro; núcleo puro testável | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-03 UX/UI | heurísticas de Nielsen + parecer visual 1440/768/390 olhado | sem overflow/sobreposição/corte; estados carregando/vazio/erro reais | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-04 Front-end | gate visual (axe+console+overflow+regressão) no CI | axe critical/serious = 0; console zero; diff ≤ 2% | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-05 Back-end/API | superfície inexistente nomeada | — | N/A — sem API servida (relatório estático) | referência: roster ESP; decisão: não inventar superfície; evidência: stack acima |
| ESP-06 Dados/BI | proveniência fonte+data e reprodutibilidade | número sem fonte não entra; pipeline reproduz o artefato | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-07 Mobile | viewport 390 olhado + toque | sem overflow horizontal; alvo de toque legível | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-08 Desktop | superfície inexistente nomeada | — | N/A — sem desktop | referência: roster ESP; decisão: não inventar superfície; evidência: stack acima |
| ESP-09 IoT/embarcado | superfície inexistente nomeada | — | N/A — sem embarcado | referência: roster ESP; decisão: não inventar superfície; evidência: stack acima |
| ESP-10 Cloud/DevOps/SRE | CI completo no HEAD + artefato reproduzível | todos os workflows verdes no HEAD publicado | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-11 Segurança ofensiva | teste adversário/fuzz da superfície de entrada | entrada hostil recusada sem vazar dado | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-12 AppSec | OWASP ASVS aplicável + dependências auditadas | sem segredo no repo; CSP/headers onde há web | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-13 Privacidade/LGPD/IA Aplicada | minimização e finalidade declaradas | dado pessoal só onde a função exige, rotulado | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-14 QA | suíte completa + estados de UI testados | PASSA | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md). resolução ESP-14 2026-12-21: 11 linhas GAP da MATRIZ-TESTES fechadas (9 teste novo no CI, 1 evidência existente citada, 1 N/A por superfície); matriz sem GAP. |
| ESP-15 Performance | orçamento medido (bundle/tempo) sem regressão silenciosa | gate de performance do CI verde | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-16 Acessibilidade | WCAG 2.2 AA via axe + foco visível + reduced-motion | axe critical/serious = 0 nos 3 viewports | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-17 Código limpo | lint+format+type reais no CI (A107) | sem monolito >800; TODO com dono/data | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-18 Docs/DX | README executável + CHANGELOG + docs de arquitetura | comando do README roda como escrito | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-19 Release/supply chain | lockfile, SBOM/assinatura onde aplicável, actions fixadas por SHA | artefato rastreável ao HEAD | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-20 Observabilidade | erro visível ao usuário e log sem PII | falha nunca é silenciosa | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-21 Dados/ML/IA Aplicada | superfície inexistente nomeada | — | N/A — sem modelo — estatística descritiva BCB | referência: roster ESP; decisão: não inventar superfície; evidência: stack acima |

## Cadeia referência → decisão → evidência (arsenal 17/12)

- Referências pertinentes aplicadas/consideradas: evidence-dev/evidence (BI como código — pipeline já é código+relatório), tradingview/lightweight-charts (série mensal — decisão: SVG próprio mantém zero-JS e reprodutibilidade), style-dictionary.
- N/A por superfície inexistente nomeada: authelia: relatório público sem login; turf/h3: sem geografia; kyverno: sem K8s; lvgl: sem embarcado.
- Watchlist sem licença (edge-ai-for-beginners, Qwen-SVG) NÃO é referência aprovada e não foi usada.
- Testes antecipatórios inseridos: metamórfico (duplicar linhas preserva taxas), golden/proveniência (série ordenada, cobertura) (suíte do repo).

## ESP-01 Produto: passada de 27/12/2026

Veredito ESP-01: PASSA nesta passada, amarrado ao HEAD base `9d551fa4e2d6` (`9d551fa4e2d6ec17c145340fd7a5cb72ed93d3fa`) e ao commit filho direto desta passada, que contém este registro; o HEAD final publicado e o CI são conferidos no relatório do grupo G da passada de 27/12/2026 às 06:15. Aplicado em `docs/PRODUTO.md`, preservando tudo o que existia: feature toggles com ciclo de vida ou N/A nomeado justificado por superfície, árvore de oportunidade e solução com North Star sem telemetria afirmada, Kano com 10 itens, 2 em cada classe obrigatória, desempenho, atrativa, indiferente e reversa, CD3 com 5 candidatos ordenados com valores estimados próprios deste repo, pré-mortem com 5 causas com mitigação, sinal ou decisão e dono, mapeamento de suposições em desejabilidade, viabilidade e factibilidade com teste mais barato, mapa de impacto de Gojko Adzic com ator, impacto, entregável e suposição testável e teste de porta falsa com hipótese, limiar definido antes, registro do resultado e retirada do artefato. Nenhum número, usuário, métrica ou amostra inventado; hipótese registrada como hipótese. Vereditos existentes das demais disciplinas preservados sem alteração.

## Passada de 2026-12-30, práticas novas ESP-08 a ESP-14 (A196)

Base relida no remoto antes da edição: `8f91f1b016b9078945a0f0d6895793bbdb115c90`. Produto em questão:
análise reproduzível das fraudes no Pix a partir do dado aberto do Banco Central. Vereditos desta passada, só destas sete práticas:

| Prática | Veredito |
| --- | --- |
| ESP-08 | N/A |
| ESP-09 | N/A |
| ESP-10 | N/A |
| ESP-11 | N/A |
| ESP-12 | PASSA |
| ESP-13 | N/A |
| ESP-14 | PASSA |

Aqui o produto é um pipeline de dados em lote, e a prática executável da passada foi o teste de pares sobre o resumo do período: quantidade de meses, fração devolvida e fração aceita variam juntas sobre linhas sintéticas na forma real do Banco Central, e o oráculo confere taxa de devolução, taxa de aceitação e ticket médio contra a aritmética esperada em cada caso gerado, com cobertura de pares medida e impressa na falha. Par inviável declarado: devolução maior que o valor aceito não entra no modelo, porque a fonte não produz esse estado e inventá-lo testaria um mundo que não existe. Não há rota web nem API servida pelo projeto, o relatório é HTML estático gerado, logo adulteração de método HTTP não tem onde bater. Também não há aplicativo macOS, dispositivo IoT nem serviço residente com orçamento de erro: o lote mensal e a página publicada têm frescor e reprodutibilidade como objetivos, registrados no SLO. O sigilo após o término é N/A porque a fonte é agregada por mês e não carrega dado pessoal; a fronteira ficou escrita no PRIVACY.md para o caso de uma fonte futura mudar isso.

A análise de causa raiz ficou operacional no SECURITY.md, com registro
semeado pela correção confirmada de 2026-12-25 e processo de padrão,
busca de semelhante da mesma classe e atualização do processo. O teste
novo desta passada roda na suíte do repositório e mede a cobertura de
pares em vez de apenas afirmar que ela existe. Fonte das práticas:
baseline A196, com Apple Developer Documentation, NCSC, Google SRE
Workbook capítulo 5, OWASP WSTG-CONF-06, NIST SP 800-218 prática RV.3,
LGPD artigo 47 e NIST SP 800-142.

## ESP-15 a ESP-21 (2026-12-31)

Relatório de fraude no Pix circula como número oficial. Se a coleta
engole um erro sem avisar, o total publicado mente com cara de dado do
BCB, e quem decide política pública decide sobre areia. A conferência
de hoje mirou esse risco em cada prática.

| Prática | Veredito | Onde foi conferido |
|---|---|---|
| ESP-15 | N/A | O relatório não usa imagem de conteúdo; raster só nas baselines visuais e o favicon é SVG, em `report/` e `tests/visual/` |
| ESP-16 | PASSA | `report/index.html` tem título único e descritivo do relatório, página só, sem vista interna que peça título próprio |
| ESP-17 | PASSA | O fuzz justifica a linha inválida esperada em `fuzz/fuzz_target.py`, o conferidor visual avisa pelo nome quando o seletor não aparece e o de links explica o arquivo ilegível |
| ESP-18 | PASSA | `.env.example` novo lista as variáveis das ferramentas sem valor real e o `.gitignore` fecha `.env` e variantes com exceção do exemplo |
| ESP-19 | PASSA | Dependency review só em pull request, SHA completo e `fail-on-severity: high` no `ci.yml` |
| ESP-20 | PASSA | `docs/SLO.md` chama pessoa só com número errado no ar e correção ao alcance |
| ESP-21 | N/A | Não há modelo: é estatística descritiva sobre dado aberto do BCB, notebook de análise sem treino nem serviço de inferência em `notebooks/` e `src/` |

O notebook continua análise exploratória; se um dia virar modelo, a
célula ESP-21 reabre e pede validação de esquema nos dois lados.
