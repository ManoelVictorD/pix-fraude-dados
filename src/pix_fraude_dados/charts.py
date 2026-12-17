"""Gráficos SVG gerados em Python puro (sem dependência de plotagem).

Os gráficos são SVG inline no relatório HTML — nenhum JavaScript, nenhuma
requisição externa. Funções puras e testáveis: recebem séries numéricas e
devolvem strings SVG.
"""

from __future__ import annotations

COR_PRIMARIA = "#064E3B"
COR_SECUNDARIA = "#34D399"
COR_TEXTO = "#022C22"
COR_GRADE = "#A7F3D0"
COR_ALERTA = "#B45309"
COR_FUNDO_BARRA = "#D1FAE5"


def _fmt_br(valor: float, casas: int = 1) -> str:
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def grafico_barras(
    rotulos: list[str],
    valores: list[float],
    titulo: str,
    unidade: str = "R$ bi",
    largura: int = 860,
    altura: int = 300,
) -> str:
    """Gráfico de barras verticais com rótulos e valores no topo."""
    if len(rotulos) != len(valores) or not valores:
        raise ValueError("rótulos e valores inconsistentes")
    maximo = max(valores) or 1.0
    margem_esq, margem_dir = 56, 16
    margem_topo, margem_base = 56, 44  # título x rótulo do máximo (auditoria 17/12)
    largura_util = largura - margem_esq - margem_dir
    altura_util = altura - margem_topo - margem_base
    largura_barra = largura_util / len(valores) * 0.62
    passo = largura_util / len(valores)
    partes = [
        f'<svg viewBox="0 0 {largura} {altura}" role="img" '
        f'aria-label="{titulo}">',
        f'<text x="{largura // 2}" y="20" text-anchor="middle" '
        f'font-size="15" font-weight="700" fill="{COR_TEXTO}">{titulo}</text>',
    ]
    # Linhas de grade (0%, 50%, 100%).
    for fracao in (0.0, 0.5, 1.0):
        y = margem_topo + altura_util * (1 - fracao)
        partes.append(
            f'<line x1="{margem_esq}" y1="{y:.1f}" x2="{largura - margem_dir}" '
            f'y2="{y:.1f}" stroke="{COR_GRADE}" stroke-width="1"/>'
        )
        partes.append(
            f'<text x="{margem_esq - 8}" y="{y + 4:.1f}" text-anchor="end" '
            f'font-size="11" fill="{COR_TEXTO}">{_fmt_br(maximo * fracao)}</text>'
        )
    for i, (rotulo, valor) in enumerate(zip(rotulos, valores, strict=True)):
        altura_barra = altura_util * (valor / maximo)
        x = margem_esq + passo * i + (passo - largura_barra) / 2
        y = margem_topo + altura_util - altura_barra
        partes.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{largura_barra:.1f}" '
            f'height="{altura_barra:.1f}" rx="4" fill="{COR_PRIMARIA}"/>'
        )
        partes.append(
            f'<text x="{x + largura_barra / 2:.1f}" y="{y - 6:.1f}" '
            f'text-anchor="middle" font-size="12" font-weight="700" '
            f'fill="{COR_TEXTO}">{_fmt_br(valor)}</text>'
        )
        partes.append(
            f'<text x="{x + largura_barra / 2:.1f}" y="{altura - 14}" '
            f'text-anchor="middle" font-size="12" fill="{COR_TEXTO}">{rotulo}</text>'
        )
    partes.append(
        f'<text x="{largura - margem_dir}" y="{altura - 14}" text-anchor="end" '
        f'font-size="11" fill="{COR_TEXTO}">{unidade}</text>'
    )
    partes.append("</svg>")
    return "".join(partes)


