"""Métricas da análise — cálculo puro sobre linhas validadas do BCB.

Todas as funções aqui recebem linhas já validadas (ver ``validate.py``)
e devolvem dicionários JSON-serializáveis. Nenhuma função acessa rede,
arquivo ou variável de ambiente: o cálculo é determinístico e testável.

Conceitos (definições do próprio BCB, recurso EstatisticasFraudesPix):
- contestação aceita: o banco reconheceu a fraude e aceitou a disputa;
- devolvido integralmente/parcialmente: valor que voltou à vítima via MED;
- não devolvido: saldo insuficiente, conta encerrada ou motivos diversos;
- PercentualdeDevolucao: percentual do valor aceito que foi devolvido
  naquele mês (o BCB publica o percentual mensal; o percentual do
  período aqui é recalculado como devolvido/aceito, ponderado pelo valor).
"""

from __future__ import annotations

from collections import defaultdict


def _soma(linhas: list[dict], campo: str) -> float:
    return float(sum(linha[campo] for linha in linhas))


def _divisao_segura(numerador: float, denominador: float) -> float | None:
    """Divisão que devolve None em vez de explodir com denominador zero."""
    if denominador == 0:
        return None
    return numerador / denominador


def resumir_periodo(linhas: list[dict]) -> dict:
    """Resumo agregado de um conjunto de meses (ex.: um ano, ou o total)."""
    if not linhas:
        raise ValueError("resumir_periodo recebeu lista vazia")
    valor_aceito = _soma(linhas, "ValorPixcontestadosaceitos")
    devolvido_integral = _soma(linhas, "ValorPixdevolvidosintegralmente")
    devolvido_parcial = _soma(linhas, "ValorPixdevolvidosparcialmente")
    devolvido = devolvido_integral + devolvido_parcial
    nao_devolvido_saldo = _soma(linhas, "ValorPixnaodevolvidossaldoinsuficiente")
    nao_devolvido_conta = _soma(linhas, "Valornaodevolvidoscontaencerrada")
    nao_devolvido_outros = _soma(linhas, "ValorPixnaodevolvidosmotivosdiversos")
    residual = _soma(linhas, "ValorPixresidualnaodevolvido")
    contestados = int(_soma(linhas, "QtdePixcontestados"))
    aceitos = int(_soma(linhas, "Qtdecontestacoesaceitas"))
    rejeitados = int(_soma(linhas, "Qtdecontestacoesrejeitadas"))
    taxa_devolucao = _divisao_segura(devolvido, valor_aceito)
    taxa_aceitacao = _divisao_segura(aceitos, contestados)
    ticket_medio = _divisao_segura(valor_aceito, aceitos)
    return {
        "meses": len(linhas),
        "ano_mes_inicial": min(linha["AnoMes"] for linha in linhas),
        "ano_mes_final": max(linha["AnoMes"] for linha in linhas),
        "valor_aceito": valor_aceito,
        "valor_devolvido_integral": devolvido_integral,
        "valor_devolvido_parcial": devolvido_parcial,
        "valor_devolvido_total": devolvido,
        "taxa_devolucao": taxa_devolucao,
        "valor_nao_devolvido_saldo_insuficiente": nao_devolvido_saldo,
        "valor_nao_devolvido_conta_encerrada": nao_devolvido_conta,
        "valor_nao_devolvido_motivos_diversos": nao_devolvido_outros,
        "valor_residual_nao_devolvido": residual,
        "qtde_contestados": contestados,
        "qtde_aceitos": aceitos,
        "qtde_rejeitados": rejeitados,
        "taxa_aceitacao": taxa_aceitacao,
        "ticket_medio_aceito": ticket_medio,
        "usuarios_com_marcacao_fraude_ultimo_mes": int(
            linhas[-1]["QtdeUsuarioscommarcacoesdefraude"]
        ),
        "chaves_com_marcacao_fraude_ultimo_mes": int(
            linhas[-1]["QtdeChavesPixcommarcacoesdefraude"]
        ),
    }


