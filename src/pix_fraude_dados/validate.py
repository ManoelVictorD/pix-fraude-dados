"""Validação de dados do BCB (fail-closed, regra A10 da baseline).

Toda linha vinda da API Olinda passa por esta validação ANTES de entrar
na camada Bronze. Linha inválida aborta o pipeline com mensagem clara —
nunca é silenciosamente descartada nem "corrigida" por adivinhação.
"""

from __future__ import annotations

import datetime
import math

# Campos obrigatórios do recurso EstatisticasFraudesPix (BCB Olinda).
CAMPOS_OBRIGATORIOS = (
    "AnoMes",
    "QtdePixcontestados",
    "Qtdecontestacoesaceitas",
    "Qtdecontestacoesrejeitadas",
    "Qtdecontestacoesaceitasacada100mil",
    "QtdeUsuarioscommarcacoesdefraude",
    "QtdeChavesPixcommarcacoesdefraude",
    "ValorPixcontestadosaceitos",
    "QuantidadedevolvidaintegralmentepormeiodoMED",
    "ValorPixdevolvidosintegralmente",
    "QuantidadedevolvidaparcialmentepormeiodoMED",
    "ValorPixdevolvidosparcialmente",
    "ValorPixresidualnaodevolvido",
    "Quantidadedenaodevolvidossaldoinsuficiente",
    "ValorPixnaodevolvidossaldoinsuficiente",
    "Quantidadedenaodevolvidoscontaencerrada",
    "Valornaodevolvidoscontaencerrada",
    "Quantidadedenaodevolvidosmotivosdiversos",
    "ValorPixnaodevolvidosmotivosdiversos",
    "PercentualdeDevolucao",
    "QtdePixbloqueadoscautelarmenteeliberados",
    "ValorPixbloqueadoscautelarmenteeliberados",
    "QtdePixbloqueadoscautelarmenteedevolvidos",
    "ValorPixbloqueadoscautelarmenteedevolvidos",
)

# Campos de contagem (inteiros >= 0) e de valor (decimais >= 0).
CAMPOS_INTEIROS = (
    "QtdePixcontestados",
    "Qtdecontestacoesaceitas",
    "Qtdecontestacoesrejeitadas",
    "QtdeUsuarioscommarcacoesdefraude",
    "QtdeChavesPixcommarcacoesdefraude",
    "QuantidadedevolvidaintegralmentepormeiodoMED",
    "QuantidadedevolvidaparcialmentepormeiodoMED",
    "Quantidadedenaodevolvidossaldoinsuficiente",
    "Quantidadedenaodevolvidoscontaencerrada",
    "Quantidadedenaodevolvidosmotivosdiversos",
    "QtdePixbloqueadoscautelarmenteeliberados",
    "QtdePixbloqueadoscautelarmenteedevolvidos",
)

CAMPOS_VALORES = (
    "ValorPixcontestadosaceitos",
    "ValorPixdevolvidosintegralmente",
    "ValorPixdevolvidosparcialmente",
    "ValorPixresidualnaodevolvido",
    "ValorPixnaodevolvidossaldoinsuficiente",
    "Valornaodevolvidoscontaencerrada",
    "ValorPixnaodevolvidosmotivosdiversos",
    "ValorPixbloqueadoscautelarmenteeliberados",
    "ValorPixbloqueadoscautelarmenteedevolvidos",
)

ANO_MES_MINIMO = 202001
# Teto derivado do ano corrente (não envelhece virando o ano):
# nenhum AnoMes futuro além de dezembro do ano atual é aceito.
ANO_MES_MAXIMO = datetime.date.today().year * 100 + 12

# Tolerância da checagem aceitas + rejeitadas == contestados (unidades).
# O BCB revisa a série mensalmente; divergências de poucas unidades em
# milhões são ruído de revisão, não corrupção. Ver validar_linha_fraude.
TOLERANCIA_CONTESTADOS = 10


class DadoInvalidoError(ValueError):
    """Linha do BCB fora do contrato esperado."""


def _eh_numero(valor: object) -> bool:
    return (
        isinstance(valor, (int, float))
        and not isinstance(valor, bool)
        and math.isfinite(valor)
    )


