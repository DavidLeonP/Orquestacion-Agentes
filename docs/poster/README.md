# Póster simposio MMIA / MSDS

- **Tamaño de impresión:** 64 cm de ancho × 90 cm de alto (vertical).
- **Archivo:** [`poster_orquestacion_agentes.pptx`](poster_orquestacion_agentes.pptx)
- **Language:** English
- **Logos:** USFQ Graduate School + footer band from the official MMIA/MSDS template

## Regenerate

```bash
cd docs/poster
python3 -m venv .venv
.venv/bin/pip install python-pptx matplotlib pillow
.venv/bin/python render_diagrams.py   # architecture + sequences + dual results + cost
.venv/bin/python build_poster.py
```

Diagrams follow `docs/paper/main.tex`, `docs/arquitectura.md`, `docs/diagramas-secuencia.md`,
and `docs/pruebas-sql-agent-reflexion-aprendizaje.md` (Reflexion, guardrails, Chroma learning).
Impact metrics come from the evaluation / pipeline / cost docs (OpenAI and local H200 tracks).

## Exportar PDF para imprenta

Abrir el PPTX en PowerPoint o LibreOffice y exportar/imprimir a PDF con tamaño de página **64 × 90 cm** (o personalizado). No hay convertidor local en este entorno.
