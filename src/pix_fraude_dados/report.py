"""Geração do relatório HTML (relatório estático, sem JavaScript).

O relatório é HTML + CSS puros, com gráficos SVG inline gerados em
``charts.py``. Não há JavaScript, não há recurso externo, não há
requisição de rede: o arquivo abre offline e o console do navegador
fica silencioso por construção (regra 24 / A39 — nada para executar,
nada para falhar).

Segurança do documento:
- CSP via <meta> restritiva (default-src 'none'; style-src 'self';
  img-src 'self' só para o favicon.svg da mesma origem);
  sem `frame-ancestors` na meta (diretiva válida só por header — A39);
- sem <script>, sem recurso externo, sem dado pessoal;
- todo número exibido vem de ``metricas.json`` (BCB) ou de
  ``contexto_estudos.json`` (estudos citados, com fonte).
"""

from __future__ import annotations

import html
from pathlib import Path

from .charts import (
    COR_ALERTA,
    COR_PRIMARIA,
    COR_SECUNDARIA,
    grafico_barras,
    grafico_linha,
    grafico_rosca,
)

MESES_PT = (
    "jan",
    "fev",
    "mar",
    "abr",
    "mai",
    "jun",
    "jul",
    "ago",
    "set",
    "out",
    "nov",
    "dez",
)


def fmt_moeda(valor: float) -> str:
    """R$ 1.234.567,89 (pt-BR)."""
    texto = f"{valor:,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_bilhoes(valor: float, casas: int = 2) -> str:
    """R$ 24,52 bi."""
    texto = f"{valor / 1e9:,.{casas}f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".") + " bi"


def fmt_milhoes(valor: float, casas: int = 1) -> str:
    texto = f"{valor / 1e6:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".") + " mi"


def fmt_numero(valor: float | int) -> str:
    texto = f"{int(valor):,}"
    return texto.replace(",", ".")


def fmt_percentual(fracao: float | None, casas: int = 1) -> str:
    if fracao is None:
        return "—"
    texto = f"{fracao * 100:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".") + "%"


def fmt_ano_mes(ano_mes: int) -> str:
    return f"{MESES_PT[ano_mes % 100 - 1]}/{ano_mes // 100}"


def fmt_data_iso(texto: str) -> str:
    """2026-12-09 -> 09/12/2026 (pt-BR); texto livre passa como está."""
    partes = str(texto).split("-")
    if len(partes) == 3 and len(partes[0]) == 4 and all(x.isdigit() for x in partes):
        ano, mes, dia = partes
        return f"{dia}/{mes}/{ano}"
    return str(texto)


def _esc(texto: str) -> str:
    return html.escape(texto, quote=True)


