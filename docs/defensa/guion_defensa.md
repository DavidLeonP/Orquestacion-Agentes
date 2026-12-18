# Guion de defensa (15 min)

Presentación: `Defensa_Orquestacion_Agentes.pdf` — **21 diapositivas principales** (≈ 15 min) + **12 de respaldo** (diapositivas 22–33) para preguntas. Colores y logo USFQ Posgrados.

Fuente editable: `build_presentacion.py` (genera `presentacion.html` y el PDF):

```bash
cd docs/defensa
python3 build_presentacion.py --pdf   # requiere Google Chrome
```

Ensaya con cronómetro: el total programado es **15:00**. Las preguntas van después y no cuentan en los 15 min.

| # | Bloque | Diapositiva | Tiempo | Qué decir |
|---|---|---|---|---|
| 1 | Portada | Título, autor, director | 0:20 | Presentarse y decir el tema en una frase. |
| 2 | — | Contenido de la presentación | 0:20 | Diez bloques; no leer la tabla. |
| 3 | 1 Introducción | El problema | 0:45 | Material disperso; un chatbot común inventa, envía todo afuera y cobra por uso. |
| 4 | 1 Introducción | Pregunta y propuesta | 0:50 | Pregunta de investigación; definir KB = base de conocimiento del docente. |
| 5 | 1 Introducción | Aportes | 0:25 | Cinco aportes, solo titulares. |
| 6 | 2 Marco teórico | Conceptos clave | 0:45 | LLM, agente, RAG, agente SQL, KB. |
| 7 | 3 Arquitectura | Arquitectura por capas | 0:55 | Acceso, orquestación, conocimiento y memoria, modelos y datos. |
| 8 | 3 Arquitectura | Orquestador LangGraph | 0:55 | Router → cobertura → agente → validación → aprobación del docente. |
| 9 | 3 Arquitectura | Guardrails | 0:45 | Se rechaza lo que no está en la KB (`fuera_contexto`). |
| 10 | 3 Arquitectura | RAG privado | 1:00 | Ingesta, búsqueda híbrida, aislamiento por cuenta. |
| 11 | 3 Arquitectura | Agente SQL | 1:00 | Solo lectura; cinco salvaguardas. |
| 12 | 4 Metodología | Fases y protocolo | 0:40 | F1–F5 y cuatro cuentas. |
| 13 | 5 Resultados | F1 Costo | 0:35 | ≈ 5,48 USD en nube; lo caro es transcribir audio. |
| 14 | 5 Resultados | F2 Modelos locales | 0:35 | GLM 0,983 vs qwen 0,645. |
| 15 | 5 Resultados | F3–F4 Nube y SQL | 0:45 | 16/16; promedios 7,141 / 7,0 / 7,153. |
| 16 | 5 Resultados | F5 Tres docentes en H200 | 1:10 | **Resultado principal**: 22/22, 991 fragmentos, 0 USD de API de embeddings. |
| 17 | 6 Demostración | Aplicación web | 0:45 | Demo corta o capturas. |
| 18 | 7 Discusión | Resultados y retos | 0:45 | Modelo débil y costo del video. |
| 19 | 8 Trabajos propuestos | Hoja de ruta | 0:40 | Corto, mediano y largo plazo; nada implementado aún. |
| 20 | 9 Conclusiones | Generales y recomendaciones | 1:00 | Responder la pregunta de investigación. |
| 21 | 10 Preguntas | ¿Preguntas? | — | Mapa para saltar al respaldo. |
| 22 | Respaldo | API REST y roles | — | |
| 23 | Respaldo | Agentes y herramientas | — | |
| 24 | Respaldo | Reflexion y memoria | — | |
| 25 | Respaldo | Registro de modelos y despliegue | — | |
| 26 | Respaldo | Qué demostró la campaña F5 | — | |
| 27 | Respaldo | Limitaciones | — | Mencionarlas si preguntan por el alcance. |
| 28–31 | Respaldo | Preguntas frecuentes 1/4 a 4/4 | — | |
| 32 | Respaldo | Glosario | — | |
| 33 | Respaldo | Referencias | — | |

## Notas
- Las diapositivas 22–27 antes estaban en el cuerpo; se movieron a respaldo para cumplir los 15 min.
- Se eliminaron: trabajo relacionado, «Propuesta 1», «Propuesta 2» y «Conclusiones por fase».
- Videos de demo `01_login … 05_sql`: aún no grabados (ver `README.md`).
