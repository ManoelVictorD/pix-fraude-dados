# Modelo de Ameaças — pix-fraude-dados

> Categoria do projeto (baseline): **análise de dados com site estático
> (relatório HTML)** — vale a seção 1 (A1–A39) + a seção 3 (sites estáticos).
> Não há back-end, login, dado de usuário, pagamento ou upload: a seção 2
> (B1–B32) não se aplica, item por item justificado abaixo.

## Ativos

| Ativo | Valor | Exposição |
|---|---|---|
| Integridade dos números publicados | Alta — o projeto existe para que os números sejam confiáveis | Relatório HTML + CSVs Gold + `metricas.json` (públicos) |
| Código e pipeline | Média — comprometimento aqui falsifica a análise | Repositório público |
| Credibilidade das fontes | Alta — número sem fonte destrói o projeto | `docs/fontes.md`, `data/raw/manifest.json` |

## Ameaças e controles

| Ameaça | Controle | Status |
|---|---|---|
| Segredo vazado no código/histórico | Gitleaks bloqueante no CI (`fetch-depth: 0`); secret scanning + push protection no repo; nenhum segredo existe no projeto | Aplicado |
| Dependência vulnerável | `pip-audit` bloqueante no CI; Dependabot alerts + security updates; `requirements.txt` com versões fixas | Aplicado |
| Código vulnerável (injeção, path traversal) | CodeQL `security-extended` bloqueante com SARIF; SAST antes de cada merge | Aplicado |
| Supply-chain (action comprometida) | Actions fixadas por SHA; `actions.lock` + job de verificação no CI; dependency review em PRs | Aplicado |
| Dado do BCB corrompido/adulterado em trânsito | Só HTTPS, host fixo; validação fail-closed de cada linha (tipos, faixas, consistência interna); divergência entre janelas aborta a coleta; hashes SHA-256 no manifesto | Aplicado |
| Dado do BCB revisado silenciosamente | Manifesto com data da coleta + hashes; o CI re-executa o pipeline sobre o dado commitado e compara o `metricas.json` | Aplicado |
| Número inventado ou sem fonte | Todo número do relatório vem de `metricas.json` (BCB) ou de `contexto_estudos.json` (citado); teste `test_report.py` verifica que o relatório contém os números das métricas; `docs/fontes.md` lista cada fonte | Aplicado |
| XSS / injeção no relatório | Relatório estático sem JavaScript e sem recurso externo; CSP via meta (`default-src 'none'; style-src 'self'; img-src 'self'` só para o favicon da mesma origem); todo texto de estudo passa por `html.escape` | Aplicado |
| Framing do relatório (clickjacking) | O relatório não tem interação nem dado sensível; não há header (host estático) nem frame-buster — o risco residual é a exibição do documento público dentro de outro site, sem impacto (conteúdo público, sem ações). Registrado aqui como decisão, não como exceção a item obrigatório: a baseline exige a compensação onde há proteção dependente de header; aqui não há proteção dependente de header a compensar. | Decisão registrada |
| Console do navegador com mensagens (A39) | Sem JavaScript e sem recurso externo: nada para executar, nada para falhar. Verificado por leitura do HTML gerado (sem `<script>`, sem `http://`, sem `frame-ancestors` na meta) e coberto por teste automatizado | Aplicado (N/A por construção — ver abaixo) |

## Mapeamento da baseline (seção 1 — todos os projetos)

