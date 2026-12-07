import io
import json

import pytest

from aptologia import _red

INDICE = {
    "name": "Estudios de datos de vivienda de Aptología",
    "total": 3,
    "pages": [
        {"json": "https://x/index-001.json", "csv": "https://x/index-001.csv", "urls": "https://x/urls-001.txt"},
    ],
}

CSV = (
    "slug,url,title,abstract,keywords,countries,topic,n,dataset_csv,dataset_json,readme,license,license_url,authors,version,edition,date\n"
    'asequibilidad-medellin,https://www.aptologia.com/estudios/asequibilidad-medellin,"Alquiler en Medellín (Colombia) cuesta 1,2 salarios",Resumen uno,asequibilidad; Colombia; Medellín,co,asequibilidad,300,u1,u2,u3,CC-BY-4.0,l,Equipo,1,2026-12,2026-12-06\n'
    'barrios-bogota,https://www.aptologia.com/estudios/barrios-bogota,Barrios de Bogotá,Resumen dos,barrios; Colombia; Bogotá,co,barrios,900,u1,u2,u3,CC-BY-4.0,l,Equipo,1,2026-12,2026-12-06\n'
    'comparar-ar-co,https://www.aptologia.com/estudios/comparar-ar-co,Argentina vs Colombia,Resumen tres,comparar,co; ar,comparar,50,u1,u2,u3,CC-BY-4.0,l,Equipo,1,2026-12,2026-12-06\n'
)

DATOS_JSON = {
    "title": "Alquiler en Medellín (Colombia) cuesta 1,2 salarios",
    "url": "https://www.aptologia.com/estudios/asequibilidad-medellin",
    "version": 1,
    "date": "2026-12-06",
    "edition": "2026-12",
    "license": "CC-BY-4.0",
    "authors": "Equipo de datos de Aptología",
    "abstract": "Resumen uno",
    "keywords": ["asequibilidad", "Medellín"],
    "countries": ["co"],
    "methodology": {"n": 300, "fuente": "Avisos publicados en portales inmobiliarios"},
    "columns": ["lugar", "n", "salarios_minimos"],
    "rows": [["Medellín", 300, 1.2], ["Envigado", 80, 1.4]],
}

DATOS_CSV = "lugar,n,salarios_minimos\nMedellín,300,1.2\nEnvigado,80,1.4\n"


@pytest.fixture(autouse=True)
def red_falsa(request, monkeypatch, tmp_path):
    """Reemplaza la red por respuestas fijas y aísla la caché."""
    monkeypatch.setenv("APTOLOGIA_CACHE", str(tmp_path / "cache"))
    if request.node.get_closest_marker("network"):
        yield
        return

    def falso(url, timeout=60.0, reintentos=3):
        if url.endswith("/estudios/index.json"):
            return json.dumps(INDICE).encode()
        if url.endswith("index-001.csv"):
            return CSV.encode("utf-8")
        if url.endswith("/asequibilidad-medellin/datos.json"):
            return json.dumps(DATOS_JSON).encode()
        if url.endswith("/asequibilidad-medellin/datos.csv"):
            return DATOS_CSV.encode()
        if url.endswith("urls.txt"):
            return b"https://a\nhttps://b\n\n"
        if "huggingface.co/api/datasets?" in url:
            return json.dumps([{"id": "aptologia/qa", "downloads": 5, "likes": 1, "lastModified": "2026-12-01"}]).encode()
        raise FileNotFoundError(url)

    monkeypatch.setattr(_red, "descargar_bytes", falso)
    yield
