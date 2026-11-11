# Arquitectura C4

Modelo C4 del **Asistente IA para Educación** (API JWT + Streamlit + MySQL + orquestación multi-agente).

| Nivel | Documento | Pregunta que responde |
|-------|-----------|------------------------|
| 1 — Contexto | [01-contexto.md](01-contexto.md) | ¿Quién usa el sistema y con qué sistemas externos habla? |
| 2 — Contenedores | [02-contenedores.md](02-contenedores.md) | ¿Cuáles son las aplicaciones/servicios desplegables? |
| 3 — Componentes | [03-componentes.md](03-componentes.md) | ¿Cómo se organiza el interior de la API? |
| 4 — Código (vista) | [04-codigo.md](04-codigo.md) | ¿Qué módulos implementan el orquestador, el SQL Agent y el RAG? |

Documentación relacionada:

- [../arquitectura.md](../arquitectura.md) — directrices y stack (incluye §4.4 medios)
- [../implementacion.md](../implementacion.md) — arranque API + Streamlit + scripts de módulo
- [../diagramas-secuencia.md](../diagramas-secuencia.md) — flujos temporales (incl. PDF/vídeo y agentes)
- [../revision-implementacion-agentes.md](../revision-implementacion-agentes.md) — pipeline de revisión
- [../costo-computacional-embeddings-contabilidadFinaciera.md](../costo-computacional-embeddings-contabilidadFinaciera.md) — métricas de coste
- [../evaluacion-modulos-documentacion-usfq.md](../evaluacion-modulos-documentacion-usfq.md) — módulos Emprendimiento/Legal/Liderazgo (H200)
- [../paper/main.tex](../paper/main.tex) · [../paper/figuras/](../paper/figuras/) — paper + PNG de arquitectura/secuencias

Los diagramas usan sintaxis **Mermaid C4** (visibles en GitHub, GitLab, muchos visores Markdown y en Cursor).
PNG listos para LaTeX: `docs/paper/figuras/`.
