# Asistente IA para Educación

Sistema multi-agente (Agentic AI) que asiste a docentes y alumnado, con
**RAG privado por usuario en MySQL**, **API REST JWT** y **UI Streamlit**.
Cuatro agentes (Curriculum, Exam Generator, Rubric, Tutor) coordinados por
LangGraph, con **Reflexion** en la generación de exámenes (juez híbrido: reglas en Python
+ Rubric Agent); LLM/embeddings vía **model registry** (OpenAI, vLLM USFQ u Ollama) e
índice vectorial **Chroma** embebido. Además,
un **SQL Agent** independiente (`src/sql_agent/`) permite a los docentes
consultar en lenguaje natural la base de datos académica del instituto
(matrícula, notas, asistencia), con validación AST de solo lectura.

Documentación:

- [docs/arquitectura.md](docs/arquitectura.md) — orquestación, RAG, Reflexion, Guardrails
- [docs/implementacion.md](docs/implementacion.md) — API JWT, Streamlit, Docker, VPS + diagramas
- [docs/diagramas-secuencia.md](docs/diagramas-secuencia.md) — auth, ingest, HITL, SQL, Guardrails
- [docs/c4/](docs/c4/) — modelo C4
- [docs/resultados-pipeline.md](docs/resultados-pipeline.md) — pipeline JWT E2E (última corrida)
- [docs/revision-implementacion-agentes.md](docs/revision-implementacion-agentes.md) — revisión agentes + fuera_contexto
- [docs/evaluacion-modulos-documentacion-usfq.md](docs/evaluacion-modulos-documentacion-usfq.md) — Emprendimiento/Legal/Liderazgo (H200)
- [docs/paper/main.tex](docs/paper/main.tex) — trabajo de titulación + [figuras](docs/paper/figuras/)
- [docs/README.md](docs/README.md) — índice de docs

## Estructura

```
data/                  Material de ejemplo / seed (main.py ingestar, seed_demo_kb)
  apuntes/  examenes/  rubricas/  curriculo/
src/
  api/                 API JWT (auth, knowledge, requests, sql-queries, HITL)
  llm/                 Model registry (OpenAI / vLLM / Ollama)
  ingestion/           Pipeline MySQL + índice Chroma, carga de data/
  rag/                 Retriever híbrido (BM25 + Chroma + RRF) + tools RAG
  agents/              Los 4 agentes especializados (create_agent) y schemas
  orchestrator/        Grafo supervisor + Reflexion, router por reglas, criterios de rúbrica
  evaluation/          Juez externo y métricas (scripts/evaluar.py, entrenar_reglas.py)
  sql_agent/           SQL Agent: consultas en lenguaje natural a la BD de negocio
  memory/              Memoria de largo plazo, memoria de casos y manual de reglas
eval/                  Conjuntos prueba / entrenamiento / reservado
app_streamlit/         UI Streamlit (cliente HTTP de la API)
docs/                  Arquitectura, implementación, C4, secuencias
main.py                CLI de demostración (legado)
ModulosDocumentacion/  Guías PDF por módulo (Emprendimiento, Legal, Liderazgo, Finanzas)
scripts/               init_db, seed_demo_kb, run_test_pipeline, remote.sh,
                       reindex_chroma, evaluar, entrenar_reglas,
                       evaluar_modulos_documentacion_usfq, smoke_vllm_usfq
```

## Puesta en marcha (recomendado)

```bash
python -m venv .venv
# Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env      # DATABASE_URL, JWT_SECRET, OPENAI_API_KEY o LLM_PROFILE
python scripts/init_db.py
# Registra primero el usuario demo (la API debe estar levantada, ver abajo) o
# créalo desde la UI; seed_demo_kb no lo crea para no pisar su contraseña:
#   POST /auth/register {"email":"demo@instituto.local","password":"demo1234","rol":"docente"}
python scripts/seed_demo_kb.py
```

```bash
# Terminal 1 — API JWT
uvicorn src.api.main:app --reload --port 8000

# Terminal 2 — UI
streamlit run app_streamlit/Home.py
```

Abre `http://localhost:8501`. Demo: `demo@instituto.local` / `demo1234`.

Swagger: `http://127.0.0.1:8000/docs` · Health: `GET /health`.

### Compose local (API + UI)

```bash
docker compose up -d --build
curl http://localhost:8000/health   # API JWT
open http://localhost:8501          # UI Streamlit
```

### Pipelines E2E (documentados)

```bash
python scripts/run_test_pipeline.py --write-doc       # JWT: ingest + tutor + Guardrails
python scripts/review_agents_pipeline.py --write-doc  # módulo indexado + agentes + fuera_contexto
python scripts/generar_sintetica_academica.py && python scripts/migrar_sintetica_academica.py
python scripts/run_sql_agent_pipeline.py --write-doc  # SQL Agent + KG esquema + top-10/paralelo
LLM_PROFILE=vllm_usfq python scripts/evaluar_modulos_documentacion_usfq.py
```

