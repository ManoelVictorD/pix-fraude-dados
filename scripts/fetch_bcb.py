#!/usr/bin/env python3
"""Baixa os dados públicos do BCB (Olinda) para data/raw/.

Uso:
    python scripts/fetch_bcb.py [--inicio AAAAMM] [--fim AAAAMM]

Gera:
- data/raw/bcb_fraudes_pix.json — série mensal validada (deduplicada)
- data/raw/bcb_usuarios_dict.json — usuários cadastrados no DICT
- data/raw/manifest.json — proveniência (URLs, data da coleta, contagens, sha256)

Nenhum segredo é usado: a API do BCB é pública e anônima.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pix_fraude_dados import bcb
from pix_fraude_dados.validate import (
    inconsistencia_contestados,
    validar_linha_dict,
    validar_linha_fraude,
)

RAIZ = Path(__file__).resolve().parents[1]
DIR_RAW = RAIZ / "data" / "raw"


def _sha256(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Baixa dados do BCB (Olinda).")
    parser.add_argument("--inicio", type=int, default=bcb.ANO_MES_INICIAL)
    parser.add_argument("--fim", type=int, default=bcb.ano_mes_final())
    args = parser.parse_args()

    DIR_RAW.mkdir(parents=True, exist_ok=True)

    print(f"Coletando fraudes no Pix ({args.inicio}..{args.fim}) ...", flush=True)
    brutas = bcb.coletar_fraudes(inicio=args.inicio, fim=args.fim)
    validadas = [
        validar_linha_fraude(linha, contexto=f"fetch/{linha.get('AnoMes')}")
        for linha in brutas
    ]
    discrepancias = [
        {"ano_mes": linha["AnoMes"], "diferenca_unidades": inconsistencia_contestados(linha)}
        for linha in validadas
        if inconsistencia_contestados(linha) != 0
    ]
    if discrepancias:
        print(
            "  Aviso: divergências aceitas+rejeitadas vs contestados "
            f"(dentro da tolerância de 10 un.): {discrepancias}",
            flush=True,
        )
    caminho_fraudes = DIR_RAW / "bcb_fraudes_pix.json"
    caminho_fraudes.write_text(
        json.dumps(validadas, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"  {len(validadas)} meses validados -> {caminho_fraudes}", flush=True)

    print("Coletando usuários cadastrados no DICT ...", flush=True)
    usuarios = [
        validar_linha_dict(linha, contexto="fetch/dict")
        for linha in bcb.buscar_usuarios_dict()
    ]
    caminho_dict = DIR_RAW / "bcb_usuarios_dict.json"
    caminho_dict.write_text(
        json.dumps(usuarios, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"  {len(usuarios)} meses -> {caminho_dict}", flush=True)

    manifesto = {
        "coletado_em": datetime.now(timezone.utc).isoformat(),
        "fontes": [
            {
                "recurso": "EstatisticasFraudesPix",
                "url": "https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/odata/EstatisticasFraudesPix",
                "dataset": "https://dadosabertos.bcb.gov.br/dataset/pix",
                "licenca": "ODbL",
            },
            {
                "recurso": "PixUsuariosCadastradosDICT",
                "url": "https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/odata/PixUsuariosCadastradosDICT",
                "dataset": "https://dadosabertos.bcb.gov.br/dataset/pix",
                "licenca": "ODbL",
            },
        ],
        "intervalo_coletado": {"inicio": args.inicio, "fim": args.fim},
        "discrepancias_dentro_da_tolerancia": discrepancias,
        "arquivos": {
            "bcb_fraudes_pix.json": {
                "linhas": len(validadas),
                "sha256": _sha256(caminho_fraudes),
            },
            "bcb_usuarios_dict.json": {
                "linhas": len(usuarios),
                "sha256": _sha256(caminho_dict),
            },
        },
    }
    (DIR_RAW / "manifest.json").write_text(
        json.dumps(manifesto, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print("Manifesto gravado em data/raw/manifest.json", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
