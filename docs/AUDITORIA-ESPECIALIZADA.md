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