Salida en [docs/resultados-pipeline.md](docs/resultados-pipeline.md),
[docs/revision-implementacion-agentes.md](docs/revision-implementacion-agentes.md),
[docs/resultados-sql-agent-pipeline.md](docs/resultados-sql-agent-pipeline.md) y
[docs/evaluacion-modulos-documentacion-usfq.md](docs/evaluacion-modulos-documentacion-usfq.md).
BD sintética: [data/sintetica_academica/](data/sintetica_academica/).

Cuentas de módulos (password `modulo1234`):
`emprendimiento@instituto.local`, `legal@instituto.local`, `liderazgo@instituto.local`.

### Evaluación y aprendizaje

```bash
python scripts/reindex_chroma.py              # opcional: vectores MySQL -> Chroma
python scripts/evaluar.py --conjunto prueba   # juez externo sobre eval/prueba.jsonl
python scripts/entrenar_reglas.py             # manual de reglas del Exam Generator
python scripts/evaluar.py --conjunto reservado
python scripts/evaluar.py --calibrar          # juez interno vs. decisiones del docente
```

Detalle en [docs/arquitectura.md §5.3–5.5](docs/arquitectura.md).

### CLI legado (sin JWT)

Usa la misma KB MySQL que la API, con el usuario `LEGACY_API_USER_EMAIL`
(`demo@instituto.local` por defecto).

```bash
python main.py ingestar      # data/ -> KB MySQL del usuario (+ Chroma)
python main.py demo
python main.py docente "Genera un examen de 6 preguntas sobre electricidad para 3º ESO"
python main.py alumno "¿Qué es la ley de Ohm?" alumno-042
```

## UI Streamlit

Cliente HTTP de la API JWT (no embebe LangGraph ni RAG):

| Página | Función |
|--------|---------|
| Home | Login / registro; CTA al Asistente; aviso de aprobaciones pendientes |
| Conocimiento | Material con labels humanos, indexar, confirmar borrado |
| Asistente | Formulario + progreso por fases; approve inline si hay HITL |
| Historial | Filtros por estado; reanudar `running`; atajos accionables |
| Aprobaciones | Contador en menú; confirmar antes de aprobar/rechazar |
| Consultas SQL | Solo `docente`: pregunta en lenguaje natural a la BD de negocio |

Tras el login, el sidebar muestra el modelo activo (`GET /health`) y el menú.
Al generar un examen verás pasos y una barra de progreso; `waiting_approval` no es un cuelgue:
puedes decidir en el resultado o en **Aprobaciones**.

Variable: `STREAMLIT_API_BASE_URL` (local `http://127.0.0.1:8000`; en Docker/VPS la red
interna usa el nombre del contenedor API).

## Model registry (OpenAI / vLLM / Ollama)

Elige proveedor según recursos con `LLM_PROFILE` en `.env`:

| Perfil | Chat | Embeddings |
|--------|------|------------|
| `cloud_openai` | gpt-4o-mini | text-embedding-3-small |
| `vllm_usfq` | `qwen2.5:latest` (Ollama `:11434`, VPN) | `bge-m3:latest` (`:11434`, VPN) |
| `local_barato` | qwen2.5:3b (Ollama) | nomic-embed-text |
| `local_calidad` | qwen2.5:7b (Ollama) | nomic-embed-text |

```bash
# Switch: OpenAI pagado
LLM_PROFILE=cloud_openai

# Switch: vLLM USFQ (requiere VPN; solo HTTP)
LLM_PROFILE=vllm_usfq
LLM_MODEL=qwen2.5:latest
EMBEDDING_MODEL=bge-m3:latest
LLM_BASE_URL=http://172.28.230.10:11434/v1
EMBEDDING_BASE_URL=http://172.28.230.10:11434/v1
OPENAI_COMPAT_API_KEY=local
python scripts/smoke_vllm_usfq.py

# Local con Ollama
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
# En .env:
# LLM_PROFILE=local_calidad
# (comenta LLM_MODEL / EMBEDDING_MODEL si quieres que mande el perfil)

# Ver configuración activa
curl http://127.0.0.1:8000/health
```

Overrides: `LLM_PROVIDER`, `LLM_MODEL`, `LLM_BASE_URL`, `EMBEDDING_PROVIDER`,
`EMBEDDING_MODEL`, `EMBEDDING_BASE_URL`, `OPENAI_COMPAT_API_KEY`, `OLLAMA_BASE_URL`.
Los agentes y contratos Pydantic no cambian al cambiar de modelo.  
Embeddings de distintos modelos pueden coexistir: MySQL guarda cada vector con su modelo y Chroma usa una colección por modelo (`kb_<modelo>`), que el retriever rellena solo desde MySQL. Si cambias de embedding, reprocesa la KB para vectores del nuevo modelo (BM25 sigue disponible).

