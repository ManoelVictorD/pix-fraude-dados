"""Alvo de fuzzing A46: validação de linhas do BCB (API Olinda).

Toda linha vinda da API Olinda passa por `validar_linha_fraude` ANTES de
entrar na camada Bronze — é entrada externa, fail-closed. O alvo alimenta
o validador com linhas JSON arbitrárias.

Exceção documentada (única aceita): DadoInvalidoError (ValueError) —
linha fora do contrato.
Qualquer outra exceção é um crash e falha o fuzzing.
"""

import json
import os
import sys

import atheris

sys.path.insert(
    0,
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"),
)

from pix_fraude_dados.validate import DadoInvalidoError, validar_linha_fraude  # noqa: E402


def TestOneInput(data: bytes) -> None:
    text = data.decode("utf-8", errors="replace")
    try:
        obj = json.loads(text)
    except ValueError:
        return
    if not isinstance(obj, dict):
        return
    try:
        validar_linha_fraude(obj)
    except DadoInvalidoError:
        # ESP-17: linha invalida e o desfecho esperado do fuzz; o que
        # reprova e excecao de outro tipo escapar da validacao.
        pass


def main() -> None:
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
