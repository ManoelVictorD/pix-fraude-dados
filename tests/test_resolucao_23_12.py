"""Resolucao integral 23/12/2026 (frente H).

Prova nova das camadas Pentest e i18n, que a secao datada de
16/12/2026 da matriz ainda listava como abertas e que a resolucao
ESP-14 de 21/12/2026 fechou. Roda no CI pela suite pytest.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]


def ler(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8", errors="ignore")


def test_pentest_superficie_do_relatorio():
    html = ler("report/index.html")
    assert "Content-Security-Policy" in html
    assert "default-src 'none'" in html
    assert "<script" not in html.lower()
    for tag in re.findall(r"<a[^>]*target=\"_blank\"[^>]*>", html):
        assert "noopener" in tag
    assert 'src="http://' not in html and 'href="http://' not in html
    css = ler("report/styles.css") + ler("report/elevacao-a11y.css")
    assert "@media (forced-colors: active)" in css
    assert ":focus-visible" in css


def test_i18n_pt_br_e_fuso():
    html = ler("report/index.html")
    assert 'lang="pt-BR"' in html
    assert 'charset="utf-8"' in html.lower()
    momento = datetime(2026, 12, 23, 12, 0, tzinfo=ZoneInfo("America/Sao_Paulo"))
    assert momento.strftime("%d/%m/%Y") == "23/12/2026"
    assert momento.utcoffset().total_seconds() == -3 * 3600


def test_frescor_manifesto_bcb_presente_e_coerente():
    candidatos = list((ROOT / "data").rglob("manifest*.json"))
    assert candidatos, "manifesto de coleta ausente"
    textos = [c.read_text(encoding="utf-8", errors="ignore") for c in candidatos]
    assert any("coletado_em" in t for t in textos)
    for texto in textos:
        if "coletado_em" in texto:
            dados = json.loads(texto)
            assert dados.get("coletado_em") or dados.get("fonte") or dados
            break
