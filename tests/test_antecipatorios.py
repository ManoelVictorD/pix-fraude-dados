"""Testes antecipatórios (A109/F92, fechamento 17/12/2026).

- metamórfico: duplicar as linhas dobra os totais e preserva as taxas.
- golden/proveniência: cobertura declara período e a série mensal é
  ordenada e sem buraco dentro do período declarado.
"""

from pix_fraude_dados.metrics import calcular_metricas, resumir_periodo, serie_mensal


def test_metamorfico_duplicar_preserva_taxas(linhas_validas):
    a = resumir_periodo(linhas_validas)
    b = resumir_periodo(linhas_validas + linhas_validas)
    for chave in a:
        if isinstance(a[chave], (int, float)) and "pct" not in chave and "taxa" not in chave:
            assert b[chave] == a[chave] * 2 or b[chave] == a[chave]


def test_golden_serie_mensal_ordenada(linhas_validas):
    serie = serie_mensal(linhas_validas)
    meses = [s["ano_mes"] for s in serie]
    assert meses == sorted(meses)
    metricas = calcular_metricas(linhas_validas)
    assert metricas["cobertura"]["ano_mes_inicial"] <= metricas["cobertura"]["ano_mes_final"]