**Atención:** la API debe usar el **mismo** `LLM_PROFILE` / modelo de embedding con el que
se indexó. Ejemplo: módulos USFQ indexados con `bge-m3` → servir con `vllm_usfq`. Si la UI
muestra `cloud_openai` / `text-embedding-3-small`, la cobertura fallará (`sem=0`) aunque
haya chunks en MySQL. Comprueba con `curl http://127.0.0.1:8000/health`.

## Flujo de un examen

1. El router lo enruta por regla ("genera un examen…") o, si es ambiguo, con el LLM; carga
   los criterios de la rúbrica del docente y exámenes aprobados parecidos.
2. El Exam Generator consulta exámenes históricos, apuntes y rúbricas (bucle ReAct).
3. Validación híbrida: Python comprueba nº de preguntas, puntos, soluciones, fuentes
   citadas y criterios de la rúbrica (p. ej. pregunta de seguridad, % numérico); si pasan,
   el Rubric Agent valida el resto.
4. Si se rechaza, Reflexion escribe una lección y el examen se **repara** (se corrige el
   hueco) o se **regenera**, hasta `MAX_INTENTOS`.
5. El grafo se interrumpe y le muestra al docente el mejor intento (human-in-the-loop).
6. Si se aprueba, el examen pasa al histórico y a la memoria de casos (ciclo de mejora).

Toda respuesta cita las fuentes internas consultadas; los agentes no responden
"en general".

## SQL Agent (consultas de negocio en lenguaje natural)

Grafo LangGraph independiente (`src/sql_agent/`, no es un agente ReAct) que traduce
preguntas de un docente a SQL, las valida y las ejecuta contra una **BD de negocio**
distinta de la BD de metadatos de la app (`AGENT_DB_URI` en `.env`). Endpoint:
`POST /sql-queries` (async, igual patrón que `/requests`) · UI: página **Consultas SQL**.

Restringido a `rol == "docente"`. Capas de seguridad, ninguna depende del prompt:

1. **Validación AST** (`sql_validator.py`, `sqlglot`): solo `SELECT`, nunca DML/DDL
   (tampoco anidado en CTE), sin `schema.tabla`, tablas limitadas a las de la BD de negocio.
2. Sesión MySQL en `SET SESSION TRANSACTION READ ONLY` (segunda capa, independiente del validador).
3. Ejecutor "trust no one" (`executor.py`): revalida la consulta justo antes de tocar la BD.
4. **Gate de grounding** (`exigir_consulta` + tool explícita `ProponerConsultaSQL`): el
   grafo rechaza estructuralmente una respuesta final si antes no hubo al menos una
   consulta SQL ejecutada con éxito — evita que el LLM "responda" con un dato inventado.

```env
AGENT_DB_URI=mysql+pymysql://usuario_solo_lectura:pass@host:3306/bd_negocio
MAX_SQL_AGENT_ITERACIONES=10
```

Detalle: [docs/arquitectura.md](docs/arquitectura.md) §6.5.

## Despliegue y actualización (VPS)

Requisitos en tu Mac: [Docker Desktop](https://www.docker.com/products/docker-desktop/) en ejecución y `sshpass` (`brew install sshpass`).

Configura en `.env` las variables `SSH_HOST`, `SSH_USER`, `SSH_PASSWORD`, `DEPLOY_PATH`,
`API_BASE_URL` y `DOCKER_IMAGE` (ver `.env.example`).

`./scripts/remote.sh deploy` publica **dos contenedores** desde la misma imagen:

| Contenedor | Puerto | Rol |
|---|---|---|
| `asistente-ia-educacion` | `8000` | API JWT (`src.api.main:app`) |
| `asistente-ia-ui` | `8501` | UI Streamlit |

En el VPS, la UI apunta a la API por red Docker (`STREAMLIT_API_BASE_URL=http://asistente-ia-educacion:8000`).

| Comando | Qué hace |
|---|---|
| `./scripts/remote.sh deploy` | Build local → rsync → sube imagen → reinicia **API + UI** |
| `./scripts/remote.sh build` | Solo construye la imagen Docker en local |
| `./scripts/remote.sh push-image` | Transfiere la imagen ya construida al VPS |
| `./scripts/remote.sh rsync` | Sincroniza código y `data/` al servidor (sin imagen) |
| `./scripts/remote.sh restart` | Sube `.env` y recrea API (`:8000`) + UI (`:8501`) |
| `./scripts/remote.sh health` | Comprueba `GET /health` y HTTP de la UI en `:8501` |

Flujo habitual tras cambiar código:

```bash
./scripts/remote.sh deploy
./scripts/remote.sh health
```

Solo cambios de configuración (`.env`) o de scripts de arranque:

```bash
./scripts/remote.sh restart
```

URLs típicas en el VPS (sustituye el host):

- UI: `http://SSH_HOST:8501`
- API: `http://SSH_HOST:8000`
- Swagger: `http://SSH_HOST:8000/docs`
- Health: `GET http://SSH_HOST:8000/health`

Detalle técnico: [docs/implementacion.md](docs/implementacion.md) §§8–9.