def agregar_por_ano(linhas: list[dict]) -> list[dict]:
    """Um resumo por ano, ordenado, com o ano anexado a cada resumo."""
    por_ano: dict[int, list[dict]] = defaultdict(list)
    for linha in sorted(linhas, key=lambda item: item["AnoMes"]):
        por_ano[linha["AnoMes"] // 100].append(linha)
    resultado = []
    for ano in sorted(por_ano):
        resumo = resumir_periodo(por_ano[ano])
        resumo["ano"] = ano
        resultado.append(resumo)
    return resultado


def serie_mensal(linhas: list[dict]) -> list[dict]:
    """Série mensal enxuta para gráficos e tabelas do relatório."""
    serie = []
    for linha in sorted(linhas, key=lambda item: item["AnoMes"]):
        valor_aceito = float(linha["ValorPixcontestadosaceitos"])
        devolvido = float(
            linha["ValorPixdevolvidosintegralmente"]
            + linha["ValorPixdevolvidosparcialmente"]
        )
        serie.append(
            {
                "ano_mes": linha["AnoMes"],
                "ano": linha["AnoMes"] // 100,
                "mes": linha["AnoMes"] % 100,
                "valor_aceito": valor_aceito,
                "valor_devolvido": devolvido,
                "taxa_devolucao": _divisao_segura(devolvido, valor_aceito),
                "qtde_aceitos": int(linha["Qtdecontestacoesaceitas"]),
                "qtde_contestados": int(linha["QtdePixcontestados"]),
                "taxa_aceitacao": _divisao_segura(
                    linha["Qtdecontestacoesaceitas"],
                    linha["QtdePixcontestados"],
                ),
                "aceitos_por_100mil": float(
                    linha["Qtdecontestacoesaceitasacada100mil"]
                ),
                "ticket_medio": _divisao_segura(
                    valor_aceito, linha["Qtdecontestacoesaceitas"]
                ),
            }
        )
    return serie


def bloqueios_cautelares(linhas: list[dict]) -> dict:
    """Bloqueios cautelares: quanto foi retido, liberado e devolvido."""
    liberados_qtde = int(_soma(linhas, "QtdePixbloqueadoscautelarmenteeliberados"))
    liberados_valor = _soma(linhas, "ValorPixbloqueadoscautelarmenteeliberados")
    devolvidos_qtde = int(_soma(linhas, "QtdePixbloqueadoscautelarmenteedevolvidos"))
    devolvidos_valor = _soma(linhas, "ValorPixbloqueadoscautelarmenteedevolvidos")
    total_qtde = liberados_qtde + devolvidos_qtde
    total_valor = liberados_valor + devolvidos_valor
    return {
        "qtde_liberados": liberados_qtde,
        "valor_liberados": liberados_valor,
        "qtde_devolvidos": devolvidos_qtde,
        "valor_devolvidos": devolvidos_valor,
        "qtde_total_bloqueado": total_qtde,
        "valor_total_bloqueado": total_valor,
        "fatia_devolvida_qtde": _divisao_segura(devolvidos_qtde, total_qtde),
        "fatia_devolvida_valor": _divisao_segura(devolvidos_valor, total_valor),
    }


def verificar_cobertura(linhas: list[dict]) -> dict:
    """Checagem de cobertura da série: meses presentes e meses faltantes."""
    meses = sorted(linha["AnoMes"] for linha in linhas)
    if not meses:
        return {"meses_presentes": 0, "meses_faltantes": [], "completa": False}
    faltantes: list[int] = []
    ano, mes = meses[0] // 100, meses[0] % 100
    fim_ano, fim_mes = meses[-1] // 100, meses[-1] % 100
    while (ano, mes) <= (fim_ano, fim_mes):
        codigo = ano * 100 + mes
        if codigo not in set(meses):
            faltantes.append(codigo)
        mes += 1
        if mes == 13:
            ano, mes = ano + 1, 1
    return {
        "meses_presentes": len(meses),
        "ano_mes_inicial": meses[0],
        "ano_mes_final": meses[-1],
        "meses_faltantes": faltantes,
        "completa": not faltantes,
    }


def calcular_metricas(linhas: list[dict]) -> dict:
    """Monta o documento completo de métricas do relatório."""
    linhas = sorted(linhas, key=lambda item: item["AnoMes"])
    cobertura = verificar_cobertura(linhas)
    total = resumir_periodo(linhas)
    por_ano = agregar_por_ano(linhas)
    # Janela citada pela imprensa (O Povo+, jul/2026): jan/2022–abr/2026.
    janela = [linha for linha in linhas if 202201 <= linha["AnoMes"] <= 202604]
    janela_resumo = resumir_periodo(janela) if janela else None
    return {
        "cobertura": cobertura,
        "total": total,
        "por_ano": por_ano,
        "janela_2022_2026_04": janela_resumo,
        "serie_mensal": serie_mensal(linhas),
        "bloqueios_cautelares": bloqueios_cautelares(linhas),
    }
