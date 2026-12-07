"""Catálogo de estudios de Aptología (https://www.aptologia.com/estudios/catalogo)."""
from __future__ import annotations

import io
from concurrent.futures import ThreadPoolExecutor
from typing import Iterable, List, Optional, Sequence, Union

import pandas as pd

from . import _red
from .paises import codigo_pais, sin_acentos

URL_INDICE = f"{_red.BASE}/estudios/index.json"
URL_URLS = f"{_red.BASE}/estudios/urls.txt"


def paginas_indice() -> List[dict]:
    """Lista las páginas del catálogo (cada una con 5.000 estudios): json, csv y urls."""
    return _red.descargar_json(URL_INDICE)["pages"]


def _leer_pagina(url_csv: str, refrescar: bool) -> pd.DataFrame:
    ruta = _red.archivo_cache(url_csv, refrescar=refrescar)
    return pd.read_csv(ruta, dtype={"version": "Int64"}, keep_default_na=False, na_values=[""])


def catalogo(
    paginas: Optional[Union[int, Sequence[int]]] = None,
    refrescar: bool = False,
    hilos: int = 4,
) -> pd.DataFrame:
    """Devuelve el catálogo de estudios como DataFrame.

    Cada fila es un estudio con ``slug``, ``url``, ``title``, ``abstract``,
    ``keywords``, ``countries``, ``topic``, ``n`` (avisos únicos), enlaces a
    ``dataset_csv`` / ``dataset_json`` y licencia (CC BY 4.0).

    Parameters
    ----------
    paginas:
        ``None`` baja todo el catálogo (unos 200 MB la primera vez, queda en
        caché). Un entero ``k`` baja solo las primeras ``k`` páginas; una lista
        baja las páginas indicadas (empiezan en 1).
    refrescar:
        Ignora la caché y vuelve a descargar.
    """
    todas = paginas_indice()
    if paginas is None:
        sel = list(range(1, len(todas) + 1))
    elif isinstance(paginas, int):
        sel = list(range(1, min(paginas, len(todas)) + 1))
    else:
        sel = [int(p) for p in paginas]
    for p in sel:
        if not 1 <= p <= len(todas):
            raise ValueError(f"La página {p} no existe (hay {len(todas)}).")
    urls = [todas[p - 1]["csv"] for p in sel]
    with ThreadPoolExecutor(max_workers=max(1, hilos)) as ex:
        partes = list(ex.map(lambda u: _leer_pagina(u, refrescar), urls))
    df = pd.concat(partes, ignore_index=True) if partes else pd.DataFrame()
    return df


def _contiene(serie: pd.Series, texto: str) -> pd.Series:
    t = sin_acentos(texto)
    return serie.fillna("").map(sin_acentos).str.contains(t, regex=False)


def filtrar(
    df: pd.DataFrame,
    pais: Optional[str] = None,
    ciudad: Optional[str] = None,
    tema: Optional[str] = None,
    texto: Optional[str] = None,
) -> pd.DataFrame:
    """Filtra un catálogo ya cargado. Los textos ignoran mayúsculas y tildes."""
    m = pd.Series(True, index=df.index)
    if pais:
        cod = codigo_pais(pais)
        if cod is None:
            raise ValueError(f"País desconocido: {pais!r}. Usa un nombre o un código como 'co'.")
        m &= df["countries"].fillna("").str.split(r"\s*;\s*", regex=True).map(lambda xs: cod in xs)
    if ciudad:
        m &= _contiene(df["title"], ciudad) | _contiene(df["keywords"], ciudad)
    if tema:
        m &= _contiene(df["topic"], tema)
    if texto:
        m &= _contiene(df["title"], texto) | _contiene(df["abstract"], texto) | _contiene(df["keywords"], texto)
    return df[m].reset_index(drop=True)


def estudios(
    pais: Optional[str] = None,
    ciudad: Optional[str] = None,
    tema: Optional[str] = None,
    texto: Optional[str] = None,
    paginas: Optional[Union[int, Sequence[int]]] = None,
    limite: Optional[int] = None,
) -> pd.DataFrame:
    """Busca estudios por país, ciudad, tema o texto libre.

    >>> import aptologia
    >>> aptologia.estudios(pais="Colombia", ciudad="Medellín", tema="barrios")  # doctest: +SKIP

    Devuelve el mismo DataFrame que :func:`catalogo`, ya filtrado. Para bajar
    la tabla de un estudio usa :func:`aptologia.datos`.
    """
    df = filtrar(catalogo(paginas), pais=pais, ciudad=ciudad, tema=tema, texto=texto)
    if limite is not None:
        df = df.head(int(limite))
    return df


def temas(df: Optional[pd.DataFrame] = None) -> pd.Series:
    """Cuenta de estudios por tema."""
    df = catalogo() if df is None else df
    return df["topic"].value_counts()


def urls() -> List[str]:
    """Todas las URLs de estudios (``urls.txt``)."""
    texto = _red.descargar_bytes(URL_URLS).decode("utf-8")
    return [l.strip() for l in texto.splitlines() if l.strip()]
