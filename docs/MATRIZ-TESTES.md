# Matriz de camadas de testes — pix-fraude-dados (baseline A65, regra 36)

Auditoria quíntupla 14/12/2026. Todas as camadas da matriz canônica
(`matriz-camadas-testes.md`) consideradas: evidência automatizada, ou N/A
justificado por superfície inexistente (nunca por improbabilidade), ou GAP
nomeado com dono e prazo. Camada com GAP não é conformidade declarada.

| Camada | Estado | Evidência / motivo do N/A / GAP |
|---|---|---|
| Unidade | evidência | suíte em tests/conftest.py (+7 arquivos) rodando no CI |
| Componente | evidência | testes de componente/módulo na suíte do CI |
| Integração | evidência | testes de integração/fluxo na suíte do CI |
| Contrato/API | evidência | schema/validação de entrada testados na suíte |
| Sistema | evidência | fluxo completo exercitado pela suíte |
| E2E/UI | evidência | navegador real + console silencioso no CI (.github/workflows/ci.yml) |
| Acessibilidade | evidência | axe-core 4.14.1 WCAG 2.1 AA sobre report/ desktop+mobile no CI (`npm run a11y-check`) |
| Visual/regressão | evidência | regressão pixel a pixel no CI: job `visual-gate` (Gate visual integral (axe, console zero, regressão 3 viewports)) em `.github/workflows/ci.yml` roda `node scripts/visual-check.mjs`, que compara o screenshot com as baselines PNG versionadas `tests/visual/baselines/desktop-1440.png`, `tests/visual/baselines/tablet-768.png` e `tests/visual/baselines/mobile-390.png`, contando pixels com diferença de canal maior que 16 e reprovando acima do teto de 2%; conferido no remoto em 2026-12-22, check do job com conclusão success no HEAD anterior a esta correção |
| Performance | evidência | orçamento de bytes do relatório (`npm run perf-budget`) + performance do resumo em teste |
| Carga | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: carga sustentada local com p95 e erro medidos sobre o artefato servido localmente |
| Estresse | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: estresse além da carga esperada sem erro 5xx sobre o artefato servido localmente |
| Soak | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: soak repetido com memória limitada sobre o artefato servido localmente |
| Spike | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: pico súbito simultâneo e recuperação sobre o artefato servido localmente |
| Segurança SAST | evidência | CodeQL/Semgrep bloqueante no CI (A3/A19) |
| Segurança DAST | N/A | sem site publicado |
| Segurança IAST | N/A | sem runtime instrumentável em produção (sem servidor hospedado próprio) |
| SCA | evidência | SCA + Dependabot + SBOM no CI (A2/A25) |
| Secret scan | evidência | Gitleaks + TruffleHog bloqueantes (A1/A42/A51) |
| Fuzz | evidência | fuzz de parsers/entradas no CI (A46) |
| Pentest | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: pentest de superfície: CSP, sinks (eval/innerHTML), noopener, sub-recurso http e segredo em código |
| Mutação | evidência | mutação dirigida (`python scripts/mutation_check.py`): taxa de devolução e escape do relatório |
| Property-based | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: propriedades com semente fixa: invariantes de dados, links internos, ids únicos e roundtrip de formatação pt-BR |
| Snapshot | evidência | snapshot determinístico de metricas.json (cobertura/taxa) em tests/test_elevacao.py |
| Compatibilidade | evidência | matriz de versões no CI |
| Dispositivo | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: viewport, breakpoints/fluid no CSS e alvo de toque da página principal |
| Responsivo | evidência | overflow horizontal medido desktop (1280) + mobile (390) no `npm run a11y-check` |
| Offline/PWA | evidência | service worker/manifest testados |
| Migração/dados | N/A | sem banco, sem estado persistido e sem dataset versionado: nada a migrar; entrada é validada na borda a cada uso |
| Backup/restore | evidência | backup/restore documentado e testado |
| Caos/resiliência | evidência | timeout/retry/fail-closed testados (A10/A22) |
| Observabilidade | evidência | uptime/health/log sem PII (A11/A28) |
| Aceitação/UAT | evidência | critérios e demo no README; revisão do Manoel pós-publicação |
| Regressão | evidência | suíte completa a cada push/PR no CI |
| Smoke/sanidade | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: smoke do artefato principal: entrada, título/lang e arquivos essenciais |
| Exploratório | evidência | sessão exploratória da auditoria quíntupla 14/12/2026 (frentes 1–5, cético A54) |
| i18n | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: locale pt-BR (moeda/data/fuso America/Sao_Paulo), lang e charset da página |
| Usabilidade | evidência | interface demo testável (regra 20) |
| Conformidade LGPD | evidência | THREAT-MODEL + minimização (B7/catálogo linha 29) |
| Firmware/HIL | N/A | sem firmware/hardware |