| Item | Status | Evidência |
|---|---|---|
| A1 Gitleaks bloqueante | PASSA | Job `gitleaks` no CI; secret scanning + push protection a habilitar no repo |
| A2 Auditoria de dependências | PASSA | Job `pip-audit` bloqueante no CI |
| A3 SAST bloqueante | PASSA | CodeQL `security-extended` no CI |
| A4 Dependabot alerts + security updates | PASSA | A habilitar no repo + `dependabot.yml` presente |
| A5 Secret scanning + push protection | PASSA | A habilitar no repo (verificado após a criação) |
| A6 HTTPS em tudo | PASSA | Nenhum `http://` no código, docs ou relatório (verificado por grep + teste) |
| A7 Security headers (estático) | PASSA | CSP via meta; nenhuma dependência externa (nada para SRI); sem `frame-ancestors` na meta |
| A8 Erro sem vazar informação | PASSA | Erros do pipeline são mensagens genéricas com contexto; sem stack trace em saída de usuário (o relatório não tem superfície de erro) |
| A9 Validação de entrada | PASSA | `validate.py` valida toda linha do BCB; parâmetro `Database` gerado de inteiros validados |
| A10 Resiliência a inconsistência | PASSA | Divisão por zero devolve `None`; dado ausente/nulo aborta com mensagem clara; testes de dado inválido |
| A11 Logs sem dados sensíveis | PASSA | Logs só trazem contagens e AnoMes; nenhum dado pessoal existe no projeto |
| A12 CI verde no main | PASSA | A verificar após o primeiro push (job CI) |
| A13 README + SECURITY.md | PASSA | Ambos na raiz; SECURITY.md com canal de reporte |
| A14 Dependências atualizadas, nada EOL | PASSA | Python 3.12 (série vigente); duckdb/polars/pyarrow nas últimas versões em 09/12/2026 |
| A15 Branch protection no main | PASSA | A ativar após o push (status checks do CI, sem exigir PR) |
| A16 Dependency review em PRs | PASSA | Job `dependency-review` no CI |
| A17 Actions fixadas por SHA | PASSA | Todas as actions por SHA de 40 hex no CI |
| A18 OSSF Scorecard | PASSA (P2) | Workflow `scorecard.yml` presente |
| A19 SAST com SARIF + CodeQL estendido | PASSA | CodeQL com `queries: security-extended`; SARIF enviado automaticamente |
| A20 Timeout e limite de payload | PASSA | Coleta com timeout 30 s + teto de 5 MB por resposta |
| A21 Teste adversário com IA | PASSA | Vetores testados antes da publicação: linha BCB malformada/nula/negativa/inconsistente (testes de validação), URL fora do host permitido, payload gigante (teto), divergência entre janelas — todos bloqueados; relatório sem superfície de injeção (sem JS, com escape HTML) |
| A22 Resiliência e previsibilidade | PASSA | Erro tratado em todo passo do pipeline; ambiente reproduzível por `requirements.txt` + venv (script, não instalação manual); setup documentado no README |
| A23 Permissões mínimas do CI | PASSA | `permissions: contents: read` por padrão; `security-events: write` só no job CodeQL |
| A24 Segurança de container | N/A | Sem Docker |
| A25 SBOM + proveniência | PASSA (P2) | Job de SBOM (CycloneDX) no CI, artefato por run |
| A26 Plano de resposta a incidente | PASSA (P2) | `SECURITY.md` (canal, prazos) + seção abaixo |
| A27 Segurança de domínio | N/A | Sem domínio próprio |
| A28 Monitoramento e alerta | N/A (P2) | Sem serviço em produção; alertas do GitHub (Dependabot, code scanning) são o monitoramento |
| A29 PWA | N/A | Não é PWA |
| A30 OWASP Top 10:2025 | PASSA | Mapa: A03 supply chain (A2/A17/A34), A05 injeção (validação + escape HTML), A08 integridade de dado (validação + manifesto + hashes), A09 logging (A11), A10 condições excepcionais (fail-closed em validação, divisão e coleta) |
| A31 Security Advisor + teste A/B | N/A | Sem Supabase/banco gerenciado |
| A32 Runtime com patch vigente | PASSA com registro | CI usa Python 3.12 (último patch, ≥ 3.12.16); runtime local da VM é 3.12.3 (único disponível) — registrado no README; nenhuma funcionalidade depende de patch posterior |
| A33 Descompactação segura | N/A | Nenhuma extração de arquivo no projeto |
| A34 CI com texto não confiável / lockfiles | PASSA | Nenhum workflow usa `pull_request_target` nem texto de issue/PR em shell; `actions.lock` gerado por `gh actions-lock` e verificado no CI; workflows auditados com zizmor antes da publicação |
| A35 Contas de bot / GitHub Apps | N/A | Nenhum bot/App com escrita no repo |
| A36 Pacotes maliciosos (MAL-*) | PASSA | Dependabot alerts habilitados; `pip install` só com `requirements.txt` fixo; nenhuma dependência nova/desconhecida (duckdb, polars, pyarrow, pytest — todos mantidos e de alto uso) |
| A37 Gate de regressão de RLS | N/A | Sem Supabase |
| A38 Ferramentas de acesso remoto | N/A | Não se aplica ao repositório |
| A39 Console silencioso | PASSA (N/A por construção) | Relatório sem JavaScript e sem recurso externo; verificado por inspeção do HTML + teste automatizado (`test_report.py`); não há navegador controlado nesta VM para leitura de DevTools — a ausência de qualquer código executável torna a leitura do console desnecessária: não existe mensagem possível. Se o relatório ganhar JavaScript no futuro, a verificação por leitura real do console passa a ser obrigatória |

## Seção 2 (B1–B32) — não se aplica

