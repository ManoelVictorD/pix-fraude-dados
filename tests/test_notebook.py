"""Teste do notebook: JSON válido e células executáveis em ordem."""

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def test_notebook_valido_e_executavel(tmp_path, monkeypatch):
    caminho = RAIZ / "notebooks" / "analise-pix-fraude.ipynb"
    nb = json.loads(caminho.read_text(encoding="utf-8"))
    assert nb["nbformat"] == 4
    celulas_codigo = [c for c in nb["cells"] if c["cell_type"] == "code"]
    assert len(celulas_codigo) >= 4

    # Executa as células em ordem, com cwd = raiz do projeto (como no Jupyter).
    monkeypatch.chdir(RAIZ)
    namespace: dict = {"__name__": "__main__"}
    for celula in celulas_codigo:
        fonte = "".join(celula["source"])
        exec(compile(fonte, "<notebook>", "exec"), namespace)
    assert "metricas" in namespace
    assert namespace["metricas"]["total"]["valor_aceito"] > 0
    assert namespace["metricas"]["cobertura"]["completa"] is True
