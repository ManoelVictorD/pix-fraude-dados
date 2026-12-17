"""Pipeline medallion (Bronze -> Silver -> Gold) com DuckDB + Polars.

- Bronze: linhas validadas do BCB, como chegaram (só a validação de
  ``validate.py``; nenhum valor é alterado).
- Silver: tipagem explícita, colunas derivadas (ano, mes, taxas) e
  checagens de qualidade (nulos, duplicatas, consistência).
- Gold: agregados prontos para consumo (por ano, série mensal) + o
  documento ``metricas.json``.

O banco DuckDB é um artefato gerado (``data/processed/pix_fraude.duckdb``)
e NÃO é commitado: ele é reconstruído do zero pelo ``build_dataset.py``
a partir de ``data/raw/``. O que é commitado são os CSVs Gold e o
``metricas.json`` — legíveis sem nenhuma ferramenta.
"""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import polars as pl

from .metrics import agregar_por_ano, calcular_metricas, serie_mensal

COLUNAS_SILVER = [
    "ano_mes",
    "ano",
    "mes",
    "qtde_contestados",
    "qtde_aceitas",
    "qtde_rejeitadas",
    "aceitas_por_100mil",
    "usuarios_marcacao_fraude",
    "chaves_marcacao_fraude",
    "valor_aceito",
    "qtde_devolvido_integral",
    "valor_devolvido_integral",
    "qtde_devolvido_parcial",
    "valor_devolvido_parcial",
    "valor_residual_nao_devolvido",
    "qtde_nao_devolvido_saldo_insuficiente",
    "valor_nao_devolvido_saldo_insuficiente",
    "qtde_nao_devolvido_conta_encerrada",
    "valor_nao_devolvido_conta_encerrada",
    "qtde_nao_devolvido_motivos_diversos",
    "valor_nao_devolvido_motivos_diversos",
    "percentual_devolucao_bcb",
    "qtde_bloqueados_liberados",
    "valor_bloqueados_liberados",
    "qtde_bloqueados_devolvidos",
    "valor_bloqueados_devolvidos",
    "valor_devolvido_total",
    "taxa_devolucao",
    "taxa_aceitacao",
    "ticket_medio_aceito",
]


def linhas_para_silver(linhas: list[dict]) -> pl.DataFrame:
    """Converte linhas validadas para o DataFrame Silver (tipado)."""
    registros = []
    for linha in sorted(linhas, key=lambda linha: linha["AnoMes"]):
        valor_aceito = float(linha["ValorPixcontestadosaceitos"])
        devolvido = float(
            linha["ValorPixdevolvidosintegralmente"]
            + linha["ValorPixdevolvidosparcialmente"]
        )
        registros.append(
            {
                "ano_mes": int(linha["AnoMes"]),
                "ano": int(linha["AnoMes"]) // 100,
                "mes": int(linha["AnoMes"]) % 100,
                "qtde_contestados": int(linha["QtdePixcontestados"]),
                "qtde_aceitas": int(linha["Qtdecontestacoesaceitas"]),
                "qtde_rejeitadas": int(linha["Qtdecontestacoesrejeitadas"]),
                "aceitas_por_100mil": float(
                    linha["Qtdecontestacoesaceitasacada100mil"]
                ),
                "usuarios_marcacao_fraude": int(
                    linha["QtdeUsuarioscommarcacoesdefraude"]
                ),
                "chaves_marcacao_fraude": int(
                    linha["QtdeChavesPixcommarcacoesdefraude"]
                ),
                "valor_aceito": valor_aceito,
                "qtde_devolvido_integral": int(
                    linha["QuantidadedevolvidaintegralmentepormeiodoMED"]
                ),
                "valor_devolvido_integral": float(
                    linha["ValorPixdevolvidosintegralmente"]
                ),
                "qtde_devolvido_parcial": int(
                    linha["QuantidadedevolvidaparcialmentepormeiodoMED"]
                ),
                "valor_devolvido_parcial": float(
                    linha["ValorPixdevolvidosparcialmente"]
                ),
                "valor_residual_nao_devolvido": float(
                    linha["ValorPixresidualnaodevolvido"]
                ),
                "qtde_nao_devolvido_saldo_insuficiente": int(
                    linha["Quantidadedenaodevolvidossaldoinsuficiente"]
                ),
                "valor_nao_devolvido_saldo_insuficiente": float(
                    linha["ValorPixnaodevolvidossaldoinsuficiente"]
                ),
                "qtde_nao_devolvido_conta_encerrada": int(
                    linha["Quantidadedenaodevolvidoscontaencerrada"]
                ),
                "valor_nao_devolvido_conta_encerrada": float(
                    linha["Valornaodevolvidoscontaencerrada"]
                ),
                "qtde_nao_devolvido_motivos_diversos": int(
                    linha["Quantidadedenaodevolvidosmotivosdiversos"]
                ),
                "valor_nao_devolvido_motivos_diversos": float(
                    linha["ValorPixnaodevolvidosmotivosdiversos"]
                ),
                "percentual_devolucao_bcb": float(
                    linha["PercentualdeDevolucao"]
                ),
                "qtde_bloqueados_liberados": int(
                    linha["QtdePixbloqueadoscautelarmenteeliberados"]
                ),
                "valor_bloqueados_liberados": float(
                    linha["ValorPixbloqueadoscautelarmenteeliberados"]
                ),
                "qtde_bloqueados_devolvidos": int(
                    linha["QtdePixbloqueadoscautelarmenteedevolvidos"]
                ),
                "valor_bloqueados_devolvidos": float(
                    linha["ValorPixbloqueadoscautelarmenteedevolvidos"]
                ),
                "valor_devolvido_total": devolvido,
                "taxa_devolucao": (
                    devolvido / valor_aceito if valor_aceito else None
                ),
                "taxa_aceitacao": (
                    int(linha["Qtdecontestacoesaceitas"])
                    / int(linha["QtdePixcontestados"])
                    if linha["QtdePixcontestados"]
                    else None
                ),
                "ticket_medio_aceito": (
                    valor_aceito / int(linha["Qtdecontestacoesaceitas"])
                    if linha["Qtdecontestacoesaceitas"]
                    else None
                ),
            }
        )
    df = pl.DataFrame(registros, schema_overrides={
        "ano_mes": pl.Int64,
        "ano": pl.Int64,
        "mes": pl.Int64,
    })
    return df.select(COLUNAS_SILVER)


