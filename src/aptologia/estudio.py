"""Un estudio de Aptología: metadatos, metodología y la tabla de datos."""
from __future__ import annotations

import io
from dataclasses import dataclass, field
from typing import Any, Dict, List, Union

import pandas as pd

from . import _red


def _url_estudio(ref: Union[str, "Estudio"]) -> str:
    if isinstance(ref, Estudio):
        return ref.url
    ref = str(ref).strip()
    if ref.startswith("http://") or ref.startswith("https://"):
        ref = ref.split("#")[0].split("?")[0].rstrip("/")
        for fin in ("/datos.json", "/datos.csv", "/README.md"):
            if ref.endswith(fin):
                ref = ref[: -len(fin)]
        return ref
    if "/" in ref:
        raise ValueError("Pasa un slug (por ejemplo 'asequibilidad-alquiler-salario-minimo-argentina') o una URL completa.")
    return f"{_red.BASE}/estudios/{ref}"


@dataclass
class Estudio:
    """Estudio descargado. ``datos`` es un DataFrame; ``metadatos`` trae el resto."""

    url: str
    titulo: str
    resumen: str
    fecha: str
    edicion: str
    licencia: str
    autores: str
    palabras_clave: List[str]
    paises: List[str]
    metodologia: Dict[str, Any]
    datos: pd.DataFrame
    metadatos: Dict[str, Any] = field(repr=False, default_factory=dict)

    @property
    def slug(self) -> str:
        return self.url.rsplit("/", 1)[-1]

    def cita(self) -> str:
        """Cita sugerida (CC BY 4.0 exige atribución)."""
        anio = (self.fecha or "")[:4]
        return f"{self.autores} ({anio}). {self.titulo}. Aptología. {self.url}"

    def __repr__(self) -> str:  # pragma: no cover - cosmético
        return f"Estudio({self.titulo!r}, filas={len(self.datos)}, url={self.url!r})"


def estudio(ref: Union[str, Estudio]) -> Estudio:
    """Descarga un estudio completo desde su slug o URL (usa ``datos.json``)."""
    base = _url_estudio(ref)
    d = _red.descargar_json(base + "/datos.json")
    columnas = d.get("columns", [])
    filas = d.get("rows", [])
    df = pd.DataFrame(filas, columns=columnas)
    return Estudio(
        url=d.get("url", base),
        titulo=d.get("title", ""),
        resumen=d.get("abstract", ""),
        fecha=d.get("date", ""),
        edicion=d.get("edition", ""),
        licencia=d.get("license", "CC-BY-4.0"),
        autores=d.get("authors", "Equipo de datos de Aptología"),
        palabras_clave=list(d.get("keywords", [])),
        paises=list(d.get("countries", [])),
        metodologia=d.get("methodology", {}),
        datos=df,
        metadatos={k: v for k, v in d.items() if k not in ("rows",)},
    )


def datos(ref: Union[str, Estudio]) -> pd.DataFrame:
    """Solo la tabla del estudio como DataFrame (usa ``datos.csv``)."""
    if isinstance(ref, Estudio):
        return ref.datos
    base = _url_estudio(ref)
    crudo = _red.descargar_bytes(base + "/datos.csv")
    return pd.read_csv(io.BytesIO(crudo))


def datos_varios(slugs, agregar_estudio: bool = True) -> pd.DataFrame:
    """Une las tablas de varios estudios con la misma estructura.

    Con ``agregar_estudio=True`` añade la columna ``estudio`` con el slug de origen.
    """
    partes = []
    for s in slugs:
        t = datos(s).copy()
        if agregar_estudio:
            t.insert(0, "estudio", _url_estudio(s).rsplit("/", 1)[-1])
        partes.append(t)
    return pd.concat(partes, ignore_index=True) if partes else pd.DataFrame()
