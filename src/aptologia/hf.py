"""Cargador de los datasets de la organización ``aptologia`` en Hugging Face."""
from __future__ import annotations

import io
import urllib.parse
from typing import List, Optional

import pandas as pd

from . import _red

ORG = "aptologia"
API = "https://huggingface.co/api"


def listar(buscar: Optional[str] = None, limite: int = 100) -> pd.DataFrame:
    """Lista los datasets públicos de ``aptologia`` en Hugging Face.

    Devuelve ``id``, ``descargas``, ``likes`` y ``actualizado``. ``buscar`` filtra por texto.
    """
    params = {"author": ORG, "limit": str(int(limite)), "sort": "downloads", "direction": "-1"}
    if buscar:
        params["search"] = buscar
    datos = _red.descargar_json(f"{API}/datasets?{urllib.parse.urlencode(params)}")
    filas = [
        {
            "id": d.get("id"),
            "descargas": d.get("downloads"),
            "likes": d.get("likes"),
            "actualizado": d.get("lastModified"),
        }
        for d in datos
    ]
    return pd.DataFrame(filas, columns=["id", "descargas", "likes", "actualizado"])


def _id_completo(nombre: str) -> str:
    return nombre if "/" in nombre else f"{ORG}/{nombre}"


def archivos_parquet(nombre: str, split: str = "train", config: Optional[str] = None) -> List[str]:
    """URLs de los archivos Parquet de un dataset (los del propio repositorio).

    ``config`` filtra por configuración/idioma (por ejemplo ``"es"``): se aceptan archivos
    como ``data/es-00000.parquet`` o ``es/train-0000.parquet``.
    """
    ident = _id_completo(nombre)
    arbol = _red.descargar_json(f"{API}/datasets/{ident}/tree/main?recursive=true")
    rutas = [x["path"] for x in arbol if x.get("type", "file") == "file" and x["path"].endswith(".parquet")]
    if config is not None:
        sel = [r for r in rutas if r.rsplit("/", 1)[-1].startswith(config + "-") or f"/{config}/" in f"/{r}"]
        if not sel:
            raise FileNotFoundError(f"{ident} no tiene archivos Parquet para config={config!r}.")
        rutas = sel
    if split:
        con_split = [r for r in rutas if split in r]
        if con_split:
            rutas = con_split
    if not rutas:
        raise FileNotFoundError(f"{ident} no tiene archivos Parquet.")
    return [f"https://huggingface.co/datasets/{ident}/resolve/main/{urllib.parse.quote(r)}" for r in sorted(rutas)]


def cargar(
    nombre: str,
    split: str = "train",
    filas: Optional[int] = None,
    usar: str = "auto",
    config: Optional[str] = None,
) -> pd.DataFrame:
    """Carga un dataset de Aptología desde Hugging Face como DataFrame.

    Parameters
    ----------
    nombre:
        Nombre corto (``"qa-tablas-colombia"``) o completo (``"aptologia/qa-tablas-colombia"``).
    split:
        Partición, normalmente ``"train"``.
    filas:
        Máximo de filas a devolver (útil con datasets de millones de filas).
    config:
        Configuración del dataset, normalmente un idioma (``"es"``, ``"en"``...). Si es ``None``
        se cargan todas las configuraciones.
    usar:
        ``"datasets"`` usa la biblioteca de Hugging Face, ``"parquet"`` lee los
        Parquet directamente (requiere ``pyarrow``), ``"auto"`` prueba ``datasets`` y luego Parquet.
    """
    ident = _id_completo(nombre)
    if usar not in ("auto", "datasets", "parquet"):
        raise ValueError("usar debe ser 'auto', 'datasets' o 'parquet'")
    if usar in ("auto", "datasets"):
        try:
            from datasets import load_dataset  # type: ignore
        except ImportError:
            if usar == "datasets":
                raise ImportError("Instala la biblioteca con: pip install 'aptologia[hf]'")
        else:
            ds = load_dataset(ident, config, split=split, streaming=filas is not None)
            if filas is not None:
                return pd.DataFrame(list(ds.take(int(filas))))
            return ds.to_pandas()
    partes, total = [], 0
    for url in archivos_parquet(nombre, split, config):
        df = pd.read_parquet(io.BytesIO(_red.descargar_bytes(url, timeout=300)))
        partes.append(df)
        total += len(df)
        if filas is not None and total >= filas:
            break
    out = pd.concat(partes, ignore_index=True)
    return out.head(int(filas)) if filas is not None else out
