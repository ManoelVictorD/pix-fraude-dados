"""Testes de validação (validate.py) — fail-closed, regra A10."""

import pytest

from pix_fraude_dados.validate import (
    DadoInvalidoError,
    inconsistencia_contestados,
    validar_linha_dict,
    validar_linha_fraude,
)
from tests.conftest import linha_base


def test_linha_valida_passa():
    linha = validar_linha_fraude(linha_base())
    assert linha["AnoMes"] == 202301
    assert isinstance(linha["QtdePixcontestados"], int)


def test_campo_ausente_rejeita():
    linha = linha_base()
    del linha["ValorPixcontestadosaceitos"]
    with pytest.raises(DadoInvalidoError, match="campo ausente"):
        validar_linha_fraude(linha)


def test_campo_nulo_rejeita():
    with pytest.raises(DadoInvalidoError, match="nulo"):
        validar_linha_fraude(linha_base(ValorPixcontestadosaceitos=None))


def test_valor_negativo_rejeita():
    with pytest.raises(DadoInvalidoError, match="negativo"):
        validar_linha_fraude(linha_base(ValorPixcontestadosaceitos=-1.0))


def test_ano_mes_invalido_rejeita():
    with pytest.raises(DadoInvalidoError, match="AnoMes"):
        validar_linha_fraude(linha_base(AnoMes=202313))
    with pytest.raises(DadoInvalidoError, match="AnoMes"):
        validar_linha_fraude(linha_base(AnoMes=199901))


def test_percentual_fora_de_0_100_rejeita():
    with pytest.raises(DadoInvalidoError, match="PercentualdeDevolucao"):
        validar_linha_fraude(linha_base(PercentualdeDevolucao=101.0))


def test_inconsistencia_grande_rejeita():
    # aceitas + rejeitadas = 400 + 600 = 1000; forçar 999 contestados.
    with pytest.raises(DadoInvalidoError, match="contestados"):
        validar_linha_fraude(linha_base(QtdePixcontestados=900))


def test_inconsistencia_pequena_dentro_da_tolerancia_passa():
    # Divergência real do BCB (202602: +1 em ~2,8 mi) — passa, mas é registrada.
    linha = linha_base(QtdePixcontestados=999)
    validar_linha_fraude(linha)
    assert inconsistencia_contestados(linha) == 1


def test_devolvido_maior_que_aceito_rejeita():
    with pytest.raises(DadoInvalidoError, match="devolvido"):
        validar_linha_fraude(
            linha_base(
                ValorPixdevolvidosintegralmente=900000.00,
                ValorPixdevolvidosparcialmente=100000.00,
            )
        )


def test_tipo_errado_rejeita():
    with pytest.raises(DadoInvalidoError, match="não numérico"):
        validar_linha_fraude(linha_base(QtdePixcontestados="1000"))
    with pytest.raises(DadoInvalidoError):
        validar_linha_fraude("não é um dict")


def test_dict_usuarios_valido():
    linha = validar_linha_dict(
        {
            "DataGraficosPix": "2025-08-31",
            "qtdUsuariosPessoaFisica": 160497434,
            "qtdUsuariosPessoaJuridica": 15879761,
            "qtdUsuariosCadastradosDICTTotal": 176377195,
        }
    )
    assert linha["qtdUsuariosCadastradosDICTTotal"] == 176377195


def test_dict_usuarios_inconsistente_rejeita():
    with pytest.raises(DadoInvalidoError, match="PF \\+ PJ"):
        validar_linha_dict(
            {
                "DataGraficosPix": "2025-08-31",
                "qtdUsuariosPessoaFisica": 100,
                "qtdUsuariosPessoaJuridica": 50,
                "qtdUsuariosCadastradosDICTTotal": 999,
            }
        )