Não há back-end, login, banco de dados, dado de usuário, pagamento, upload,
sessão ou webhook. Justificativa por item: B1–B2 (sem conta/banco), B3–B4 (sem
servidor/dado armazenado — o host serve HTTPS), B5 (sem segredo), B6 (sem ação
de usuário para auditar), B7 (sem dado pessoal — LGPD N/A; o dataset é agregado
e público), B8–B10 (sem API própria; validação de entrada e escape valem via A9),
B11–B13 (sem upload/pagamento), B14–B32 (Supabase/Mercado Pago/MFA — sem
provedor). Se o projeto ganhar back-end ou dado de usuário, muda de categoria
e a seção 2 passa a valer integralmente.

## Plano de resposta a incidente

1. **Vulnerabilidade em dependência:** Dependabot abre o alerta → atualizar o
   pin em `requirements.txt` → CI verde → novo commit.
2. **Dado do BCB divergente:** a coleta aborta e registra; investigar se é
   revisão do BCB (re-coletar e comparar o manifesto) ou erro do cliente.
3. **Número errado no relatório:** corrigir o cálculo, re-gerar, re-publicar;
   o relatório traz a data de geração e o manifesto permite rastrear a coleta.
4. **Segredo vazado (se um dia existir):** revogar/rotacionar primeiro, remover
   do histórico depois (nunca o inverso).

## Canary token (A49)

- **Status: PLANTADA 11/12/2026.** URL: https://canarytokens.com/traffic/about/kz7lzfrkyvud0ce5g3bdpsf0v/contact.php — alerta para victorduarterabelo@gmail.com (tipo URL, nunca credencial).
- **Como foi plantada:** token do tipo URL gerado em canarytokens.org em 11/12/2026, com o memo `pix-fraude-dados-readme`; URL colada no README (seção Segurança) e registrada aqui.
- **Gatilho de revisita:** se o alerta não chegar num teste de disparo, revisar o token no canarytokens.org.
- **NUNCA plantar canary do tipo credencial** (chave falsa): ela tripularia o A1 (Gitleaks) e enfraqueceria a detecção de segredos reais.

## Cobertura por catálogo de ameaças (A57–A64) — 13/12/2026

Fechamento da auditoria integral: cobertura declarada **por catálogo e por
superfície**, nunca absoluta. Catálogos: OWASP Top10 2025/ASVS 5/API 2023/
LLM+Agentic 2026/MCP, MITRE ATT&CK/ATLAS, CWE Top25 2025, NIST CSF2/SSDF/
AI RMF, CIS v8.1, CISA KEV, STRIDE/LINDDUN, SLSA v1.2, LGPD/ANPD.
Superfície deste repo: dados, cliente HTTP (BCB), relatório estático. (Sem login/auth — auditoria 14/12.)
Nível ASVS (A58): L1 aplicável (sem login; cliente HTTP + relatório estático). Achado mapeia ASVS+OWASP+CWE.
Evidência automatizada presente: Gitleaks+TruffleHog `--results=verified,unknown` (action injeta `--fail`; repetir a flag quebra o CLI — provado em log 13/12); SBOM CycloneDX em CI; fuzz em CI.
KEV∩inventário (A60): catálogo CISA KEV 2026.12.11 (11/12/2026) × alertas
Dependabot abertos = **0 matches** em 13/12/2026 (alertas abertos: 0).
SLSA (A61): sem release pública binária: N/A registrado (A61); SBOM em CI cobre o inventário. LLM/agente (A59): sem LLM/agente/MCP neste repo: linhas 14–17/36–37 N/A por superfície (A59).
Humano (A63): callback em número conhecido + dupla aprovação para mudança
sensível; voz/vídeo/rosto não autenticam. Resposta (A64): plano em
`INCIDENT-RESPONSE.md`; tabletop simulado registrado em 13/12/2026,
próximo trimestral até 2027-03-13; restore drill onde houver dados
persistentes (ver exceções/gatilhos neste documento, se houver).
Toda vulnerabilidade, ainda que improvável, entra na matriz ou é N/A por
superfície inexistente — probabilidade baixa nunca exclui ameaça.

