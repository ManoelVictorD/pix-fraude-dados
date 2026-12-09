#!/usr/bin/env python3
"""Constrói o dataset (Bronze -> Silver -> Gold) a partir de data/raw/.

Uso:
    python scripts/build_dataset.py

Lê data/raw/bcb_fraudes_pix.json (já validado na coleta; revalida aqui
por defesa em profundidade), constrói o banco DuckDB em
data/processed/pix_fraude.duckdb e exporta os CSVs Gold + metricas.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pix_fraude_dados.build import construir
from pix_fraude_dados.validate import validar_linha_fraude

RAIZ = Path(__file__).resolve().parents[1]


def main() -> int:
    caminho_raw = RAIZ / "data" / "raw" / "bcb_fraudes_pix.json"
    if not caminho_raw.exists():
        print(
            "ERRO: data/raw/bcb_fraudes_pix.json não existe. "
            "Rode scripts/fetch_bcb.py primeiro.",
            file=sys.stderr,
        )
        return 1
    brutas = json.loads(caminho_raw.read_text(encoding="utf-8"))
    validadas = [
        validar_linha_fraude(linha, contexto=f"build/{linha.get('AnoMes')}")
        for linha in brutas
    ]
    metricas = construir(
        validadas,
        caminho_duckdb=RAIZ / "data" / "processed" / "pix_fraude.duckdb",
        diretorio_saida=RAIZ / "data" / "processed",
    )
    cobertura = metricas["cobertura"]
    print(
        f"Dataset construído: {cobertura['meses_presentes']} meses "
        f"({cobertura['ano_mes_inicial']}..{cobertura['ano_mes_final']}), "
        f"faltantes: {cobertura['meses_faltantes'] or 'nenhum'}"
    )
    print(
        "Valor aceito total: "
        f"R$ {metricas['total']['valor_aceito']:,.2f} | "
        f"devolução: {metricas['total']['taxa_devolucao']:.2%}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
