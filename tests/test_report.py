"""Testes do relatório HTML (report.py + charts.py).

Regras verificadas (baseline A6/A7/A39, regra 24):
- nenhum <script>, nenhum recurso externo, nenhuma URL insegura;
- CSP via meta sem frame-ancestors;
- os números do relatório vêm das métricas (não há número inventado).
"""

import json
from pathlib import Path

import pytest

from pix_fraude_dados.charts import grafico_barras, grafico_linha, grafico_rosca
from pix_fraude_dados.metrics import calcular_metricas
from pix_fraude_dados.report import gerar_relatorio


@pytest.fixture()
def metricas_e_contexto(linhas_validas):
    metricas = calcular_metricas(linhas_validas)
    contexto = {
        "estudos": [
            {
                "titulo": "Estudo de Teste",
                "autores": "Autor Teste",
                "divulgacao": "2026-01-01",
                "metodo": "Método de teste.",
                "valores": [{"descricao": "Valor de teste", "valor": "R$ 1,00"}],
            }
        ]
    }
    return metricas, contexto


def test_relatorio_sem_script_e_sem_http(metricas_e_contexto, tmp_path):
    metricas, contexto = metricas_e_contexto
    saida = gerar_relatorio(metricas, contexto, tmp_path / "index.html", gerado_em="2026-12-09")
    texto = saida.read_text(encoding="utf-8")
    assert "<script" not in texto.lower()
    assert "http://" not in texto
    assert "frame-ancestors" not in texto
    assert "Content-Security-Policy" in texto
    assert "default-src 'none'" in texto
    # O relatório referencia o CSS local (único recurso).
    assert 'href="styles.css"' in texto


def test_relatorio_contem_numeros_das_metricas(metricas_e_contexto, tmp_path):
    metricas, contexto = metricas_e_contexto
    saida = gerar_relatorio(metricas, contexto, tmp_path / "index.html", gerado_em="2026-12-09")
    texto = saida.read_text(encoding="utf-8")
    # Total: R$ 1,80 mi -> formatado como "R$ 0,00 bi" (bilhões) no KPI.
    assert "R$ 0,00 bi" in texto
    # Taxa de devolução 25,6% aparece no KPI e na tabela.
    assert "25,6%" in texto
    # Contexto citado aparece, separado do dado do BCB.
    assert "Estudo de Teste" in texto
    assert "não" in texto  # seção de contexto avisa que não é dado do BCB


def test_graficos_svg_validos():
    barras = grafico_barras(["2022", "2023"], [1.0, 2.0], "Título")
    assert barras.startswith("<svg")
    assert barras.count("<rect") == 2
    linha = grafico_linha(["2022", "2023"], [5.0, 10.0], "Título")
    assert "<path" in linha
    rosca = grafico_rosca([("A", 3.0, "#064E3B"), ("B", 1.0, "#34D399")], "Título")
    assert rosca.count("<circle") == 2
    assert "75,0%" in rosca


def test_graficos_rejeitam_entrada_inconsistente():
    with pytest.raises(ValueError):
        grafico_barras(["2022"], [1.0, 2.0], "Título")
    with pytest.raises(ValueError):
        grafico_linha([], [], "Título")


def test_relatorio_real_sem_http():
    """O relatório commitado (gerado do dado real) passa nas mesmas regras."""
    caminho = Path(__file__).resolve().parents[1] / "report" / "index.html"
    texto = caminho.read_text(encoding="utf-8")
    assert "<script" not in texto.lower()
    assert "http://" not in texto
    assert "frame-ancestors" not in texto
    assert "28,32" in texto  # R$ 28,32 bi (total jan/2022–out/2026)
    assert "24,49" in texto  # janela jan/2022–abr/2026 (verificação O Povo+)


def test_metricas_json_coerente_com_csv():
    """metricas.json commitado bate com os CSVs Gold commitados."""
    raiz = Path(__file__).resolve().parents[1]
    metricas = json.loads(
        (raiz / "data" / "processed" / "metricas.json").read_text(encoding="utf-8")
    )
    import polars as pl

    mensal = pl.read_csv(raiz / "data" / "processed" / "fraudes_mensal.csv")
    assert mensal.height == metricas["cobertura"]["meses_presentes"]
    assert mensal["valor_aceito"].sum() == pytest.approx(
        metricas["total"]["valor_aceito"], rel=1e-9
    )


def test_auditoria_especializada_1712_sem_style_inline_e_data_ptbr(metricas_e_contexto, tmp_path):
    """Regressão 17/12/2026: style inline da legenda violava a CSP
    style-src 'self' (erro de console), o rótulo do valor máximo colidia
    com o título do gráfico e as datas saíam em ISO."""
    from pix_fraude_dados.report import fmt_data_iso

    metricas, contexto = metricas_e_contexto
    saida = gerar_relatorio(metricas, contexto, tmp_path / "index.html", "2026-12-09")
    texto = saida.read_text(encoding="utf-8")
    assert 'style="background' not in texto
    assert "09/12/2026" in texto
    assert fmt_data_iso("2026-12-04") == "04/12/2026"
    assert fmt_data_iso("agosto/2026") == "agosto/2026"
    barras = grafico_barras(["2022", "2023"], [1.0, 7.8], "Título")
    # Rótulo do máximo (7,8) abaixo do título (y=20): margem de topo maior.
    assert 'y="50.0"' in barras or 'y="50' in barras


def test_estados_vazio_e_erro_explicitos(tmp_path):
    """Estados de UI (A95/F75): empty/erro — métricas vazias são erro
    explícito (loading não se aplica: relatório é estático gerado)."""
    with pytest.raises(ValueError, match="Erro: métricas vazias"):
        gerar_relatorio({}, {}, tmp_path / "index.html", "2026-12-17")
    with pytest.raises(ValueError, match="Erro: métricas vazias"):
        gerar_relatorio(
            {"por_ano": [], "serie_mensal": []}, {}, tmp_path / "index.html", "2026-12-17"
        )
    assert not (tmp_path / "index.html").exists()


def test_regressao_aud05_2026_12_19_csp_permite_favicon_da_mesma_origem(
    metricas_e_contexto, tmp_path
):
    """Erro real: default-src 'none' sem img-src bloqueava o favicon.svg
    e sujava o console. A correção libera só imagem da mesma origem."""
    metricas, contexto = metricas_e_contexto
    saida = gerar_relatorio(metricas, contexto, tmp_path / "index.html", gerado_em="2026-12-19")
    texto = saida.read_text(encoding="utf-8")
    assert "img-src 'self'" in texto
    assert "default-src 'none'" in texto
    assert 'href="favicon.svg"' in texto
