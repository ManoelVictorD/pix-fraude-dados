"""Fixtures compartilhadas: linhas do BCB (reais na forma, sintéticas no valor)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


def linha_base(**overrides) -> dict:
    linha = {
        "AnoMes": 202301,
        "QtdePixcontestados": 1000,
        "Qtdecontestacoesaceitas": 400,
        "Qtdecontestacoesrejeitadas": 600,
        "Qtdecontestacoesaceitasacada100mil": 4.0,
        "QtdeUsuarioscommarcacoesdefraude": 100,
        "QtdeChavesPixcommarcacoesdefraude": 110,
        "ValorPixcontestadosaceitos": 800000.00,
        "QuantidadedevolvidaintegralmentepormeiodoMED": 50,
        "ValorPixdevolvidosintegralmente": 100000.00,
        "QuantidadedevolvidaparcialmentepormeiodoMED": 60,
        "ValorPixdevolvidosparcialmente": 60000.00,
        "ValorPixresidualnaodevolvido": 40000.00,
        "Quantidadedenaodevolvidossaldoinsuficiente": 200,
        "ValorPixnaodevolvidossaldoinsuficiente": 500000.00,
        "Quantidadedenaodevolvidoscontaencerrada": 20,
        "Valornaodevolvidoscontaencerrada": 40000.00,
        "Quantidadedenaodevolvidosmotivosdiversos": 10,
        "ValorPixnaodevolvidosmotivosdiversos": 20000.00,
        "PercentualdeDevolucao": 20.0,
        "QtdePixbloqueadoscautelarmenteeliberados": 5000,
        "ValorPixbloqueadoscautelarmenteeliberados": 9000000.00,
        "QtdePixbloqueadoscautelarmenteedevolvidos": 500,
        "ValorPixbloqueadoscautelarmenteedevolvidos": 100000.00,
    }
    linha.update(overrides)
    return linha


def duas_linhas() -> list[dict]:
    """Duas linhas (jan e fev/2023) com valores fáceis de conferir à mão."""
    return [
        linha_base(),
        linha_base(
            AnoMes=202302,
            QtdePixcontestados=2000,
            Qtdecontestacoesaceitas=500,
            Qtdecontestacoesrejeitadas=1500,
            ValorPixcontestadosaceitos=1000000.00,
            ValorPixdevolvidosintegralmente=200000.00,
            ValorPixdevolvidosparcialmente=100000.00,
            PercentualdeDevolucao=30.0,
        ),
    ]


@pytest.fixture()
def linhas_validas() -> list[dict]:
    return duas_linhas()


@pytest.fixture()
def amostra_resposta_bcb() -> dict:
    """Amostra real da API Olinda (1 mês), para o teste do parser."""
    return json.loads((FIXTURES / "resposta_bcb_amostra.json").read_text(encoding="utf-8"))
