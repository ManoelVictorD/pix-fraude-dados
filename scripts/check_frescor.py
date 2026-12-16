#!/usr/bin/env python3
"""check_frescor.py — elevação onda 2: coleta BCB vence.
coletado_em do manifesto >45 dias falha (série mensal do BCB): re-coletar
com scripts/fetch_bcb.py e reconstruir, nunca exibir velho como atual."""

import json
import sys
from datetime import date, datetime
from pathlib import Path

manifesto = json.loads(Path("data/raw/manifest.json").read_text(encoding="utf-8"))
coletado = datetime.fromisoformat(manifesto["coletado_em"]).date()
idade = (date.today() - coletado).days
print(
    f"coleta BCB {coletado} idade={idade}d (limite 45d), intervalo={manifesto['intervalo_coletado']}"
)
if not 0 <= idade <= 45:
    print("FRESCOR VENCIDO: re-coletar do BCB e reconstruir o dataset.")
    sys.exit(1)
print("OK: coleta dentro da validade mensal.")