def validar_linha_fraude(linha: dict, contexto: str = "") -> dict:
    """Valida uma linha de EstatisticasFraudesPix e a devolve normalizada.

    Regras (fail-closed):
    - todos os campos obrigatórios presentes e numéricos (nulo não é aceito
      nestes campos: o BCB publica a série completa; ausência é erro);
    - AnoMes no formato AAAAMM dentro do intervalo esperado;
    - contagens e valores >= 0; PercentualdeDevolucao em [0, 100];
    - consistência interna: aceitas + rejeitadas == contestados;
    - devolvido (integral + parcial) <= valor aceito.
    """
    prefixo = f"[{contexto}] " if contexto else ""
    if not isinstance(linha, dict):
        raise DadoInvalidoError(f"{prefixo}linha não é um objeto JSON")

    for campo in CAMPOS_OBRIGATORIOS:
        if campo not in linha:
            raise DadoInvalidoError(f"{prefixo}campo ausente: {campo}")
        valor = linha[campo]
        if valor is None:
            raise DadoInvalidoError(f"{prefixo}campo nulo: {campo}")
        if not _eh_numero(valor):
            raise DadoInvalidoError(
                f"{prefixo}campo não numérico: {campo}={valor!r}"
            )

    ano_mes = linha["AnoMes"]
    if not isinstance(ano_mes, int) or isinstance(ano_mes, bool):
        raise DadoInvalidoError(f"{prefixo}AnoMes inválido: {ano_mes!r}")
    if not ANO_MES_MINIMO <= ano_mes <= ANO_MES_MAXIMO:
        raise DadoInvalidoError(f"{prefixo}AnoMes fora do intervalo: {ano_mes}")
    if ano_mes % 100 < 1 or ano_mes % 100 > 12:
        raise DadoInvalidoError(f"{prefixo}mês inválido em AnoMes: {ano_mes}")

    for campo in CAMPOS_INTEIROS:
        valor = linha[campo]
        if isinstance(valor, float) and not valor.is_integer():
            raise DadoInvalidoError(
                f"{prefixo}contagem não inteira: {campo}={valor!r}"
            )
        if valor < 0:
            raise DadoInvalidoError(f"{prefixo}valor negativo: {campo}={valor!r}")

    for campo in CAMPOS_VALORES:
        if linha[campo] < 0:
            raise DadoInvalidoError(
                f"{prefixo}valor negativo: {campo}={linha[campo]!r}"
            )

    percentual = linha["PercentualdeDevolucao"]
    if not 0 <= percentual <= 100:
        raise DadoInvalidoError(
            f"{prefixo}PercentualdeDevolucao fora de [0,100]: {percentual!r}"
        )

    # Consistência interna publicada pelo BCB. O dado real tem revisões
    # mensais e pode trazer divergência de poucas unidades (ex.: 202602:
    # aceitas + rejeitadas = contestados + 1, em ~2,8 milhões). Tolerância
    # de 10 unidades: suficiente para o ruído de revisão, pequena demais
    # para esconder corrupção. A divergência é registrada (ver
    # inconsistencia_contestados) e vai para o manifesto da coleta.
    contestados = linha["QtdePixcontestados"]
    aceitas = linha["Qtdecontestacoesaceitas"]
    rejeitadas = linha["Qtdecontestacoesrejeitadas"]
    if abs(aceitas + rejeitadas - contestados) > TOLERANCIA_CONTESTADOS:
        raise DadoInvalidoError(
            f"{prefixo}aceitas + rejeitadas ({aceitas + rejeitadas}) "
            f"!= contestados ({contestados}) em AnoMes {ano_mes}"
        )

    devolvido = (
        linha["ValorPixdevolvidosintegralmente"]
        + linha["ValorPixdevolvidosparcialmente"]
    )
    if devolvido > linha["ValorPixcontestadosaceitos"] + 0.01:
        raise DadoInvalidoError(
            f"{prefixo}devolvido (R$ {devolvido:,.2f}) maior que o valor "
            f"aceito (R$ {linha['ValorPixcontestadosaceitos']:,.2f}) "
            f"em AnoMes {ano_mes}"
        )

    normalizada = {campo: linha[campo] for campo in CAMPOS_OBRIGATORIOS}
    for campo in CAMPOS_INTEIROS:
        normalizada[campo] = int(normalizada[campo])
    return normalizada


def inconsistencia_contestados(linha: dict) -> int:
    """Diferença (aceitas + rejeitadas) - contestados; 0 = consistente.

    Usada para registrar no manifesto as divergências dentro da tolerância.
    """
    return int(
        linha["Qtdecontestacoesaceitas"]
        + linha["Qtdecontestacoesrejeitadas"]
        - linha["QtdePixcontestados"]
    )


def validar_linha_dict(linha: dict, contexto: str = "") -> dict:
    """Valida uma linha de PixUsuariosCadastradosDICT."""
    prefixo = f"[{contexto}] " if contexto else ""
    if not isinstance(linha, dict):
        raise DadoInvalidoError(f"{prefixo}linha não é um objeto JSON")
    for campo in (
        "DataGraficosPix",
        "qtdUsuariosPessoaFisica",
        "qtdUsuariosPessoaJuridica",
        "qtdUsuariosCadastradosDICTTotal",
    ):
        if campo not in linha or linha[campo] is None:
            raise DadoInvalidoError(f"{prefixo}campo ausente ou nulo: {campo}")
    data = linha["DataGraficosPix"]
    if not isinstance(data, str) or len(data) != 10 or data[4] != "-":
        raise DadoInvalidoError(f"{prefixo}DataGraficosPix inválida: {data!r}")
    try:
        datetime.date.fromisoformat(data)
    except ValueError:
        raise DadoInvalidoError(f"{prefixo}DataGraficosPix inválida: {data!r}") from None
    for campo in (
        "qtdUsuariosPessoaFisica",
        "qtdUsuariosPessoaJuridica",
        "qtdUsuariosCadastradosDICTTotal",
    ):
        valor = linha[campo]
        if (
            not _eh_numero(valor)
            or valor < 0
            or (isinstance(valor, float) and not valor.is_integer())
        ):
            raise DadoInvalidoError(f"{prefixo}{campo} inválido: {valor!r}")
    if (
        linha["qtdUsuariosPessoaFisica"] + linha["qtdUsuariosPessoaJuridica"]
        != linha["qtdUsuariosCadastradosDICTTotal"]
    ):
        raise DadoInvalidoError(
            f"{prefixo}PF + PJ != total em {data}"
        )
    return {
        "DataGraficosPix": data,
        "qtdUsuariosPessoaFisica": int(linha["qtdUsuariosPessoaFisica"]),
        "qtdUsuariosPessoaJuridica": int(linha["qtdUsuariosPessoaJuridica"]),
        "qtdUsuariosCadastradosDICTTotal": int(
            linha["qtdUsuariosCadastradosDICTTotal"]
        ),
    }
