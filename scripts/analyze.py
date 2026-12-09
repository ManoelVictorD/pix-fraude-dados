#!/usr/bin/env python3
"""Recalcula metricas.json a partir de data/raw/ (sem reconstruir o DuckDB).

Uso:
    python scripts/analyze.py

Útil para verificar que metricas.json commitado corresponde ao dado
bruto commitado (o CI roda este script e compara o resultado).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pix_fraude_dados.metrics import calcular_metricas
from pix_fraude_dados.validate import validar_linha_fraude

RAIZ = Path(__file__).resolve().parents[1]


def main() -> int:
    caminho_raw = RAIZ / "data" / "raw" / "bcb_fraudes_pix.json"
    if not caminho_raw.exists():
        print(
            "ERRO: data/raw/bcb_fraudes_pix.json não existe.",
            file=sys.stderr,
        )
        return 1
    brutas = json.loads(caminho_raw.read_text(encoding="utf-8"))
    validadas = [
        validar_linha_fraude(linha, contexto=f"analyze/{linha.get('AnoMes')}")
        for linha in brutas
    ]
    metricas = calcular_metricas(validadas)
    destino = RAIZ / "data" / "processed" / "metricas.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(
        json.dumps(metricas, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Métricas recalculadas -> {destino}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
