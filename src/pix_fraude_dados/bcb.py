"""Cliente da API de Dados Abertos do BCB (Olinda, serviço Pix_DadosAbertos).

Endpoints usados (todos públicos, sem chave, acesso anônimo):
- EstatisticasFraudesPix(Database='AAAAMM') — estatísticas mensais de
  suspeitas de fraude registradas no MED.
- PixUsuariosCadastradosDICT — estoque mensal de usuários no DICT.

Regras de segurança / resiliência (baseline A9/A10/A22):
- só HTTPS, host fixo (olinda.bcb.gov.br), sem URL vinda de entrada externa;
- timeout curto (30 s) + 3 tentativas com backoff;
- teto de tamanho da resposta (5 MB) — resposta maior é recusada;
- o parâmetro Database é gerado internamente a partir de inteiros
  validados (AAAAMM), nunca interpolado a partir de entrada de usuário.
"""

from __future__ import annotations

import datetime
import json
import time
import urllib.error
import urllib.request
from typing import cast

BASE_URL = "https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/odata"
HOST_PERMITIDO = "olinda.bcb.gov.br"

TIMEOUT_SEGUNDOS = 30
TENTATIVAS_MAXIMAS = 3
TAMANHO_MAXIMO_RESPOSTA_BYTES = 5 * 1024 * 1024  # 5 MB

# Janela de coleta: o BCB publica a série mensal a partir de jan/2022.
ANO_MES_INICIAL = 202201
# Defasagem observada da publicação mensal do BCB (em dez/2026 a última
# data-base publicada era out/2026). O teto da coleta é DERIVADO da data
# (auditoria 14/12), nunca um AAAAMM fixo que envelhece em silêncio nem
# um mês futuro ainda não publicado. Se o BCB acelerar/atrasar, ajuste
# só esta constante — a re-coleta continua validando cada linha.
DEFASAGEM_MESES_BCB = 2


def ano_mes_final(hoje: datetime.date | None = None) -> int:
    """Último AAAAMM esperado como publicado: mês corrente menos a defasagem."""
    hoje = hoje or datetime.date.today()
    total = hoje.year * 12 + (hoje.month - 1) - DEFASAGEM_MESES_BCB
    ano, mes = divmod(total, 12)
    return max(ANO_MES_INICIAL, ano * 100 + mes + 1)


# Compatibilidade: valor derivado na importação (quem precisa do teto
# atual em execução longa deve chamar ano_mes_final()).
ANO_MES_FINAL = ano_mes_final()


class ErroBCB(RuntimeError):
    """Falha ao buscar dados no BCB (rede, HTTP ou payload inesperado)."""


