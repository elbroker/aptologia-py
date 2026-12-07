"""Cuántos salarios mínimos cuesta el alquiler mediano, por país."""
import pandas as pd

import aptologia

est = aptologia.estudios(tema="asequibilidad", paginas=40)
# estudios nacionales: slug 'asequibilidad-alquiler-salario-minimo-<pais>'
nacionales = est[est["slug"].str.match(r"^asequibilidad-alquiler-salario-minimo-[a-z]+$")]
print(len(nacionales), "estudios nacionales")
filas = []
for slug in nacionales["slug"].head(10):
    t = aptologia.datos(slug)
    if "salarios_minimos" in t.columns:
        filas.append(t.assign(estudio=slug))
if filas:
    print(pd.concat(filas).sort_values("salarios_minimos", ascending=False).head(10))