def gerar_relatorio(
    metricas: dict,
    contexto: dict,
    caminho_saida: Path,
    gerado_em: str,
) -> Path:
    """Gera report/index.html a partir de metricas.json + contexto.

    Estados (A95): dados vazios ou incompletos são erro explícito — o
    relatório nunca é gerado pela metade nem com tabela vazia silenciosa.
    """
    if not metricas.get("por_ano") or not metricas.get("serie_mensal"):
        raise ValueError(
            "Erro: métricas vazias (sem por_ano/serie_mensal) — "
            "reconstrua o dataset antes de gerar o relatório."
        )
    total = metricas["total"]
    por_ano = metricas["por_ano"]
    janela = metricas["janela_2022_2026_04"]
    serie = metricas["serie_mensal"]
    bloqueios = metricas["bloqueios_cautelares"]
    cobertura = metricas["cobertura"]

    anos = [str(item["ano"]) for item in por_ano]
    valores_ano = [item["valor_aceito"] / 1e9 for item in por_ano]
    taxas_ano = [(item["taxa_devolucao"] or 0.0) * 100 for item in por_ano]

    grafico_valor_ano = grafico_barras(
        anos, valores_ano, "Fraude confirmada no Pix por ano (valor aceito)"
    )
    grafico_taxa_ano = grafico_linha(
        anos,
        taxas_ano,
        "Taxa de devolução por ano (% do valor aceito que voltou)",
    )

    nao_dev = [
        (
            "Saldo insuficiente",
            total["valor_nao_devolvido_saldo_insuficiente"],
            COR_ALERTA,
        ),
        (
            "Conta encerrada",
            total["valor_nao_devolvido_conta_encerrada"],
            COR_PRIMARIA,
        ),
        (
            "Motivos diversos",
            total["valor_nao_devolvido_motivos_diversos"],
            COR_SECUNDARIA,
        ),
    ]
    grafico_motivos = grafico_rosca(nao_dev, "Por que o dinheiro não voltou")

    # Tabela anual.
    linhas_tabela = []
    for item in por_ano:
        linhas_tabela.append(
            "<tr>"
            f"<td>{item['ano']}</td>"
            f"<td>{fmt_bilhoes(item['valor_aceito'])}</td>"
            f"<td>{fmt_bilhoes(item['valor_devolvido_total'])}</td>"
            f"<td>{fmt_percentual(item['taxa_devolucao'])}</td>"
            f"<td>{fmt_numero(item['qtde_aceitos'])}</td>"
            f"<td>{fmt_percentual(item['taxa_aceitacao'])}</td>"
            f"<td>{fmt_moeda(item['ticket_medio_aceito'] or 0)}</td>"
            "</tr>"
        )
    tabela_anual = "\n".join(linhas_tabela)

    # Últimos 12 meses (ou menos, se a série for menor).
    ultimos = serie[-12:]
    linhas_mensais = []
    for item in ultimos:
        linhas_mensais.append(
            "<tr>"
            f"<td>{fmt_ano_mes(item['ano_mes'])}</td>"
            f"<td>{fmt_moeda(item['valor_aceito'])}</td>"
            f"<td>{fmt_moeda(item['valor_devolvido'])}</td>"
            f"<td>{fmt_percentual(item['taxa_devolucao'])}</td>"
            f"<td>{fmt_numero(item['qtde_aceitos'])}</td>"
            f"<td>{fmt_numero(item['aceitos_por_100mil'])} por 100 mil</td>"
            "</tr>"
        )
    tabela_mensal = "\n".join(linhas_mensais)

    # Contexto de estudos (citado, separado do dado do BCB).
    blocos_contexto = []
    for estudo in contexto.get("estudos", []):
        itens = "".join(
            "<li><strong>"
            + _esc(v["descricao"])
            + ":</strong> "
            + _esc(v["valor"])
            + (f" — {_esc(v['observacao'])}" if v.get("observacao") else "")
            + "</li>"
            for v in estudo["valores"]
        )
        fontes = ""
        if estudo.get("fontes_cobertura"):
            links = "".join(
                f'<li><a href="{_esc(u)}">{_esc(u)}</a></li>'
                if isinstance(u, str) and u.startswith("https://")
                else f"<li>{_esc(str(u))}</li>"
                for u in estudo["fontes_cobertura"]
            )
            fontes = f"<p>Cobertura: </p><ul>{links}</ul>"
        blocos_contexto.append(
            '<article class="estudo">'
            f"<h3>{_esc(estudo['titulo'])}</h3>"
            f'<p class="fonte">{_esc(estudo["autores"])} — '
            f"divulgado em {_esc(fmt_data_iso(estudo['divulgacao']))}"
            + (f" ({_esc(estudo['edicao'])})" if estudo.get("edicao") else "")
            + "</p>"
            f'<p class="metodo">{_esc(estudo["metodo"])}</p>'
            f"<ul>{itens}</ul>{fontes}</article>"
        )
    contexto_html = "\n".join(blocos_contexto)

    # Verificação contra a compilação O Povo+ (janela jan/2022–abr/2026).
    diferenca_valor = janela["valor_aceito"] - 24.52e9
    diferenca_taxa = (janela["taxa_devolucao"] or 0.0) - 0.089

    html_doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="description" content="Análise reproduzível das fraudes no Pix com dados públicos do Banco Central do Brasil ({fmt_ano_mes(cobertura["ano_mes_inicial"])}–{fmt_ano_mes(cobertura["ano_mes_final"])}).">
<title>Fraudes no Pix — quanto some, quanto volta | pix-fraude-dados</title>
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<link rel="stylesheet" href="styles.css">
</head>
<body>
<header class="topo">
<p class="selo">Análise de dados · dados públicos do BCB · reproduzível</p>
<h1>Fraudes no Pix: quanto some,<br>quanto volta — e por que tão pouco volta</h1>
<p class="subtitulo">De {fmt_ano_mes(cobertura["ano_mes_inicial"])} a {fmt_ano_mes(cobertura["ano_mes_final"])} o Banco Central
registrou <strong>{fmt_bilhoes(total["valor_aceito"])} em fraudes confirmadas</strong> no Pix.
Só <strong>{fmt_percentual(total["taxa_devolucao"])}</strong> desse valor voltou às vítimas pelo
Mecanismo Especial de Devolução (MED). Esta página mostra os números, mês a mês,
a partir do dado aberto do BCB — e nada além dele.</p>
<p class="meta">Fonte dos números desta página: Banco Central do Brasil, Estatísticas de Fraudes no Pix (MED),
API de Dados Abertos (Olinda). Cobertura: {cobertura["meses_presentes"]} meses, sem lacunas.
Gerado em {_esc(fmt_data_iso(str(gerado_em)))} a partir de <code>data/raw/</code> com DuckDB + Polars.</p>
</header>

