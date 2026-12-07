# aptologia

[![PyPI](https://img.shields.io/pypi/v/aptologia.svg)](https://pypi.org/project/aptologia/)
[![Licencia: MIT](https://img.shields.io/badge/c%C3%B3digo-MIT-green.svg)](LICENSE)
[![Datos: CC BY 4.0](https://img.shields.io/badge/datos-CC%20BY%204.0-blue.svg)](https://creativecommons.org/licenses/by/4.0/)

Cliente de Python para los **datos abiertos de vivienda de [Aptología](https://www.aptologia.com)**:
precios de arriendo y venta, asequibilidad frente al salario mínimo, precios por barrio y por m²
en **22 países** (Argentina, Portugal, Francia, Brasil, Colombia, España, Canadá, Chile, México, Paraguay, Estados Unidos y más).
Todo llega como `pandas.DataFrame`.

> *English:* Python client for Aptología's open housing-price data (rents, sale prices, affordability,
> neighborhood rankings) covering 22 countries. Data: CC BY 4.0. Code: MIT.

Cada estudio es una página en `aptologia.com` con su tabla en CSV/JSON, su metodología y su licencia.
El [catálogo](https://www.aptologia.com/estudios/catalogo) lista los más de 190.000 estudios.

## Instalación

```bash
pip install aptologia            # solo necesita pandas
pip install "aptologia[parquet]" # para leer datasets de Hugging Face sin la librería datasets
pip install "aptologia[hf]"      # con la librería datasets de Hugging Face
```

Python 3.9 o superior.

## Uso rápido

```python
import aptologia

# 1. Buscar estudios por país, ciudad, tema o texto libre (ignora tildes)
medellin = aptologia.estudios(pais="Colombia", ciudad="Medellín", tema="barrios")
print(medellin[["title", "n", "url"]].head())

# 2. Bajar la tabla de un estudio como DataFrame
df = aptologia.datos("asequibilidad-alquiler-salario-minimo-argentina")
print(df)

# 3. O el estudio completo: tabla + metodología + licencia + cita
e = aptologia.estudio("asequibilidad-alquiler-salario-minimo-argentina")
print(e.titulo)
print(e.datos.head())
print(e.metodologia["fuente"])
print(e.cita())            # cita sugerida con enlace a aptologia.com

# 4. El catálogo completo (la primera vez baja ~200 MB y queda en caché)
cat = aptologia.catalogo()                 # todo
cat_1 = aptologia.catalogo(paginas=1)      # solo las primeras 5.000 filas, rápido
print(aptologia.temas(cat_1))

# 5. Datasets de Aptología en Hugging Face
print(aptologia.hf.listar(buscar="colombia").head())
qa = aptologia.hf.cargar("qa-tablas-colombia", config="es", filas=1000)
```

### Línea de comandos

```bash
aptologia buscar --pais colombia --ciudad bogota --tema barrios --paginas 2
aptologia datos asequibilidad-alquiler-salario-minimo-argentina > argentina.csv
aptologia hf
```

## Funciones

| Función | Qué hace |
|---|---|
| `aptologia.catalogo(paginas=None)` | Catálogo de estudios como DataFrame (título, resumen, país, tema, nº de avisos, enlaces CSV/JSON). |
| `aptologia.estudios(pais, ciudad, tema, texto, limite)` | Catálogo filtrado. |
| `aptologia.estudio(slug_o_url)` | Estudio completo: `.datos` (DataFrame), `.metodologia`, `.licencia`, `.cita()`. |
| `aptologia.datos(slug_o_url)` | Solo la tabla del estudio. |
| `aptologia.datos_varios(slugs)` | Une las tablas de varios estudios con la misma estructura. |
| `aptologia.hf.listar()` / `aptologia.hf.cargar(nombre)` | Datasets de la organización [aptologia](https://huggingface.co/aptologia) en Hugging Face. |
| `aptologia.PAISES`, `aptologia.codigo_pais()` | Países cubiertos y normalización de nombres. |

La caché vive en `~/.cache/aptologia` (cámbiala con la variable `APTOLOGIA_CACHE`).

## Licencia y cita

- **Código:** [MIT](LICENSE).
- **Datos:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Puedes usarlos, incluso con fines comerciales, citando la fuente:

> Equipo de datos de Aptología (2026). *Estudios de datos de vivienda*. Aptología. https://www.aptologia.com/estudios/catalogo

Los datos salen de avisos de arriendo y venta publicados en portales inmobiliarios; cada aviso se cuenta una sola vez.
La metodología de cada estudio está en su página y en `estudio(...).metodologia`.

## Más datos

- Catálogo: <https://www.aptologia.com/estudios/catalogo>
- Hugging Face: <https://huggingface.co/aptologia>
- Kaggle: <https://www.kaggle.com/aptologia>
- Código: <https://github.com/elbroker/aptologia-py>

## Desarrollo

```bash
pip install -e ".[test]"
pytest                 # pruebas sin red
pytest -m network      # pruebas contra aptologia.com
```
