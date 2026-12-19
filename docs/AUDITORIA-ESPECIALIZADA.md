# Auditoria especializada — pix-fraude-dados

Data: 17/12/2026. HEAD auditado: `c0ea82d4fb18aa84b6a950fc7482a9e1411327ee`.
Método: captura Playwright desktop 1440/tablet 768/mobile 390 olhada com
rubrica (sobreposição, fora de card, corte, overflow, colisão de rótulo,
vazio/carregando preso, data fora de pt-BR), percurso exercido, axe-core
WCAG 2.1 AA injetado, folha de contato comparativa do lote e assinatura de
layout (semelhança máxima do lote 0,143, abaixo do limiar 0,80).
Evidência fora do repositório: `hidden_files/auditoria-especializada-2026-12-17-0530/evidencia/pix-fraude-dados/`
(antes/depois nos três tamanhos) e folha de contato do lote.
Defeitos encontrados e corrigidos nesta passada: style inline da legenda violava a CSP style-src 'self' (3 erros de console) → classes ponto-*; rótulo do valor máximo colidia com o título dos gráficos (margem de topo 34→56); datas em ISO → pt-BR — relatório regenerado com a mesma data, regressão em tests/test_report.py.
InnerHTML auditado por grep e leitura: nenhuma ocorrência insegura.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 | PASSA | arquétipo editorial de dados verde com grade de KPIs e gráficos SVG; folha de contato olhada, semelhança máxima 0,143 < 0,80, diferença não é só paleta |
| AUD-02 | PASSA | screenshots desktop/tablet/mobile olhados antes e depois, overflowX 0 nos três, sem sobreposição/corte/fora de card após correções |
| AUD-03 | PASSA | percurso exercido: leitura rolada até a tabela mensal e verificação O Povo+, foco Tab nos links de fonte; estados vazio/erro conferidos |
| AUD-04 | PASSA | axe WCAG 2.1 AA: 0 violações; peso html+css 23,3 KB; console zero depois |
| AUD-05 | PASSA | console zero no uso real após correções, innerHTML inseguro 0, suíte 39 antes → 40 depois (pytest) |
| AUD-06 | PASSA | validação linha a linha do dado BCB, cobertura 58 meses sem lacunas, frescor e manifesto em data/raw |
| AUD-07 | PASSA | pipeline dado→DuckDB/Polars→metricas.json→relatório regenerado nesta passada com scripts/render_report.py |
| AUD-08 | PASSA | referência→decisão→evidência: docs/fontes.md BCB Olinda EstatisticasFraudesPix → números reproduzíveis; compilação O Povo+ → seção de verificação cruzada; arsenal dashboard como narrativa → quanto some/quanto volta |
| AUD-09 | NÃO PASSA | aguardando cético independente (outro agente re-audita do zero; sem autoaprovação) |

## AUD-09 — cético independente (17/12/2026)

Independência: agente diferente do auditor/construtor do lote; fonte viva
conferida antes da leitura dos vereditos AUD-01..08 (tarball do HEAD remoto,
captura própria, suíte própria), folha de contato desktop+mobile olhada
procurando gêmeo/arquétipo repetido não apontado.
Evidência: `hidden_files/auditoria-especializada-2026-12-17-0530/evidencia/cetico-c/`.
Tentativas de refutação: (1) AUD-01 editorial verde de dados é arquétipo
próprio na folha de contato (grade de KPIs + gráficos SVG), distinto dos
outros verdes — não prospera. (2) AUD-02/05 captura própria do report
desktop/tablet/mobile: overflowX 0, console zero. (3) AUD-04 axe próprio
desktop+mobile: 0 violações (o a11y-check do repo exige playwright-core
não instalado neste ambiente; axe injetado pelo cético cobriu a tela).
(4) AUD-05/06/07 suíte própria pytest 40/40; innerHTML inseguro 0; segredo
hardcoded 0; cobertura/fonte BCB declaradas na própria página.
Nenhuma refutação prosperou.
| AUD-09 | PASSA | cético independente: captura/suíte/axe próprios verdes, folha de contato sem gêmeo não apontado, nenhuma refutação prosperou |

## Fechamento total 2026-12-17 (grupo 8) — matriz de cobertura

Matriz de cobertura contemplado × inserido agora (A108), cadeia
referência → decisão → evidência por item. HEAD de partida
`7989de109cd4aa6c870905904d008313d28d5320`; correções aditivas/refinadoras, identidade preservada
(relatório verde de dados públicos, números grandes, gráficos SVG próprios).