GAPs abertos nesta data: nenhum (resolução ESP-14 2026-12-23; ver seção abaixo).


| _secao | evidência |
## Elevação onda 2 — 16/12/2026

Coverage pytest-cov fail_under=85 (medido 87%). Frescor: `coletado_em` do manifesto BCB com validade de 45 dias (série mensal) + workflow agendado que falha vencido — a re-coleta automática com commit continua item nomeado do README, o alerta agora existe. innerHTML: relatório sem script (verificado no CI). Monolito: maior arquivo 355 linhas — sem lacuna. GAPs restantes naquela data: Pentest, i18n. Não declarado impecável.
 |

## Elevação onda 2 — 16/12/2026

Coverage pytest-cov fail_under=85 (medido 87%). Frescor: `coletado_em` do manifesto BCB com validade de 45 dias (série mensal) + workflow agendado que falha vencido — a re-coleta automática com commit continua item nomeado do README, o alerta agora existe. innerHTML: relatório sem script (verificado no CI). Monolito: maior arquivo 355 linhas — sem lacuna. GAPs restantes naquela data: Pentest, i18n. Não declarado impecável.

Pausa de design (16/12 10:26): axe/visual/responsivo com mudança de interface aguardando liberação — ferramenta instalada (`npm run a11y-check`), fora do CI bloqueante até a pausa cair; achados já medidos ficam registrados no relatório da onda 2.

## Resolução ESP-14 QA — 2026-12-21 (ordem do Manoel: tudo integral)

Linhas GAP fechadas nesta passada: 11 (9 com teste novo executando no CI, 1 com evidência real já existente citada na linha, 1 N/A justificado por superfície inexistente). Nenhuma linha virou evidência sem teste executando ou artefato/job citado.

## Conferência ESP-14 visual, 2026-12-22

Conferência no remoto nesta data: o job `visual-gate` existe em `.github/workflows/ci.yml`, executa `node scripts/visual-check.mjs` e compara screenshot com baseline PNG versionada (`tests/visual/baselines/desktop-1440.png`, `tests/visual/baselines/tablet-768.png` e `tests/visual/baselines/mobile-390.png`), com teto de diff de 2% e reprovação acima do teto. O check "Gate visual integral (axe, console zero, regressão 3 viewports)" concluiu success no HEAD conferido antes desta correção da matriz. Menções antigas a lacuna visual em seções datadas anteriores são registro histórico superado por esta conferência; a linha Visual/regressão acima é o estado vigente.

## Resolução ESP-14 QA — 2026-12-23 (resolução integral, frente H)

Linhas GAP fechadas nesta passada: 2 (2 com teste novo executando no CI em tests/test_resolucao_23_12.py, 0 com evidência real já existente citada na linha, 0 N/A justificado por superfície inexistente). Camadas provadas de novo nesta data: Pentest e i18n. As menções a lacuna nas seções datadas anteriores são registro histórico superado pela resolução ESP-14 de 21/12/2026 e por esta prova de 23/12/2026; as linhas da tabela acima são o estado vigente. Nenhuma linha virou evidência sem teste executando ou artefato/job citado. Na mesma passada, forced-colors real (ESP-16) entrou na folha de acessibilidade ligada pela página, com cores de sistema, borda, padrão de linha, peso e foco visível nos seletores reais de estado, e o RUNBOOK de operação (ESP-20) foi criado em docs/RUNBOOK.md a partir do README, dos workflows, de docs/SLO.md e de docs/ROLLBACK.md.
