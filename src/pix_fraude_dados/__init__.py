"""pix-fraude-dados — análise reproduzível das fraudes no Pix (BCB).

Dados públicos do Banco Central do Brasil (API Olinda, serviço
Pix_DadosAbertos), processados localmente com DuckDB + Polars em
arquitetura medallion (Bronze -> Silver -> Gold).

Nenhum número neste pacote é inventado: todo valor exibido no relatório
vem do dataset público do BCB ou de estudo citado com fonte (ver
``docs/fontes.md``). Valores citados de estudos externos ficam
isolados em ``data/raw/contexto_estudos.json`` e nunca se misturam
às métricas calculadas sobre o dado do BCB.
"""

__version__ = "1.0.0"
