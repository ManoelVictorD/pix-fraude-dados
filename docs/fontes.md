# Fontes — pix-fraude-dados

Regra do projeto: **nenhum número sem fonte; nenhum número inventado.**
Todo valor do relatório vem de uma das fontes abaixo. Os valores calculados
a partir do dado do BCB são reproduzíveis pelo notebook; os valores citados
de estudos estão isolados em `data/raw/contexto_estudos.json`.

## 1. Dado primário (calculado por este projeto)

| Fonte | Detalhe | Acesso |
|---|---|---|
| Banco Central do Brasil — Estatísticas de Fraudes no Pix (MED) | API de Dados Abertos (Olinda), serviço `Pix_DadosAbertos`, recurso `EstatisticasFraudesPix`, parâmetro `Database='AAAAMM'` | Coletado em 2026-12-09 (ver `data/raw/manifest.json`) |
| Banco Central do Brasil — Usuários cadastrados no DICT | Mesmo serviço, recurso `PixUsuariosCadastradosDICT` | Coletado em 2026-12-09 |
| Catálogo de dados abertos do BCB | `https://dadosabertos.bcb.gov.br/dataset/pix` | Licença ODbL |
| Página de estatísticas do Pix no site do BCB | `https://www.bcb.gov.br/estabilidadefinanceira/estatisticaspix` | — |

**Cobertura:** jan/2022–out/2026, 58 meses, sem lacunas (verificado por
`verificar_cobertura` em `metrics.py`).

**Definições do BCB (recurso EstatisticasFraudesPix):**
- **Contestação aceita:** o banco reconheceu a fraude e aceitou a disputa no MED.
- **Devolvido integralmente / parcialmente:** valor que voltou à vítima via MED.
- **Não devolvido:** saldo insuficiente, conta encerrada ou motivos diversos.
- **PercentualdeDevolucao:** percentual mensal do valor aceito que foi devolvido
  (o projeto recalcula o percentual do período como devolvido ÷ aceito, ponderado).
- **Bloqueio cautelar:** retenção preventiva do valor antes do julgamento da contestação.

## 2. Estudos citados (contexto — não calculados aqui)

| Estudo | Divulgação | O que diz (resumo) |
|---|---|---|
| INCC / Gasa — *Cibercrime no Brasil: do golpe ao impacto na economia*, 2ª ed. | 04/12/2026 | Até R$ 57,8 bi de PIB não realizado em 12 meses; organizações até R$ 45,8 bi; consumo retraído R$ 16,2 bi; cada R$ 1 roubado tira até R$ 0,76 do PIB; MPMEs 77,2% das perdas privadas (R$ 33,5 bi); 622,6 mil postos em risco (+ 160,3 mil indiretos). Método: matriz insumo-produto do IBGE (modelo fechado); organizações estimadas a partir de dados oficiais do Canadá e do Reino Unido; consumidores: pesquisa Opinium/Gasa com 1.170 adultos (16 mar–13 abr 2026). **Os valores de organizações e de consumidores não devem ser somados** (bases diferentes, com sobreposição possível). |
| Gasa — *O Estado dos Golpes no Brasil 2026* | ago/2026 (período mar/2025–fev/2026) | R$ 21,2 bi de prejuízo; 16,5 mi de vítimas; média de R$ 1.287; 34 bi de tentativas (201 por adulto); WhatsApp em 64% das abordagens; 40% só perceberam o golpe quando avisadas; 42% confiam que reconhecem uma fraude. |
| O Povo+ — compilação dos dados do BCB | 24/07/2026 | R$ 24,52 bi em fraudes no Pix (jan/2022–abr/2026); R$ 2,2 bi devolvidos (8,9%); 53 mi de contestações; 14,12 mi aceitas; ticket médio ~R$ 1.735. **Verificado por este projeto** (janela recalculada: R$ 24,49 bi; 9,0%; 14,13 mi aceitas; 53,11 mi contestadas; ticket R$ 1.734). |

Cobertura jornalística do estudo INCC/Gasa consultada:
- `https://borainvestir.b3.com.br/noticias/cibercrime-provoca-perdas-de-ate-r-578-bilhoes-no-pib-brasileiro/`
- `https://timesbrasil.com.br/brasil/cibercrime-pode-custar-r-578-bilhoes-ao-pib-e-limitar-geracao-de-623-mil-empregos/`

## 3. Normas citadas (contexto regulatório, sem números calculados)

- Resolução BCB nº 103/2021 — cria o Mecanismo Especial de Devolução (MED).
- Resolução BCB nº 493/2025 — cria o MED 2.0 (rastreamento em camadas); obrigatório
  desde 02/02/2026; rastreamento em camadas em produção desde 11/05/2026.
- Resolução BCB nº 403/2024 — limites para aparelhos não cadastrados.
- Prazo formal de contestação no MED: 80 dias a partir do Pix.
