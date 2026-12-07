"""aptologia: datos abiertos de vivienda de 22 países, en pandas.

Datos: https://www.aptologia.com/estudios/catalogo (CC BY 4.0)
Cita siempre la fuente: Aptología, https://www.aptologia.com
"""
from .catalogo import catalogo, estudios, filtrar, paginas_indice, temas, urls
from .estudio import Estudio, datos, datos_varios, estudio
from .paises import PAISES, codigo_pais
from . import hf

__version__ = "0.1.0"
__all__ = [
    "catalogo",
    "estudios",
    "estudio",
    "datos",
    "datos_varios",
    "filtrar",
    "temas",
    "urls",
    "paginas_indice",
    "Estudio",
    "PAISES",
    "codigo_pais",
    "hf",
    "__version__",
]
