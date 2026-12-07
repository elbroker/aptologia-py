"""Países cubiertos por Aptología y utilidades para normalizar nombres."""
from __future__ import annotations

import unicodedata
from typing import Optional

#: código ISO-2 (minúsculas) -> nombre en español
PAISES = {
    "ar": "Argentina",
    "be": "Bélgica",
    "bo": "Bolivia",
    "br": "Brasil",
    "ca": "Canadá",
    "ch": "Suiza",
    "cl": "Chile",
    "co": "Colombia",
    "de": "Alemania",
    "do": "República Dominicana",
    "ec": "Ecuador",
    "es": "España",
    "fr": "Francia",
    "it": "Italia",
    "mx": "México",
    "pe": "Perú",
    "pt": "Portugal",
    "py": "Paraguay",
    "uk": "Reino Unido",
    "us": "Estados Unidos",
    "uy": "Uruguay",
    "ve": "Venezuela",
}


def sin_acentos(texto: str) -> str:
    """Minúsculas y sin tildes, para comparar texto."""
    s = unicodedata.normalize("NFKD", str(texto))
    return "".join(c for c in s if not unicodedata.combining(c)).lower().strip()


_ALIAS = {sin_acentos(n): c for c, n in PAISES.items()}
_ALIAS.update(
    {
        "brazil": "br",
        "spain": "es",
        "mexico": "mx",
        "peru": "pe",
        "panama": "pa",
        "dominican republic": "do",
        "united states": "us",
        "usa": "us",
        "eeuu": "us",
        "canada": "ca",
        "france": "fr",
        "germany": "de",
        "italy": "it",
        "switzerland": "ch",
        "belgium": "be",
        "united kingdom": "uk",
        "gb": "uk",
    }
)


def codigo_pais(pais: str) -> Optional[str]:
    """Convierte 'Colombia', 'colombia' o 'co' al código 'co'. Si no lo reconoce, None."""
    clave = sin_acentos(pais)
    if clave in PAISES:
        return clave
    return _ALIAS.get(clave)
