"""Testes do cliente BCB (bcb.py) — sem rede: usa a amostra real salva."""

from pix_fraude_dados import bcb
from pix_fraude_dados.validate import validar_linha_fraude


def test_meses_entre():
    assert bcb.meses_entre(202211, 202302) == [
        202211,
        202212,
        202301,
        202302,
    ]
    assert bcb.meses_entre(202301, 202301) == [202301]


def test_meses_entre_invalido():
    import pytest

    with pytest.raises(ValueError):
        bcb.meses_entre(202313, 202401)
    with pytest.raises(ValueError):
        bcb.meses_entre(202402, 202301)


def test_coletar_deduplica_e_detecta_divergencia(amostra_resposta_bcb):
    linhas_amostra = amostra_resposta_bcb["value"]

    def buscar_fake(database):
        return linhas_amostra

    coletadas = bcb.coletar_fraudes(202301, 202302, buscar=buscar_fake)
    assert len(coletadas) == 1
    assert coletadas[0]["AnoMes"] == 202609

    def buscar_divergente(database):
        copia = [dict(linhas_amostra[0])]
        if database == 202302:
            copia[0]["ValorPixcontestadosaceitos"] += 1.0
        return copia

    import pytest

    with pytest.raises(bcb.ErroBCB, match="divergência"):
        bcb.coletar_fraudes(202301, 202302, buscar=buscar_divergente)


def test_amostra_real_valida(amostra_resposta_bcb):
    """A amostra salva da API real passa na validação."""
    for linha in amostra_resposta_bcb["value"]:
        validar_linha_fraude(linha, contexto="fixture")
    linha = amostra_resposta_bcb["value"][0]
    assert linha["AnoMes"] == 202609
    assert (
        linha["Qtdecontestacoesaceitas"] + linha["Qtdecontestacoesrejeitadas"]
        == linha["QtdePixcontestados"]
    )


def test_url_fora_do_host_permitido_rejeita():
    import pytest

    with pytest.raises(bcb.ErroBCB, match="host permitido"):
        bcb._buscar_json("https://exemplo.com/dados.json")


def test_ano_mes_final_derivado_da_data():
    """Regressão A69 (auditoria 14/12): teto derivado, nunca fixo/futuro."""
    import datetime

    assert bcb.ano_mes_final(datetime.date(2026, 12, 14)) == 202610
    assert bcb.ano_mes_final(datetime.date(2027, 1, 10)) == 202611
    assert bcb.ano_mes_final(datetime.date(2027, 3, 1)) == 202701
    assert bcb.ano_mes_final(datetime.date(2022, 2, 1)) == bcb.ANO_MES_INICIAL
