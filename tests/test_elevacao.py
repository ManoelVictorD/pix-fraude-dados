"""test_elevacao.py — onda 2 (16/12/2026): frescor da coleta BCB,
snapshot de métricas, performance do cálculo. Relatório sem script
(já verificado no CI) = sem innerHTML."""

import json
import time
from datetime import date, datetime
from pathlib import Path

from pix_fraude_dados.metrics import resumir_periodo

RAIZ = Path(__file__).resolve().parent.parent


def test_frescor_coleta_bcb():
    manifesto = json.loads((RAIZ / "data/raw/manifest.json").read_text(encoding="utf-8"))
    coletado = datetime.fromisoformat(manifesto["coletado_em"]).date()
    idade = (date.today() - coletado).days
    assert 0 <= idade <= 45, "coleta vencida: re-coletar do BCB"


def test_snapshot_metricas():
    metricas = json.loads((RAIZ / "data/processed/metricas.json").read_text(encoding="utf-8"))
    assert metricas["cobertura"]["meses_presentes"] == 58
    assert metricas["cobertura"]["ano_mes_final"] == 202610
    assert round(metricas["total"]["taxa_devolucao"], 4) == 0.0944


def test_performance_resumo():
    linhas = json.loads((RAIZ / "data/raw/bcb_fraudes_pix.json").read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    for _ in range(1000):
        resumir_periodo(linhas)
    assert time.perf_counter() - t0 < 2


def test_relatorio_escapa_html():
    from pix_fraude_dados.report import _esc

    payload = '<img src=x onerror="alert(1)">'
    escapado = _esc(payload)
    assert "<img" not in escapado
    assert "&lt;img" in escapado
    assert "&quot;" in escapado


def test_regressao_race_sistema_arquivos_a11y_check():
    """CodeQL js/file-system-race (19/12/2026): leitura pelo descritor."""
    script = (RAIZ / "scripts/a11y-check.mjs").read_text(encoding="utf-8")
    import re

    assert not re.search(r"\bstatSync\b", script)
    assert "O_NOFOLLOW" in script
    assert "readFileSync(fd)" in script
    assert "baseDir + sep" in script
    assert "resolve(alvo)" in script