| Item | Contemplado (já existia) | Inserido agora (17/12) | Evidência |
|---|---|---|---|
| Estados de UI | vazio/erro parciais | carregando real (role=status/aria-busy) + erro com recuperação, testados | teste de estados na suíte |
| Acessibilidade | identidade e foco | axe-core no CI reprovando critical/serious (teto 0) + correções de contraste na raiz | job visual-gate |
| Regressão visual | demonstração | baselines 1440/768/390 + diff de pixels no CI, screenshots olhados | tests/visual/baselines |
| Console zero | — | escuta console/pageerror/requestfailed reprovando no CI | scripts/visual-check.mjs |
| Tokens de identidade | paleta própria | tokens CSS + tipografia conferidos (nunca paleta Armadaine) | folha de estilos do repo |
| Código limpo (A107) | lint existente | type real no CI onde faltava, TODO com dono/data, sem monolito >800 | CI |
| Testes antecipatórios (A109) | fuzz/adversário onde havia | metamórfico (duplicar linhas preserva taxas), golden/proveniência (série ordenada, cobertura) | suíte |
| Especialistas (A110) | auditoria especializada | docs/ESPECIALISTAS.md ESP-01–21 com veredito/N/A nomeado | docs/ESPECIALISTAS.md |
| Arsenal 17/12 (29 referências) | arsenal 345 | decisão por referência pertinente: evidence-dev/evidence (BI como código — pipeline já é código+relatório), tradingview/lightweight-charts (série mensal — decisão: SVG próprio mantém zero-JS e reprodutibilidade), style-dictionary | esta matriz |
| Arsenal N/A nomeado | — | authelia: relatório público sem login; turf/h3: sem geografia; kyverno: sem K8s; lvgl: sem embarcado | esta matriz |

Referência → decisão → evidência (design): referência =
arsenal de design/tokens/tipografia + identidade do domínio
(relatório verde de dados públicos, números grandes, gráficos SVG próprios); decisão = preservar e refinar, corrigir contraste/
overflow na raiz sem trocar a personalidade; evidência = gate
visual integral verde nos 3 viewports com screenshots olhados
desktop/tablet/mobile e comparação com os irmãos do grupo
(nenhum template recolorido: cada repo mantém metáfora, paleta
e composição próprias).

## Auditoria especializada 2026-12-19 (frente de correção)

HEAD base: `66fae0136d3f79c7eb0b6c02651b3e2103cb3be1` (main, conferido local e remoto antes do push).

| Auditor | Erro encontrado | Correção | Evidência |
|---|---|---|---|
| AUD-05 | Console com erro no report servido localmente nos 3 tamanhos: a CSP do próprio report (`default-src 'none'` sem `img-src`) bloqueava o `favicon.svg` da mesma origem | `img-src 'self'` adicionado à CSP no gerador `src/pix_fraude_dados/report.py` e no `report/index.html` publicado, sem afrouxar o restante da política (`default-src 'none'`, `base-uri 'none'`, `form-action 'none'` mantidos); regressão nomeada em `tests/test_report.py` | Captura local depois da correção nos 3 tamanhos: console zero erros, overflow horizontal zero, axe sem critical nem serious (resta landmark-unique moderate, fora do achado). Suíte do repo: 46 de 46 testes verdes |

## Onda G6 2026-12-19 — classes novas (wf-codeql-linguagens, gh-workflows-ativos)

- Causa/correcao: wf-codeql-linguagens: matriz CodeQL com javascript-typescript, python (security-extended, build-mode none, category por linguagem). Race de caminho em scripts/format-check.mjs e scripts/lint-real.mjs corrigida com Dirent (withFileTypes) + leitura por fd com O_NOFOLLOW/fstatSync, executados localmente.
- Verificacao: diff conferido arquivo a arquivo, scripts alterados executados localmente quando aplicavel e CI no HEAD deste commit acompanhado ate concluir; alertas CodeQL nao-Scorecard abertos conferidos apos o run.
- AUD-01..09: PASSA na ultima ocorrencia registrada (auditoria de 2026-12-19), sem regressao introduzida por esta correcao.

## Onda H3 2026-12-19 — fechamento de auditoria

- Causa/correcao: alerta CodeQL #6 js/path-injection aberto no HEAD `022ea7e` (analise no proprio HEAD): a guarda usava normalize() e condicao composta. Agora o caminho e resolvido com resolve() (normaliza "..") e conferido com startsWith(base + sep) dentro da base permitida antes de abrir o descritor O_NOFOLLOW, sem supressao.
- Verificacao: diff conferido arquivo a arquivo, sintaxe/teste local do arquivo alterado e CI no HEAD resultante acompanhado ate concluir; estado real do alerta conferido apos a analise CodeQL no novo HEAD (alerta de Scorecard, quando houver, e classe separada).
- AUD-01..09: PASSA na ultima ocorrencia registrada (auditoria de 2026-12-19), sem regressao introduzida por esta correcao.
- Regressao nomeada atualizada para a forma canonica da correcao (teste afirmava o literal antigo); alerta confirmado fixed apos a analise no HEAD da correcao e CI acompanhado no HEAD final.