def meses_entre(inicio: int, fim: int) -> list[int]:
    """Lista de AAAAMM entre inicio e fim (inclusive), validada."""
    if not (
        isinstance(inicio, int)
        and not isinstance(inicio, bool)
        and isinstance(fim, int)
        and not isinstance(fim, bool)
    ):
        raise ValueError("inicio e fim devem ser inteiros AAAAMM")
    if inicio % 100 < 1 or inicio % 100 > 12 or fim % 100 < 1 or fim % 100 > 12:
        raise ValueError(f"AAAAMM inválido: {inicio}..{fim}")
    if inicio > fim:
        raise ValueError(f"inicio {inicio} maior que fim {fim}")
    meses: list[int] = []
    ano, mes = inicio // 100, inicio % 100
    while (ano, mes) <= (fim // 100, fim % 100):
        meses.append(ano * 100 + mes)
        mes += 1
        if mes == 13:
            ano, mes = ano + 1, 1
    return meses


class _RedirectRestrito(urllib.request.HTTPRedirectHandler):
    """Redirect só dentro do host permitido (SSRF de cliente)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith("https://" + HOST_PERMITIDO + "/"):
            raise ErroBCB(f"redirect para fora do host permitido: {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _buscar_json(url: str) -> dict:
    """GET HTTPS com timeout, retry e teto de tamanho. Retorna o JSON."""
    if not url.startswith("https://" + HOST_PERMITIDO + "/"):
        raise ErroBCB(f"URL fora do host permitido: {url}")
    ultimo_erro: Exception | None = None
    for tentativa in range(1, TENTATIVAS_MAXIMAS + 1):
        try:
            requisicao = urllib.request.Request(
                url, headers={"Accept": "application/json"}
            )
            opener = urllib.request.build_opener(_RedirectRestrito())
            with opener.open(requisicao, timeout=TIMEOUT_SEGUNDOS) as resposta:
                if not resposta.geturl().startswith(
                    "https://" + HOST_PERMITIDO + "/"
                ):
                    raise ErroBCB(f"URL final fora do host permitido: {resposta.geturl()}")
                if resposta.status != 200:
                    raise ErroBCB(f"HTTP {resposta.status} em {url}")
                corpo = resposta.read(TAMANHO_MAXIMO_RESPOSTA_BYTES + 1)
                if len(corpo) > TAMANHO_MAXIMO_RESPOSTA_BYTES:
                    raise ErroBCB(
                        f"resposta maior que o teto de "
                        f"{TAMANHO_MAXIMO_RESPOSTA_BYTES} bytes em {url}"
                    )
                def _constante_invalida(nome: str):
                    raise ErroBCB(f"constante JSON inválida no payload: {nome}")

                dados = json.loads(
                    corpo.decode("utf-8"), parse_constant=_constante_invalida
                )
                if (
                    not isinstance(dados, dict)
                    or "value" not in dados
                    or not isinstance(dados["value"], list)
                ):
                    raise ErroBCB(f"payload inesperado (sem 'value') em {url}")
                return dados
        except ErroBCB:
            raise
        except (
            urllib.error.URLError,
            TimeoutError,
            json.JSONDecodeError,
            UnicodeDecodeError,
        ) as exc:
            ultimo_erro = exc
            if tentativa < TENTATIVAS_MAXIMAS:
                time.sleep(2**tentativa)
    raise ErroBCB(
        f"falha após {TENTATIVAS_MAXIMAS} tentativas em {url}: {ultimo_erro}"
    )


def buscar_fraudes_por_database(database: int) -> list[dict]:
    """Uma chamada ao recurso EstatisticasFraudesPix (janela de meses).

    O BCB devolve uma janela de meses ao redor da data-base informada
    (não um único mês); por isso a coleta chama várias data-bases e
    deduplica por AnoMes.
    """
    if (
        not isinstance(database, int)
        or isinstance(database, bool)
        or not 202001 <= database <= (datetime.date.today().year + 1) * 100 + 12
    ):
        raise ValueError(f"Database inválida: {database!r}")
    url = (
        f"{BASE_URL}/EstatisticasFraudesPix(Database='{database}')"
    )
    return cast("list[dict]", _buscar_json(url)["value"])


def buscar_usuarios_dict() -> list[dict]:
    """Série completa de usuários cadastrados no DICT (sem parâmetro)."""
    url = f"{BASE_URL}/PixUsuariosCadastradosDICT"
    return cast("list[dict]", _buscar_json(url)["value"])


def coletar_fraudes(
    inicio: int = ANO_MES_INICIAL,
    fim: int | None = None,
    buscar=buscar_fraudes_por_database,
    paralelismo: int = 4,
) -> list[dict]:
    """Coleta a série mensal completa de fraudes, deduplicada por AnoMes.

    Chama uma data-base por mês do intervalo e deduplica: se o BCB
    devolver o mesmo mês em duas janelas com valores diferentes, aborta
    (divergência de dado = erro, nunca escolha silenciosa).
    """
    from concurrent.futures import ThreadPoolExecutor

    if fim is None:
        fim = ano_mes_final()
    por_mes: dict[int, dict] = {}
    databases = meses_entre(inicio, fim)
    with ThreadPoolExecutor(max_workers=max(1, paralelismo)) as executor:
        resultados = list(executor.map(buscar, databases))
    for database, linhas in zip(databases, resultados, strict=True):
        for linha in linhas:
            ano_mes = linha.get("AnoMes")
            if not isinstance(ano_mes, int):
                raise ErroBCB(
                    f"linha sem AnoMes inteiro na data-base {database}: {linha!r}"
                )
            if ano_mes in por_mes and por_mes[ano_mes] != linha:
                raise ErroBCB(
                    f"divergência do BCB para AnoMes {ano_mes} entre "
                    f"data-bases (valores diferentes para o mesmo mês)"
                )
            por_mes[ano_mes] = linha
    return [por_mes[mes] for mes in sorted(por_mes)]
