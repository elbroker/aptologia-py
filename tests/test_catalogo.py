import pytest

import aptologia


def test_catalogo_lee_paginas():
    df = aptologia.catalogo()
    assert len(df) == 3
    assert {"slug", "url", "title", "countries", "topic", "n"} <= set(df.columns)


def test_pagina_invalida():
    with pytest.raises(ValueError):
        aptologia.catalogo(paginas=[5])


def test_filtro_pais_exacto_y_multiple():
    df = aptologia.estudios(pais="Argentina")
    assert list(df["slug"]) == ["comparar-ar-co"]
    assert len(aptologia.estudios(pais="co")) == 3


def test_filtro_ciudad_ignora_tildes():
    df = aptologia.estudios(ciudad="medellin")
    assert list(df["slug"]) == ["asequibilidad-medellin"]
    assert list(aptologia.estudios(ciudad="BOGOTÁ")["slug"]) == ["barrios-bogota"]


def test_filtro_tema_texto_limite():
    assert len(aptologia.estudios(tema="barrios")) == 1
    assert len(aptologia.estudios(texto="resumen")) == 3
    assert len(aptologia.estudios(texto="resumen", limite=2)) == 2


def test_pais_desconocido():
    with pytest.raises(ValueError):
        aptologia.estudios(pais="Atlantida")


def test_temas_y_urls():
    assert aptologia.temas(aptologia.catalogo()).sum() == 3
    assert aptologia.urls() == ["https://a", "https://b"]


def test_cache_en_disco(monkeypatch):
    aptologia.catalogo()
    from aptologia import _red

    def no_red(*a, **k):
        raise AssertionError("debió usar la caché")

    monkeypatch.setattr(_red, "descargar_bytes", no_red)
    # el índice (index.json) no se cachea, pero el CSV sí
    monkeypatch.setattr(_red, "descargar_json", lambda u, **k: {"pages": [{"csv": "https://x/index-001.csv"}]})
    assert len(aptologia.catalogo()) == 3
