import pytest

from aptologia import _red


def test_dir_cache_variable(tmp_path, monkeypatch):
    monkeypatch.setenv("APTOLOGIA_CACHE", str(tmp_path / "c"))
    assert _red.dir_cache() == tmp_path / "c"


@pytest.mark.network
def test_red_real_estudio_y_catalogo():
    import aptologia

    e = aptologia.estudio("asequibilidad-alquiler-salario-minimo-argentina")
    assert len(e.datos) >= 1 and e.url.startswith("https://www.aptologia.com/")
    cat = aptologia.catalogo(paginas=1)
    assert len(cat) > 1000
    assert len(aptologia.estudios(pais="Argentina", paginas=1)) > 0
