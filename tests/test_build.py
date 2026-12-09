"""Testes do pipeline medallion (build.py) com DuckDB + Polars."""

import duckdb
import polars as pl

from pix_fraude_dados.build import construir


def test_build_gera_gold_e_csvs(linhas_validas, tmp_path):
    metricas = construir(
        linhas_validas,
        caminho_duckdb=tmp_path / "teste.duckdb",
        diretorio_saida=tmp_path / "processed",
    )
    assert (tmp_path / "processed" / "fraudes_mensal.csv").exists()
    assert (tmp_path / "processed" / "fraudes_por_ano.csv").exists()
    assert (tmp_path / "processed" / "serie_mensal.csv").exists()
    assert (tmp_path / "processed" / "metricas.json").exists()
    assert metricas["total"]["valor_aceito"] == 1_800_000.00

    silver = pl.read_csv(tmp_path / "processed" / "fraudes_mensal.csv")
    assert silver.height == 2
    assert silver["valor_aceito"].sum() == 1_800_000.00

    con = duckdb.connect(str(tmp_path / "teste.duckdb"))
    try:
        tabelas = {
            r[0]
            for r in con.execute("SHOW TABLES").fetchall()
        }
        assert {"bronze_fraudes_pix", "silver_fraudes_pix", "gold_fraudes_por_ano"} <= tabelas
        ouro = con.execute(
            "SELECT valor_aceito FROM gold_fraudes_por_ano WHERE ano = 2023"
        ).fetchone()
        assert ouro[0] == 1_800_000.00
    finally:
        con.close()


def test_build_rejeita_lista_vazia(tmp_path):
    import pytest

    with pytest.raises(ValueError):
        construir([], tmp_path / "t.duckdb", tmp_path / "p")