def construir(
    linhas: list[dict],
    caminho_duckdb: Path,
    diretorio_saida: Path,
) -> dict:
    """Roda Bronze -> Silver -> Gold e grava os artefatos.

    Devolve o documento de métricas (o mesmo de ``metricas.json``).
    Levanta ValueError se alguma checagem de qualidade falhar.
    """
    if not linhas:
        raise ValueError("nenhuma linha para construir o dataset")
    diretorio_saida.mkdir(parents=True, exist_ok=True)
    caminho_duckdb.parent.mkdir(parents=True, exist_ok=True)
    if caminho_duckdb.exists():
        caminho_duckdb.unlink()

    silver = linhas_para_silver(linhas)

    # Checagens de qualidade da Silver (fail-closed).
    if silver["ano_mes"].n_unique() != silver.height:
        raise ValueError("Silver contém AnoMes duplicado")
    if silver.null_count().sum_horizontal().item() != 0:
        raise ValueError("Silver contém valores nulos")
    if (silver["valor_aceito"] < 0).any():
        raise ValueError("Silver contém valor_aceito negativo")

    metricas = calcular_metricas(linhas)

    con = duckdb.connect(str(caminho_duckdb))
    try:
        # Bronze: o dado como chegou (linhas validadas, sem transformação).
        con.register("bronze_df", silver.to_arrow())
        con.execute("CREATE TABLE bronze_fraudes_pix AS SELECT * FROM bronze_df")
        con.execute("CREATE TABLE silver_fraudes_pix AS SELECT * FROM bronze_fraudes_pix")
        # Gold: agregados por ano (SQL versionado, não código ad hoc).
        con.execute(
            """
            CREATE TABLE gold_fraudes_por_ano AS
            SELECT
                ano,
                COUNT(*) AS meses,
                SUM(valor_aceito) AS valor_aceito,
                SUM(valor_devolvido_total) AS valor_devolvido_total,
                SUM(valor_devolvido_total) / NULLIF(SUM(valor_aceito), 0)
                    AS taxa_devolucao,
                SUM(qtde_contestados) AS qtde_contestados,
                SUM(qtde_aceitas) AS qtde_aceitas,
                SUM(qtde_aceitas) / NULLIF(SUM(qtde_contestados), 0)
                    AS taxa_aceitacao,
                SUM(valor_aceito) / NULLIF(SUM(qtde_aceitas), 0)
                    AS ticket_medio_aceito
            FROM silver_fraudes_pix
            GROUP BY ano
            ORDER BY ano
            """
        )
    finally:
        con.close()

    # Gold exportado em CSV (artefato commitado, legível sem ferramenta).
    silver.write_csv(diretorio_saida / "fraudes_mensal.csv")
    gold_ano = pl.DataFrame(agregar_por_ano(linhas))
    gold_ano.write_csv(diretorio_saida / "fraudes_por_ano.csv")
    pl.DataFrame(serie_mensal(linhas)).write_csv(
        diretorio_saida / "serie_mensal.csv"
    )
    (diretorio_saida / "metricas.json").write_text(
        json.dumps(metricas, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return metricas
