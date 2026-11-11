# Evaluación — módulos `ModulosDocumentacion` (perfil USFQ / H200)

**Perfil:** `vllm_usfq` · LLM `qwen2.5:latest` · embed `bge-m3:latest@http://172.28.230.10:11434/v1`  
**Resultado global (última campaña):** PASS  
**Script:** `scripts/evaluar_modulos_documentacion_usfq.py`  
**Tests:** `tests/test_modulos_documentacion.py` (8 passed)  
**Métricas JSON:** `storage/metrics/modulos_documentacion/`

Cada carpeta bajo `ModulosDocumentacion/` usa **una cuenta docente distinta**. Finanzas se omite por defecto (ya revisada con vídeo + PDF).

## Cuentas

| Módulo | Email | user_id | Password | PASS |
|---|---|---|---|---|
| Emprendimiento | `emprendimiento@instituto.local` | 81 | `modulo1234` | ✅ |
| Legal | `legal@instituto.local` | 82 | `modulo1234` | ✅ |
| Liderazgo | `liderazgo@instituto.local` | 83 | `modulo1234` | ✅ |

## Carga PDF → MySQL + Chroma (`kb_bge-m3_latest`)

| Módulo | Págs | Chars | Extracción | Indexación | Chunks | document_id |
|---|---|---|---|---|---|---|
| Emprendimiento | 161 | 203416 | ~4.7 s | ~185 s | 242 | 46 |
| Legal | 262 | 246571 | ~6.9 s | ~227 s | 291 | 47 |
| Liderazgo | 338 | 384984 | 13.4 s | ~145 s | 458 | 48 |
| **Total** | **761** | **~835k** | — | **~557 s (~0,15 h-GPU)** | **991** | — |

Coste API de embeddings en local: **0 USD**. Equivalencia cloud solo embeddings (`text-embedding-3-small`, ~209k tokens): **≈0,004 USD**.

## Checks por módulo

Para cada cuenta el script valida:

1. `cuenta_docente` — alta o reuso de usuario  
2. `extraccion_pdf` — pypdf → texto + frontmatter  
3. `ingest_mysql_chroma` — chunks MySQL + vectores Chroma del modelo activo  
4. `chunks_visibles` — `GET /knowledge/chunks`  
5. `request_grounded_1/2` — Tutor grounded (no mensaje de rechazo)  
6. `guardrails_fuera_contexto` — tema ajeno (teoría de colores) rechazado o declarado sin evidencia  
7. `sql_agent` — promedio paralelo B / MAT101 ≈ 7,0 (BD sintética)

Última agregación consultas: **22/22 OK (100 %)**.

## Cómo reproducir

```bash
# Smoke H200 (VPN)
LLM_PROFILE=vllm_usfq python scripts/smoke_vllm_usfq.py

# Evaluación completa (omite Finanzas)
LLM_PROFILE=vllm_usfq python scripts/evaluar_modulos_documentacion_usfq.py

# Un módulo / revalidar solo agentes+SQL sin reindexar
LLM_PROFILE=vllm_usfq python scripts/evaluar_modulos_documentacion_usfq.py --solo Liderazgo
LLM_PROFILE=vllm_usfq python scripts/evaluar_modulos_documentacion_usfq.py --skip-ingest

pytest tests/test_modulos_documentacion.py -q
```

## Arranque local alineado a la KB indexada

La colección Chroma es **por modelo** (`kb_bge-m3_latest` vs `kb_text-embedding-3-small`).
Si la API corre con `cloud_openai` tras indexar con `bge-m3`, la cobertura da `sem=0.00`
y el Tutor responde `fuera_contexto` aunque MySQL tenga chunks.

```bash
# .env debe tener LLM_PROFILE=vllm_usfq (+ URLs H200)
# Detener Docker si ocupa :8000/:8501
docker stop asistente-ia-educacion asistente-ia-ui

uvicorn src.api.main:app --reload --port 8000
STREAMLIT_API_BASE_URL=http://127.0.0.1:8000 streamlit run app_streamlit/Home.py

curl http://127.0.0.1:8000/health   # profile=vllm_usfq, embedding_model=bge-m3:latest
```

Re-sincronizar vectores sin re-embeber (desde MySQL → Chroma del modelo activo):

```bash
python scripts/reindex_chroma.py
# o forzar sync en evaluación / scripts ad-hoc con kb_vectores.sincronizar(..., forzar=True)
```

## Ajustes de implementación validados en esta campaña

| Área | Cambio | Motivo |
|---|---|---|
| Registry | Forzar `vllm_usfq` en el script de eval (pisa `.env` cloud) | Evitar 404 `bge-m3` contra OpenAI |
| Tutor | Solo tool `buscar_apuntes`; no envolver docentes como alumno anónimo | qwen prefería `buscar_curriculo` vacío |
| SQL Agent | `tool_choice=required` con **una** tool por turno; sanitizar fences; fallback si el corrector inventa `clientes`/`usuarios` | Ollama/qwen fallaba tool-calling con ambas tools |
| UI/API local | Perfil debe coincidir con la colección Chroma indexada | Desajuste cloud vs H200 → sem=0 |

## Paper / figuras

El trabajo de titulación incorpora estos resultados y diagramas en
[paper/main.tex](paper/main.tex) · figuras en [paper/figuras/](paper/figuras/).
