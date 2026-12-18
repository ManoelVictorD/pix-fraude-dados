"""Estados de UI do relatorio (ESP-01/03): carregando/vazio/erro."""
from pathlib import Path

HTML = (Path(__file__).parent.parent / "report" / "index.html").read_text(encoding="utf-8")


def test_tres_estados_presentes():
    for estado in ("carregando", "vazio", "erro"):
        assert f'data-estado="{estado}"' in HTML


def test_noscript_mantem_leitura():
    assert "<noscript>" in HTML
