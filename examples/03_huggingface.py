"""Cargar un dataset de preguntas y respuestas de Aptología desde Hugging Face."""
import aptologia

print(aptologia.hf.listar(buscar="qa").head())
qa = aptologia.hf.cargar("qa-tablas-colombia", config="es", filas=5)
for _, r in qa.iterrows():
    print(r["question"], "->", r["answer"])