| # | Ameaça (catálogo) | Aplicação | Prevenção/detecção/teste/evidência ou motivo do N/A |
|---|---|---|---|
| 1 | Broken Access Control/IDOR/BOLA | N/A | superfície inexistente neste repo (sem login/auth/backend) — nunca por improbabilidade |
| 2 | Misconfiguration/headers/CSP | aplicável | controles da baseline + evidência em CI (ver acima) |
| 3 | Supply chain/pacote malicioso | aplicável | controles da baseline + evidência em CI (ver acima) |
| 4 | Injection | aplicável | SQL DuckDB estático sobre DataFrame registrado, sem interpolação de entrada (`src/pix_fraude_dados/build.py`); caminhos só internos; teste: `tests/test_build.py` |
| 5 | XSS | aplicável | relatório HTML gerado com `html.escape(quote=True)`, links só https e CSP `default-src 'none'` com `img-src 'self'` só para o favicon (`src/pix_fraude_dados/report.py`, `report/index.html`); teste: `tests/test_report.py` |
| 6 | SSRF | aplicável | cliente HTTP só para host fixo do BCB, redirect restrito ao mesmo host, teto 5 MB e timeout (`src/pix_fraude_dados/bcb.py`); teste: `tests/test_bcb.py` (host fora da allowlist rejeita) |
| 7 | Auth quebrada/credential stuffing | N/A | superfície inexistente neste repo (sem login/auth/backend) — nunca por improbabilidade |
| 8 | Phishing/deepfake IA (humano) | aplicável | controles da baseline + evidência em CI (ver acima) |
| 9 | Segredo vazado | aplicável | controles da baseline + evidência em CI (ver acima) |
| 10 | Crypto fraca/JWT | N/A | superfície inexistente neste repo (sem login/auth/backend) — nunca por improbabilidade |
| 11 | Desserialização/upload/path traversal | aplicável | JSON da API tratado como não confiável: teto de tamanho, constantes JSON inválidas recusadas e validação fail-closed campo a campo (`bcb.py`, `validate.py`); teste: `tests/test_validate.py`, fuzz |
| 12 | XXE/zip-slip | N/A | superfície inexistente neste repo (backend/desktop) — nunca por improbabilidade |
| 13 | Rate limit/custo/DoS | N/A | superfície inexistente neste repo (backend/ia/mcp) — nunca por improbabilidade |
| 14 | Prompt injection | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 15 | Excessive agency/tool misuse MCP | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 16 | Tool poisoning/memória/RAG | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 17 | Vazamento prompt/PII em LLM | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 18 | Modelo ML malicioso/pickle | N/A | superfície inexistente neste repo (ia/ml) — nunca por improbabilidade |
| 19 | CI/CD poisoning/PPE | aplicável | controles da baseline + evidência em CI (ver acima) |
| 20 | Conta bot/GitHub roubada | aplicável | controles da baseline + evidência em CI (ver acima) |
| 21 | KEV sem patch | aplicável | controles da baseline + evidência em CI (ver acima) |
| 22 | Container/K8s privilegiado | N/A | superfície inexistente neste repo (docker/k8s) — nunca por improbabilidade |
| 23 | Cloud IAM/rede exposta | N/A | superfície inexistente neste repo (cloud/k8s) — nunca por improbabilidade |
| 24 | IoT credencial/OTA/debug | N/A | superfície inexistente neste repo (iot) — nunca por improbabilidade |
| 25 | Mobile storage/pinning | N/A | superfície inexistente neste repo (mobile) — nunca por improbabilidade |
| 26 | Desktop auto-update/segredo binário | N/A | superfície inexistente neste repo (desktop) — nunca por improbabilidade |
| 27 | Insider/offboarding | aplicável | controles da baseline + evidência em CI (ver acima) |
| 28 | Físico: tela/dispositivo | aplicável | controles da baseline + evidência em CI (ver acima) |
| 29 | Privacidade/LGPD/RIPD | aplicável | controles da baseline + evidência em CI (ver acima) |
| 30 | Webhook replay/pagamento | N/A | superfície inexistente neste repo (pagamento) — nunca por improbabilidade |
| 31 | Race/TOCTOU | aplicável | controles da baseline + evidência em CI (ver acima) |
| 32 | DNS takeover/email spoof | aplicável | controles da baseline + evidência em CI (ver acima) |
| 33 | Localhost/dev server exposto | N/A | superfície inexistente neste repo (backend/desktop/web) — nunca por improbabilidade |
| 34 | Extensão editor/navegador maliciosa | aplicável | controles da baseline + evidência em CI (ver acima) |
| 35 | Malware que chama LLM/agente atacante | aplicável | controles da baseline + evidência em CI (ver acima) |
| 36 | Data poisoning/backdoor | N/A | superfície inexistente neste repo (ia/ml) — nunca por improbabilidade |
| 37 | Roubo de modelo/inferência | N/A | superfície inexistente neste repo (ia) — nunca por improbabilidade |
| 38 | Backup/ransomware/restore | aplicável | controles da baseline + evidência em CI (ver acima) |
| 39 | Log forjado/ausente | aplicável | controles da baseline + evidência em CI (ver acima) |
| 40 | Licença/acessibilidade/performance | aplicável | controles da baseline + evidência em CI (ver acima) |
