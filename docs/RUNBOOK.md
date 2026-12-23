# Runbook de operacao: pix-fraude-dados

Procedimento derivado do README, dos workflows em `.github/workflows/`
e de `docs/SLO.md` e `docs/ROLLBACK.md` deste repositorio. Nada aqui
foi inventado: sem endpoint, contato ou etapa que o repositorio nao
tenha.

## Escopo

Analise reproduzivel das fraudes no Pix a partir do dado aberto do
Banco Central: coleta, validacao linha a linha, processamento em
DuckDB e Polars e relatorio HTML publicado, com notebook que
re-executa ate os mesmos numeros. Sem dado pessoal: dataset
agregado e publico, sem conta, sem login e sem cookie.

## Subida local

Comandos do README, na raiz do repositorio:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Python 3.12, como registra o README. O relatorio gerado fica em
`report/` e a suite Python roda com pytest a partir das
dependencias de desenvolvimento do repositorio.

## Publicacao

O relatorio publica a partir da branch principal com `ci.yml`
verde no commit. Numero novo so entra com a coleta do BCB validada
e o manifesto com `coletado_em` dentro da validade: relatorio com
dado vencido nao e republicado como se fosse atual.

## Saude e verificacao

- Frescor: `frescor-dados.yml` falha quando o manifesto do BCB
  passa da validade de 45 dias da serie mensal.
- CI de push: `ci.yml`, `fuzz.yml`, `secret-scan.yml`,
  `scorecard.yml`, `socket.yml` e `pre-commit.yml`.
- Orcamento do relatorio: `npm run perf-budget`, sobre
  `report/index.html` e `report/styles.css`.
- Objetivo de `docs/SLO.md`: demonstracao ou servico disponivel e
  integro, com orcamento de erro mensal de 1% das verificacoes de
  uptime quando ha uptime. Falha de deteccao so fecha com recuperacao
  verificada, nunca por silencio.
- Nunca acesse a URL do canario A49, em nenhuma hipotese: ela existe
  para detectar acesso indevido, nao para teste.

## Incidente

- Dado do BCB corrompido ou fonte mudando de contrato: pare a
  coleta e a publicacao do relatorio e preserve os dados brutos,
  como manda `docs/INCIDENT-RESPONSE.md`.
- Numero publicado errado: corrija a partir do dado bruto
  validado, registre a correcao no repositorio e no relatorio, com
  prazo de 24 horas para problema que afete numero publicado.
- Reporte de seguranca: e-mail publicado em `SECURITY.md`, com
  resposta em ate 7 dias e correcao critica em ate 24 horas apos a
  confirmacao.
- Registre o observado, o commit em producao e o horario antes de
  corrigir. Correcao entra pelo fluxo normal, com CI verde, nunca por
  edicao direta no artefato publicado.
- Vulnerabilidade ou segredo exposto nunca vai para issue publica:
  siga o canal privado de `SECURITY.md`. Duvida de uso e bug sem
  detalhe exploravel seguem os templates citados em `SUPPORT.md`.

## Rollback

1. Identifique a ultima release ou tag boa em GitHub Releases.
2. Restaure o artefato dela sem tocar dado do usuario.
3. Verifique a demonstracao abrindo, o console limpo e a suite verde
   no commit restaurado.
4. Registre causa e correcao no CHANGELOG antes de nova release.
Relatorio: republicar o artefato da release anterior, com o
manifesto de coleta correspondente.
Drill: exercitar este roteiro a cada release maior, como manda
`docs/ROLLBACK.md`.