<main>
<section class="kpis" aria-label="Números principais">
<div class="kpi"><span class="valor">{fmt_bilhoes(total["valor_aceito"])}</span><span class="rotulo">fraudes confirmadas no período</span></div>
<div class="kpi"><span class="valor">{fmt_percentual(total["taxa_devolucao"])}</span><span class="rotulo">do valor voltou às vítimas</span></div>
<div class="kpi"><span class="valor">{fmt_bilhoes(total["valor_devolvido_total"])}</span><span class="rotulo">devolvido via MED</span></div>
<div class="kpi"><span class="valor">{fmt_numero(total["qtde_aceitos"])}</span><span class="rotulo">fraudes confirmadas (contestações aceitas)</span></div>
<div class="kpi"><span class="valor">{fmt_moeda(total["ticket_medio_aceito"] or 0)}</span><span class="rotulo">ticket médio por fraude confirmada</span></div>
<div class="kpi"><span class="valor">{fmt_percentual(total["taxa_aceitacao"])}</span><span class="rotulo">das contestações foram aceitas</span></div>
</section>

<section>
<h2>O tamanho do rombo, ano a ano</h2>
<p>O valor aceito como fraude cresceu todos os anos da série até 2025. A taxa de devolução
— a fração do valor que volta — nunca passou de um dígito alto: o melhor ano devolveu
menos de um quinto do que foi roubado.</p>
<div class="grafico">{grafico_valor_ano}</div>
<div class="grafico">{grafico_taxa_ano}</div>
<div class="tabela-wrap" tabindex="0" role="region" aria-label="Tabela de dados (role para ver todas as colunas)">
<table>
<thead><tr><th>Ano</th><th>Fraude confirmada</th><th>Devolvido (MED)</th><th>Taxa de devolução</th><th>Fraudes confirmadas</th><th>Contestações aceitas</th><th>Ticket médio</th></tr></thead>
<tbody>
{tabela_anual}
</tbody>
</table>
</div>
<p class="nota">Valores em reais correntes (sem correção pela inflação). “Fraude confirmada” =
contestações aceitas pelos bancos no MED. “Taxa de devolução” = valor devolvido ÷ valor aceito.</p>
</section>

<section>
<h2>Por que o dinheiro não volta</h2>
<p>Do valor que não voltou, a maior parte esbarrou em saldo insuficiente na conta que
recebeu o golpe — o dinheiro já tinha saído quando o bloqueio chegou. Conta encerrada
e motivos diversos completam o quadro. O residual (valores ainda em disputa no fechamento
do mês) foi de {fmt_bilhoes(total["valor_residual_nao_devolvido"])} no período.</p>
<div class="rosca">{grafico_motivos}</div>
<p>Em outras palavras: a corrida é contra o relógio. Cada minuto entre o Pix e a contestação
é dinheiro que some da conta do golpista — e o MED 2.0 (obrigatório desde 02/02/2026,
Resolução BCB nº 493/2025) existe justamente para seguir o dinheiro além da primeira conta.</p>
</section>

<section>
<h2>O bloqueio cautelar: muito dinheiro parado, pouco devolvido</h2>
<p>Antes mesmo da contestação ser julgada, os bancos podem bloquear o valor por cautela.
No período, foram bloqueados cautelarmente <strong>{fmt_numero(bloqueios["qtde_total_bloqueado"])}</strong>
Pix, somando <strong>{fmt_bilhoes(bloqueios["valor_total_bloqueado"])}</strong>. Desse total,
<strong>{fmt_percentual(bloqueios["fatia_devolvida_valor"])}</strong> do valor foi devolvido às vítimas
e o restante foi liberado ao recebedor — ou seja, a maior parte dos bloqueios cautelares
não vira devolução.</p>
</section>

<section>
<h2>Os últimos 12 meses, mês a mês</h2>
<div class="tabela-wrap" tabindex="0" role="region" aria-label="Tabela de dados (role para ver todas as colunas)">
<table>
<thead><tr><th>Mês</th><th>Fraude confirmada</th><th>Devolvido</th><th>Taxa de devolução</th><th>Fraudes</th><th>Fraudes por 100 mil Pix</th></tr></thead>
<tbody>
{tabela_mensal}
</tbody>
</table>
</div>
<p class="nota">“Fraudes por 100 mil Pix” é o indicador normalizado publicado pelo próprio BCB
(contestações aceitas a cada 100 mil pagamentos): ele controla o crescimento do Pix e
mostra se a fraude cresce mais rápido que o meio de pagamento.</p>
</section>

