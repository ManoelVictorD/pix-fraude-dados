# Política de Segurança — pix-fraude-dados

## Como reportar uma vulnerabilidade

Envie um e-mail para **victorduarterabelo@gmail.com** com o assunto
`[SECURITY] pix-fraude-dados` e a descrição do problema, incluindo passos para
reproduzir. **Não abra issue pública** com detalhes da vulnerabilidade.

Prazo de resposta: até **7 dias** para o primeiro retorno; correção de item
crítico em até **24 h** após a confirmação.

## O que este projeto faz com dados

- **Nenhum dado pessoal.** O dataset é agregado e público (Banco Central do
  Brasil, dados abertos, licença ODbL). Não há conta, login, cookie,
  rastreamento nem envio de dado para servidor próprio.
- **Único acesso à rede:** a coleta (`scripts/fetch_bcb.py`) busca o dado aberto
  do BCB por HTTPS, em host fixo (`olinda.bcb.gov.br`), sem chave e sem segredo.
- **Nenhum segredo** no código, no histórico ou nos artefatos.

## Controles aplicados (baseline de segurança)

- CI bloqueante: Gitleaks (histórico completo), `pip-audit` (dependências),
  CodeQL `security-extended` com envio de SARIF, dependency review em PRs.
- Actions fixadas por SHA + `actions.lock` (verificado no CI).
- Dependabot alerts + security updates, secret scanning + push protection
  habilitados no repositório.
- Validação fail-closed de toda linha vinda do BCB (entrada externa tratada
  como não confiável); timeout, retry com backoff e teto de resposta na coleta.
- Relatório HTML estático: sem JavaScript, sem recurso externo, CSP restritiva
  via `<meta>` — console do navegador silencioso por construção.

## Escopo

Este projeto é uma análise de dados públicos. Não há autenticação, banco de
dados com dado de usuário, pagamento ou upload — os controles de back-end da
baseline (seção 2) não se aplicam; ver `THREAT-MODEL.md` para o mapeamento
item a item.
