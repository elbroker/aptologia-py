import pandas as pd
import pytest

import aptologia


def test_estudio_completo():
    e = aptologia.estudio("asequibilidad-medellin")
    assert e.slug == "asequibilidad-medellin"
    assert list(e.datos.columns) == ["lugar", "n", "salarios_minimos"]
    assert len(e.datos) == 2
    assert e.licencia == "CC-BY-4.0"
    assert "aptologia.com/estudios/asequibilidad-medellin" in e.cita()
    assert e.cita().startswith("Equipo de datos de Aptología (2026)")


def test_datos_csv_y_url_completa():
    df = aptologia.datos("asequibilidad-medellin")
    assert isinstance(df, pd.DataFrame) and len(df) == 2
    df2 = aptologia.datos("https://www.aptologia.com/estudios/asequibilidad-medellin/datos.csv")
    assert df.equals(df2)


def test_datos_varios_agrega_columna():
    df = aptologia.datos_varios(["asequibilidad-medellin", "asequibilidad-medellin"])
    assert len(df) == 4
    assert set(df["estudio"]) == {"asequibilidad-medellin"}


def test_slug_invalido():
    with pytest.raises(ValueError):
        aptologia.datos("a/b")


def test_estudio_inexistente():
    with pytest.raises(FileNotFoundError):
        aptologia.estudio("no-existe")
