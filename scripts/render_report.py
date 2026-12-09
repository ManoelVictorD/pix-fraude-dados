#!/usr/bin/env python3
"""Regenera o relatório HTML (report/index.html) a partir de metricas.json.

Uso:
    python scripts/render_report.py [--data YYYY-MM-DD]

O relatório é estático (HTML + CSS, sem JavaScript, sem recurso externo).
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pix_fraude_dados.report import gerar_relatorio

RAIZ = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description="Gera o relatório HTML.")
    parser.add_argument(
        "--data",
        default=date.today().isoformat(),
        help="Data de geração exibida no relatório (AAAA-MM-DD).",
    )
    args = parser.parse_args()

    metricas = json.loads(
        (RAIZ / "data" / "processed" / "metricas.json").read_text(
            encoding="utf-8"
        )
    )
    contexto = json.loads(
        (RAIZ / "data" / "raw" / "contexto_estudos.json").read_text(
            encoding="utf-8"
        )
    )
    saida = gerar_relatorio(
        metricas,
        contexto,
        RAIZ / "report" / "index.html",
        gerado_em=args.data,
    )
    print(f"Relatório gerado -> {saida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
