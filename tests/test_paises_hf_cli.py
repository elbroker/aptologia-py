import aptologia
from aptologia import __main__ as cli
from aptologia.paises import codigo_pais


def test_codigo_pais():
    assert codigo_pais("Colombia") == "co"
    assert codigo_pais("MÉXICO") == "mx"
    assert codigo_pais("br") == "br"
    assert codigo_pais("Brazil") == "br"
    assert codigo_pais("nada") is None


def test_hf_listar():
    df = aptologia.hf.listar(buscar="qa")
    assert list(df.columns) == ["id", "descargas", "likes", "actualizado"]
    assert df.iloc[0]["id"] == "aptologia/qa"


def test_hf_nombre_completo():
    assert aptologia.hf._id_completo("x") == "aptologia/x"
    assert aptologia.hf._id_completo("otro/x") == "otro/x"


def test_cli_buscar(capsys):
    assert cli.main(["buscar", "--ciudad", "medellin"]) == 0
    salida = capsys.readouterr().out
    assert "asequibilidad-medellin" in salida


def test_cli_datos(capsys):
    assert cli.main(["datos", "asequibilidad-medellin"]) == 0
    assert "lugar,n,salarios_minimos" in capsys.readouterr().out


def test_cli_sin_comando(capsys):
    assert cli.main([]) == 0


def test_hf_archivos_parquet(monkeypatch):
    from aptologia import _red

    arbol = [
        {"path": "data", "type": "directory"},
        {"path": "data/es-00000.parquet", "type": "file"},
        {"path": "data/en-00000.parquet", "type": "file"},
        {"path": "README.md", "type": "file"},
    ]
    monkeypatch.setattr(_red, "descargar_json", lambda u, **k: arbol)
    todas = aptologia.hf.archivos_parquet("qa-x")
    assert len(todas) == 2
    solo_es = aptologia.hf.archivos_parquet("qa-x", config="es")
    assert solo_es == ["https://huggingface.co/datasets/aptologia/qa-x/resolve/main/data/es-00000.parquet"]
    import pytest

    with pytest.raises(FileNotFoundError):
        aptologia.hf.archivos_parquet("qa-x", config="zz")