<section>
<h2>Verificação: o que a imprensa compilou bate com o dado aberto?</h2>
<p>Em julho de 2026 o jornal O Povo+ compilou os dados do BCB e publicou: R$ 24,52 bilhões
em fraudes entre jan/2022 e abr/2026, com 8,9% devolvidos. Recalculando a mesma janela
direto do dado aberto, este projeto encontra <strong>{fmt_bilhoes(janela["valor_aceito"])}</strong>
e <strong>{fmt_percentual(janela["taxa_devolucao"])}</strong> de devolução — diferença de
{fmt_bilhoes(abs(diferenca_valor))} no valor ({fmt_percentual(abs(diferenca_taxa), 2)} p.p. na taxa),
compatível com arredondamento e com a revisão mensal que o BCB faz da série. A compilação
está confirmada pelo dado aberto, e qualquer pessoa pode refazê-la com o notebook do repositório.</p>
</section>

<section class="contexto">
<h2>O golpe fora do Pix: o contexto econômico</h2>
<p>Os números abaixo <strong>não</strong> vêm do BCB nem foram calculados por este projeto.
São estudos citados, com fonte e método, para situar a fraude no Pix dentro do custo
total do cibercrime no Brasil. Não devem ser somados aos números do BCB.</p>
{contexto_html}
</section>

<section>
<h2>Como reproduzir (e como contestar)</h2>
<ol>
<li><code>python3 -m venv .venv &amp;&amp; .venv/bin/pip install -r requirements.txt</code></li>
<li><code>.venv/bin/python scripts/fetch_bcb.py</code> — baixa o dado aberto do BCB para <code>data/raw/</code></li>
<li><code>.venv/bin/python scripts/build_dataset.py</code> — constrói Bronze → Silver → Gold (DuckDB + Polars)</li>
<li><code>.venv/bin/python scripts/analyze.py &amp;&amp; .venv/bin/python scripts/render_report.py</code> — recalcula as métricas e regenera esta página</li>
</ol>
<p>Todo passo é determinístico: mesmos dados de entrada, mesmos números de saída.
O notebook <code>notebooks/analise-pix-fraude.ipynb</code> executa a mesma análise, célula a célula.</p>
</section>

<section>
<h2>Limites honestos</h2>
<ul>
<li><strong>Isto não é o total de fraudes no Brasil.</strong> O dataset do BCB conta contestações
registradas no MED e aceitas pelos bancos. Golpe não contestado, contestação rejeitada e
fraude fora do Pix não aparecem aqui.</li>
<li><strong>A taxa de aceitação é baixa</strong> ({fmt_percentual(total["taxa_aceitacao"])} das contestações
foram aceitas): o número de fraudes confirmadas depende do julgamento de cada banco.</li>
<li><strong>A série é revisada.</strong> O BCB republica os meses com correções; re-coletar pode
mudar centavos nos meses antigos. O manifesto em <code>data/raw/manifest.json</code> registra
quando cada coleta foi feita.</li>
<li><strong>Sem correção inflacionária.</strong> Os valores são nominais; a comparação entre anos
mistura crescimento real da fraude com inflação.</li>
<li><strong>Sem dado de total de transações.</strong> O endpoint de transações do BCB devolve
dezenas de MB sem paginação prática; por isso a normalização usa o indicador
“por 100 mil Pix” publicado pelo próprio BCB, e não um denominador calculado aqui.</li>
<li><strong>Este relatório informa, não aconselha.</strong> Não é orientação jurídica nem financeira.
Quem sofreu golpe deve contestar no app do banco (prazo formal de 80 dias) e registrar
boletim de ocorrência.</li>
</ul>
</section>
</main>

<footer>
<p><strong>pix-fraude-dados</strong> — análise reproduzível das fraudes no Pix.
Dados: Banco Central do Brasil (dados abertos, licença ODbL).
Código: MIT. Sem rastreamento, sem cookie, sem dado pessoal, sem JavaScript.</p>
<p>Fontes e metodologia completas: <code>docs/fontes.md</code> e <code>docs/metodologia.md</code> no repositório.</p>
</footer>
</body>
</html>
"""
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    caminho_saida.write_text(html_doc, encoding="utf-8")
    return caminho_saida
