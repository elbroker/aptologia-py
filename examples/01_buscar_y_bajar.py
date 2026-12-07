"""Busca estudios de barrios de Medellín y baja uno como DataFrame."""
import aptologia

res = aptologia.estudios(pais="Colombia", ciudad="Medellín", tema="barrios", paginas=10, limite=5)
print(res[["title", "n", "url"]].to_string(index=False))

if len(res):
    e = aptologia.estudio(res.iloc[0]["slug"])
    print(e.titulo)
    print(e.datos.head())
    print(e.cita())
