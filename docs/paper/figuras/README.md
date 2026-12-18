# Figuras del paper (`docs/paper/main.tex`)

La arquitectura y las secuencias del artículo se dibujan en TikZ dentro de
`main.tex`. Esta carpeta ya no incluye PDF ni Mermaid citados por el paper.

Los archivos `puppeteer.json` y `.puppeteerrc.cjs` quedan solo si se vuelve a
exportar un diagrama Mermaid fuera del documento.

## Capturas de la aplicación web (Apéndice)

Tomadas desde la UI publicada (`http://146.190.151.125:8501`, cuenta
`demo@instituto.local`) e incluidas en el apéndice de `main.tex`.

El apéndice usa `\onecolumn` con dos capturas por fila (`minipage` +
`\captionof`, sin floats) para que quepan en ~1 hoja y el título del
apéndice no quede debajo de las figuras. Formato **PDF**. Fuentes PNG en
`figuras/raw/`.

| Archivo | Escena |
|---|---|
| `ui_login.pdf` | Login JWT |
| `ui_ingest.pdf` | Conocimiento: Chroma + documentos + subida |
| `ui_tutor.pdf` | Tutor anclado con fuentes (Historial \#21) |
| `ui_fuera_contexto.pdf` | Petición \#70 → Fuera Contexto (Renacimiento) |
| `ui_sql.pdf` | SQL Agent consulta \#21 (promedios por materia) |