def grafico_linha(
    rotulos: list[str],
    valores: list[float],
    titulo: str,
    unidade: str = "%",
    largura: int = 860,
    altura: int = 300,
    cor: str = COR_SECUNDARIA,
) -> str:
    """Gráfico de linha com pontos e valores."""
    if len(rotulos) != len(valores) or not valores:
        raise ValueError("rótulos e valores inconsistentes")
    minimo = min(min(valores), 0.0)
    maximo = max(valores) or 1.0
    amplitude = (maximo - minimo) or 1.0
    margem_esq, margem_dir = 56, 16
    margem_topo, margem_base = 56, 44  # título x rótulo do máximo (auditoria 17/12)
    largura_util = largura - margem_esq - margem_dir
    altura_util = altura - margem_topo - margem_base

    def ponto(i: int, valor: float) -> tuple[float, float]:
        x = margem_esq + largura_util * i / max(len(valores) - 1, 1)
        y = margem_topo + altura_util * (1 - (valor - minimo) / amplitude)
        return x, y

    partes = [
        f'<svg viewBox="0 0 {largura} {altura}" role="img" '
        f'aria-label="{titulo}">',
        f'<text x="{largura // 2}" y="20" text-anchor="middle" '
        f'font-size="15" font-weight="700" fill="{COR_TEXTO}">{titulo}</text>',
    ]
    for fracao in (0.0, 0.5, 1.0):
        y = margem_topo + altura_util * (1 - fracao)
        valor_grade = minimo + amplitude * fracao
        partes.append(
            f'<line x1="{margem_esq}" y1="{y:.1f}" x2="{largura - margem_dir}" '
            f'y2="{y:.1f}" stroke="{COR_GRADE}" stroke-width="1"/>'
        )
        partes.append(
            f'<text x="{margem_esq - 8}" y="{y + 4:.1f}" text-anchor="end" '
            f'font-size="11" fill="{COR_TEXTO}">{_fmt_br(valor_grade)}</text>'
        )
    pontos = [ponto(i, v) for i, v in enumerate(valores)]
    caminho = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pontos)
    partes.append(
        f'<path d="{caminho}" fill="none" stroke="{cor}" stroke-width="3" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
    )
    for (x, y), rotulo, valor in zip(pontos, rotulos, valores, strict=True):
        partes.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{COR_PRIMARIA}" '
            f'stroke="#ffffff" stroke-width="2"/>'
        )
        partes.append(
            f'<text x="{x:.1f}" y="{y - 12:.1f}" text-anchor="middle" '
            f'font-size="12" font-weight="700" fill="{COR_TEXTO}">'
            f"{_fmt_br(valor)}</text>"
        )
        partes.append(
            f'<text x="{x:.1f}" y="{altura - 14}" text-anchor="middle" '
            f'font-size="12" fill="{COR_TEXTO}">{rotulo}</text>'
        )
    partes.append(
        f'<text x="{largura - margem_dir}" y="{altura - 14}" text-anchor="end" '
        f'font-size="11" fill="{COR_TEXTO}">{unidade}</text>'
    )
    partes.append("</svg>")
    return "".join(partes)


def grafico_rosca(
    segmentos: list[tuple[str, float, str]],
    titulo: str,
    tamanho: int = 300,
) -> str:
    """Gráfico de rosca (donut) com legenda embutida abaixo."""
    total = sum(valor for _, valor, _ in segmentos) or 1.0
    raio, centro = 110, tamanho // 2
    circunferencia = 2 * 3.141592653589793 * raio
    partes = [
        f'<svg viewBox="0 0 {tamanho} {tamanho}" role="img" '
        f'aria-label="{titulo}">',
        f'<text x="{centro}" y="20" text-anchor="middle" font-size="15" '
        f'font-weight="700" fill="{COR_TEXTO}">{titulo}</text>',
    ]
    deslocamento = 0.0
    for _, valor, cor in segmentos:
        fracao = valor / total
        comprimento = circunferencia * fracao
        partes.append(
            f'<circle cx="{centro}" cy="{centro + 8}" r="{raio}" fill="none" '
            f'stroke="{cor}" stroke-width="42" '
            f'stroke-dasharray="{comprimento:.1f} '
            f"{circunferencia - comprimento:.1f}\" "
            f'stroke-dashoffset="{-deslocamento:.1f}"/>'
        )
        deslocamento += comprimento
    partes.append(
        f'<text x="{centro}" y="{centro + 4}" text-anchor="middle" '
        f'font-size="13" font-weight="700" fill="{COR_TEXTO}">100%</text>'
    )
    partes.append(
        f'<text x="{centro}" y="{centro + 22}" text-anchor="middle" '
        f'font-size="11" fill="{COR_TEXTO}">do valor não devolvido</text>'
    )
    partes.append("</svg>")
    # Sem style inline: a CSP do relatório é style-src 'self' (auditoria 17/12).
    classes_cor = {COR_ALERTA: "ponto-alerta", COR_PRIMARIA: "ponto-primaria",
                   COR_SECUNDARIA: "ponto-secundaria"}
    legenda = ["<ul class=\"legenda\">"]
    for rotulo, valor, cor in segmentos:
        percentual = 100 * valor / total
        legenda.append(
            f'<li><span class="ponto {classes_cor.get(cor, "ponto-primaria")}"></span>'
            f"{rotulo}: <strong>{_fmt_br(percentual)}%</strong> "
            f"(R$ {_fmt_br(valor / 1e9, 2)} bi)</li>"
        )
    legenda.append("</ul>")
    return "".join(partes) + "".join(legenda)
