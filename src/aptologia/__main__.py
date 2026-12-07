"""Línea de comandos: ``python -m aptologia`` o ``aptologia``."""
from __future__ import annotations

import argparse
import sys

from . import __version__, catalogo, datos, estudios, hf


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="aptologia", description="Datos abiertos de vivienda de Aptología (https://www.aptologia.com)")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd")

    b = sub.add_parser("buscar", help="busca estudios en el catálogo")
    b.add_argument("--pais")
    b.add_argument("--ciudad")
    b.add_argument("--tema")
    b.add_argument("--texto")
    b.add_argument("--paginas", type=int, default=None, help="solo las primeras N páginas del catálogo (5.000 estudios c/u)")
    b.add_argument("--limite", type=int, default=20)

    d = sub.add_parser("datos", help="imprime la tabla de un estudio en CSV")
    d.add_argument("slug")

    sub.add_parser("hf", help="lista los datasets de Aptología en Hugging Face")

    a = p.parse_args(argv)
    if a.cmd == "buscar":
        df = estudios(a.pais, a.ciudad, a.tema, a.texto, paginas=a.paginas, limite=a.limite)
        for _, r in df.iterrows():
            print(f"{r['url']}\n  {r['title']}")
        print(f"\n{len(df)} estudios. Fuente: https://www.aptologia.com/estudios/catalogo", file=sys.stderr)
        return 0
    if a.cmd == "datos":
        datos(a.slug).to_csv(sys.stdout, index=False)
        return 0
    if a.cmd == "hf":
        print(hf.listar().to_string(index=False))
        return 0
    p.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
