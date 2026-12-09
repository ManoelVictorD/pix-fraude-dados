"""Testes de métricas (metrics.py) — valores conferidos à mão.

Fixture (duas_linhas):
- jan/2023: aceito R$ 800.000, devolvido R$ 160.000 (100k + 60k),
  400 aceitas de 1.000 contestadas.
- fev/2023: aceito R$ 1.000.000, devolvido R$ 300.000 (200k + 100k),
  500 aceitas de 2.000 contestadas.
Totais: aceito R$ 1.800.000; devolvido R$ 460.000 (25,555...%);
900 aceitas de 3.000 contestadas (30%); ticket médio R$ 2.000.
"""

import pytest

from pix_fraude_dados.metrics import (
    agregar_por_ano,
    bloqueios_cautelares,
    calcular_metricas,
    resumir_periodo,
    serie_mensal,
    verificar_cobertura,
)


def test_resumo_totais(linhas_validas):
    resumo = resumir_periodo(linhas_validas)
    assert resumo["valor_aceito"] == pytest.approx(1_800_000.00)
    assert resumo["valor_devolvido_total"] == pytest.approx(460_000.00)
    assert resumo["taxa_devolucao"] == pytest.approx(460_000 / 1_800_000)
    assert resumo["qtde_aceitos"] == 900
    assert resumo["qtde_contestados"] == 3000
    assert resumo["taxa_aceitacao"] == pytest.approx(0.30)
    assert resumo["ticket_medio_aceito"] == pytest.approx(2000.00)


def test_resumo_por_ano(linhas_validas):
    anos = agregar_por_ano(linhas_validas)
    assert len(anos) == 1
    assert anos[0]["ano"] == 2023
    assert anos[0]["valor_aceito"] == pytest.approx(1_800_000.00)


def test_serie_mensal(linhas_validas):
    serie = serie_mensal(linhas_validas)
    assert [s["ano_mes"] for s in serie] == [202301, 202302]
    assert serie[0]["taxa_devolucao"] == pytest.approx(0.20)
    assert serie[1]["taxa_devolucao"] == pytest.approx(0.30)
    assert serie[0]["ticket_medio"] == pytest.approx(2000.00)


def test_bloqueios_cautelares(linhas_validas):
    # jan: 5.000 liberados + 500 devolvidos; fev: iguais (fixture repete).
    resultado = bloqueios_cautelares(linhas_validas)
    assert resultado["qtde_total_bloqueado"] == 11_000
    assert resultado["valor_total_bloqueado"] == pytest.approx(18_200_000.00)
    assert resultado["fatia_devolvida_valor"] == pytest.approx(
        200_000 / 18_200_000
    )


def test_cobertura_completa(linhas_validas):
    cobertura = verificar_cobertura(linhas_validas)
    assert cobertura["completa"] is True
    assert cobertura["meses_faltantes"] == []


def test_cobertura_detecta_lacuna(linhas_validas):
    from tests.conftest import linha_base

    linhas = [linha_base(AnoMes=202301), linha_base(AnoMes=202303)]
    cobertura = verificar_cobertura(linhas)
    assert cobertura["completa"] is False
    assert cobertura["meses_faltantes"] == [202302]


def test_resumo_lista_vazia_erro():
    with pytest.raises(ValueError):
        resumir_periodo([])


def test_calcular_metricas_estrutura(linhas_validas):
    metricas = calcular_metricas(linhas_validas)
    assert metricas["cobertura"]["meses_presentes"] == 2
    assert metricas["total"]["valor_aceito"] == pytest.approx(1_800_000.00)
    assert len(metricas["serie_mensal"]) == 2
    assert metricas["janela_2022_2026_04"] is not None
