"""ESP-14: pares de valores dos parâmetros do resumo do período.

Modelo: meses no período, fração devolvida e fração aceita interagem no
resumo. Par inviável declarado: devolução maior que o valor aceito não
entra, porque a fonte do Banco Central não produz esse estado.
"""

from __future__ import annotations

import itertools

from pix_fraude_dados.metrics import resumir_periodo

MODELO = {
    "meses": [1, 3, 12],
    "fracao_devolvida": [0.0, 0.094, 0.5],
    "fracao_aceita": [0.2, 0.4, 0.9],
}


def casos_de_pares(modelo):
    nomes = list(modelo)
    combinacoes = [
        dict(zip(nomes, valores, strict=True))
        for valores in itertools.product(*(modelo[n] for n in nomes))
    ]
    pares = set()
    for i, a in enumerate(nomes):
        for b in nomes[i + 1:]:
            for va in modelo[a]:
                for vb in modelo[b]:
                    pares.add((a, va, b, vb))
    cobertos = set()
    casos = []

    def pares_do_caso(caso):
        lista = []
        for i, a in enumerate(nomes):
            for b in nomes[i + 1:]:
                lista.append((a, caso[a], b, caso[b]))
        return lista

    while len(cobertos) < len(pares):
        melhor = max(
            combinacoes,
            key=lambda c: sum(1 for k in pares_do_caso(c) if k not in cobertos),
        )
        ganho = sum(1 for k in pares_do_caso(melhor) if k not in cobertos)
        assert ganho > 0
        casos.append(melhor)
        cobertos.update(pares_do_caso(melhor))
    return casos, len(cobertos) / len(pares), len(combinacoes)


def linha(ano_mes, fracao_devolvida, fracao_aceita):
    aceito = 800000.0
    devolvido = aceito * fracao_devolvida
    contestados = 1000
    aceitos = int(contestados * fracao_aceita)
    return {
        "AnoMes": ano_mes,
        "QtdePixcontestados": contestados,
        "Qtdecontestacoesaceitas": aceitos,
        "Qtdecontestacoesrejeitadas": contestados - aceitos,
        "QtdeUsuarioscommarcacoesdefraude": 100,
        "QtdeChavesPixcommarcacoesdefraude": 110,
        "ValorPixcontestadosaceitos": aceito,
        "ValorPixdevolvidosintegralmente": devolvido * 0.625,
        "ValorPixdevolvidosparcialmente": devolvido * 0.375,
        "ValorPixresidualnaodevolvido": 40000.0,
        "ValorPixnaodevolvidossaldoinsuficiente": 500000.0,
        "Valornaodevolvidoscontaencerrada": 20000.0,
        "ValorPixnaodevolvidosmotivosdiversos": 10000.0,
    }


def test_pares_do_resumo_do_periodo():
    casos, cobertura, produto = casos_de_pares(MODELO)
    assert cobertura == 1.0
    assert len(casos) < produto
    for caso in casos:
        linhas = [
            linha(202301 + i, caso["fracao_devolvida"], caso["fracao_aceita"])
            for i in range(caso["meses"])
        ]
        resumo = resumir_periodo(linhas)
        assert resumo["meses"] == caso["meses"]
        assert abs(resumo["taxa_devolucao"] - caso["fracao_devolvida"]) < 1e-9
        assert abs(resumo["taxa_aceitacao"] - caso["fracao_aceita"]) < 1e-9
        assert resumo["ticket_medio_aceito"] > 0
