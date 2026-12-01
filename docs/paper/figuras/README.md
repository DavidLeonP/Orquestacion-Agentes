# Figuras del paper (`docs/paper/main.tex`)

PNG renderizados desde Mermaid (fuente canónica alineada con
`docs/arquitectura.md` y `docs/diagramas-secuencia.md`).

| Archivo | Contenido | Figura LaTeX |
|---|---|---|
| `01-arquitectura-sistema.png` | Arquitectura sistema | `fig:arquitectura` |
| `02-rag-hibrido.png` | Retriever BM25+Chroma+RRF | `fig:rag` |
| `03-reflexion-examen.png` | Ciclo Reflexion + HITL | `fig:reflexion` |
| `04-secuencia-ingest.png` | Secuencia ingestión KB | `fig:seq-ingest` |
| `05-secuencia-tutor.png` | Secuencia tutoría ReAct | `fig:seq-tutor` |
| `06-secuencia-examen-hitl.png` | Secuencia examen HITL | `fig:seq-examen` |
| `07-secuencia-sql.png` | Secuencia SQL Agent | `fig:seq-sql` (anexo) |
| `08-volumen-kb-modulos.png` | Páginas/chunks por cuenta | `fig:volumen` |
| `09-tiempos-ingest-modulos.png` | Tiempos extracción/indexación | `fig:tiempos` |
| `10-checks-ok-modulos.png` | Checks OK por módulo | `fig:checks` |
| `11-coste-openai-vs-usfq.png` | Coste OpenAI vs USFQ | `fig:coste` |
| `12-matriz-checks-cuentas.png` | Matriz PASS por cuenta | `fig:matriz` |

Las figuras 08–12 se generan desde métricas de `storage/metrics/modulos_documentacion/`
y la estimación de coste Finanzas (no son Mermaid).

## Regenerar

```bash
cd docs/paper/figuras
# requiere Chrome local (macOS):
#   /Applications/Google Chrome.app/Contents/MacOS/Google Chrome
npx --yes @mermaid-js/mermaid-cli@11.4.0 \
  -i 01-arquitectura-sistema.mmd -o 01-arquitectura-sistema.png \
  -b white -s 2 -p puppeteer.json
# repetir por cada .mmd
```
