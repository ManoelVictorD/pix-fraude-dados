#!/usr/bin/env python3
"""Gera notebooks/analise-pix-fraude.ipynb a partir do pacote.

O notebook é GERADO (não editado à mão) para não divergir do pacote:
cada célula de código chama as mesmas funções que os scripts usam.
Re-gerar após qualquer mudança no pacote:
    python scripts/make_notebook.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

CELULAS = [
    (
        "markdown",
        "# Fraudes no Pix — análise reproduzível (BCB)\n"
        "\n"
        "Este notebook executa a mesma análise dos scripts do repositório, "
        "célula a célula, sobre os dados públicos do Banco Central do Brasil "
        "(API Olinda, serviço `Pix_DadosAbertos`, recurso "
        "`EstatisticasFraudesPix`).\n"
        "\n"
        "**Como usar:** execute as células em ordem. A primeira célula instala "
        "o pacote local em modo editável (só na primeira execução). Os dados "
        "já estão em `data/raw/` — para baixar de novo, rode "
        "`scripts/fetch_bcb.py` ou descomente a célula de coleta.\n"
        "\n"
        "**Regra de ouro:** nenhum número aqui é digitado à mão. Tudo é "
        "calculado a partir do dado do BCB — ou citado com fonte (seção de "
        "contexto, no fim).",
    ),
    (
        "code",
        "import json\n"
        "import sys\n"
        "from pathlib import Path\n"
        "\n"
        "RAIZ = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\n"
        "sys.path.insert(0, str(RAIZ / 'src'))\n"
        "\n"
        "import polars as pl\n"
        "from pix_fraude_dados.metrics import calcular_metricas\n"
        "from pix_fraude_dados.validate import validar_linha_fraude\n"
        "\n"
        "print('raiz do projeto:', RAIZ)\n"
        "print('polars:', pl.__version__)",
    ),
    (
        "code",
        "# 1 — Carregar o dado bruto (já baixado) e revalidar cada linha.\n"
        "# (Para baixar de novo: python scripts/fetch_bcb.py)\n"
        "brutas = json.loads((RAIZ / 'data/raw/bcb_fraudes_pix.json').read_text(encoding='utf-8'))\n"
        "linhas = [validar_linha_fraude(l, contexto=f'notebook/{l.get(\"AnoMes\")}') for l in brutas]\n"
        "print(f'{len(linhas)} meses validados, de {linhas[0][\"AnoMes\"]} a {linhas[-1][\"AnoMes\"]}')",
    ),
    (
        "code",
        "# 2 — Calcular as métricas (totais, por ano, série mensal, bloqueios).\n"
        "metricas = calcular_metricas(linhas)\n"
        "total = metricas['total']\n"
        "print(f\"Fraude confirmada no período: R$ {total['valor_aceito']/1e9:,.2f} bilhões\")\n"
        "print(f\"Devolvido via MED: R$ {total['valor_devolvido_total']/1e9:,.2f} bilhões \"\n"
        "      f\"({total['taxa_devolucao']:.1%} do valor)\")\n"
        "print(f\"Ticket médio: R$ {total['ticket_medio_aceito']:,.2f}\")",
    ),
    (
        "code",
        "# 3 — Tabela por ano (o mesmo agregado Gold do DuckDB).\n"
        "pl.DataFrame(metricas['por_ano']).select(\n"
        "    'ano', 'valor_aceito', 'valor_devolvido_total', 'taxa_devolucao',\n"
        "    'qtde_aceitos', 'taxa_aceitacao', 'ticket_medio_aceito',\n"
        ")",
    ),
    (
        "code",
        "# 4 — Verificação: a janela jan/2022–abr/2026 bate com a compilação O Povo+ (jul/2026)?\n"
        "# O Povo+ publicou R$ 24,52 bilhões e 8,9% devolvidos.\n"
        "janela = metricas['janela_2022_2026_04']\n"
        "print(f\"Calculado aqui: R$ {janela['valor_aceito']/1e9:,.3f} bilhões, \"\n"
        "      f\"{janela['taxa_devolucao']:.2%} devolvidos\")\n"
        "print(f\"Diferença para o publicado: R$ {(janela['valor_aceito'] - 24.52e9)/1e6:,.1f} milhões\")\n"
        "print(f\"Contestações aceitas: {janela['qtde_aceitos']:,} (O Povo+: 14,12 milhões)\")",
    ),
    (
        "code",
        "# 5 — Por que o dinheiro não volta (motivos, em R$ bilhões).\n"
        "motivos = {\n"
        "    'Saldo insuficiente': total['valor_nao_devolvido_saldo_insuficiente'] / 1e9,\n"
        "    'Conta encerrada': total['valor_nao_devolvido_conta_encerrada'] / 1e9,\n"
        "    'Motivos diversos': total['valor_nao_devolvido_motivos_diversos'] / 1e9,\n"
        "    'Residual (em disputa)': total['valor_residual_nao_devolvido'] / 1e9,\n"
        "}\n"
        "for motivo, valor in motivos.items():\n"
        "    print(f'{motivo:25s} R$ {valor:6.2f} bi')",
    ),
    (
        "markdown",
        "## Contexto (citado, não calculado)\n"
        "\n"
        "Os números do INCC/Gasa (2ª ed., 04/12/2026) e do Gasa (\"O Estado "
        "dos Golpes no Brasil 2026\") estão em "
        "`data/raw/contexto_estudos.json`, com fonte e método — e **não** "
        "se misturam às métricas do BCB acima. Ver `docs/fontes.md`.\n"
        "\n"
        "## Limites honestos\n"
        "\n"
        "- Isto não é o total de fraudes no Brasil: o dataset conta "
        "contestações registradas no MED e aceitas pelos bancos.\n"
        "- A série é revisada mensalmente pelo BCB; re-coletar pode mudar "
        "centavos nos meses antigos (ver `data/raw/manifest.json`).\n"
        "- Valores nominais, sem correção inflacionária.",
    ),
]


def construir_notebook() -> dict:
    celulas = []
    for tipo, fonte in CELULAS:
        celula = {
            "cell_type": tipo,
            "metadata": {},
            "source": fonte.splitlines(keepends=True),
        }
        if tipo == "code":
            celula["execution_count"] = None
            celula["outputs"] = []
        celulas.append(celula)
    return {
        "cells": celulas,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.12.0"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def main() -> int:
    destino = RAIZ / "notebooks" / "analise-pix-fraude.ipynb"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(
        json.dumps(construir_notebook(), indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Notebook gerado -> {destino}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
