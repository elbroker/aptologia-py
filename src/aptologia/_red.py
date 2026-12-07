"""Descargas con caché en disco (solo biblioteca estándar)."""
from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Optional

BASE = "https://www.aptologia.com"
USER_AGENT = "aptologia-python/{v} (+https://www.aptologia.com)"


def _version() -> str:
    from . import __version__

    return __version__


def dir_cache() -> Path:
    """Carpeta de caché. Se puede cambiar con la variable APTOLOGIA_CACHE."""
    raiz = os.environ.get("APTOLOGIA_CACHE")
    if raiz:
        p = Path(raiz)
    else:
        xdg = os.environ.get("XDG_CACHE_HOME")
        p = (Path(xdg) if xdg else Path.home() / ".cache") / "aptologia"
    p.mkdir(parents=True, exist_ok=True)
    return p


def descargar_bytes(url: str, timeout: float = 60.0, reintentos: int = 3) -> bytes:
    """Baja una URL y devuelve los bytes. Reintenta ante errores temporales."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT.format(v=_version()),
            "Accept-Encoding": "identity",
        },
    )
    ultimo: Optional[Exception] = None
    for intento in range(reintentos):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                raise FileNotFoundError(f"No existe: {url}") from e
            ultimo = e
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            ultimo = e
        time.sleep(1.5 * (intento + 1))
    raise ConnectionError(f"No pude descargar {url}: {ultimo}")


def descargar_json(url: str, **kw):
    return json.loads(descargar_bytes(url, **kw).decode("utf-8"))


def archivo_cache(url: str, max_edad_horas: Optional[float] = 24.0, refrescar: bool = False) -> Path:
    """Devuelve la ruta local de `url`, descargándola si no está en caché o venció."""
    nombre = hashlib.sha1(url.encode()).hexdigest()[:16] + "_" + url.rsplit("/", 1)[-1][:60]
    ruta = dir_cache() / nombre
    if not refrescar and ruta.exists():
        if max_edad_horas is None or (time.time() - ruta.stat().st_mtime) < max_edad_horas * 3600:
            return ruta
    datos = descargar_bytes(url)
    tmp = ruta.with_suffix(ruta.suffix + ".part")
    tmp.write_bytes(datos)
    tmp.replace(ruta)
    return ruta
