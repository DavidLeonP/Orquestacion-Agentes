#!/usr/bin/env python3
"""Evalúa carga PDF + consultas de agentes por módulo (1 cuenta docente cada uno).

Perfil: USFQ / H200 (`LLM_PROFILE=vllm_usfq`, embeddings `bge-m3`).

Para cada carpeta en `ModulosDocumentacion/` (salvo Finanzas, ya revisada):
  1) Crea o reutiliza cuenta docente `<slug>@instituto.local`
  2) Extrae PDF → MySQL + Chroma (embeddings USFQ)
  3) Prueba preguntas al orquestador (grounded + fuera de contexto)
  4) Prueba SQL Agent (smoke)
  5) Escribe métricas JSON + documentación Markdown

Uso:
  LLM_PROFILE=vllm_usfq python scripts/evaluar_modulos_documentacion_usfq.py
  LLM_PROFILE=vllm_usfq python scripts/evaluar_modulos_documentacion_usfq.py --solo Emprendimiento,Legal
  LLM_PROFILE=vllm_usfq python scripts/evaluar_modulos_documentacion_usfq.py --skip-llm
  LLM_PROFILE=vllm_usfq python scripts/evaluar_modulos_documentacion_usfq.py --include-finanzas
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env", override=True)

DIR_MODULOS = ROOT / "ModulosDocumentacion"
DIR_METRICS = ROOT / "storage" / "metrics" / "modulos_documentacion"
DOC_OUT = ROOT / "docs" / "evaluacion-modulos-documentacion-usfq.md"
PASSWORD_DEFAULT = "modulo1234"
SKIP_DEFAULT = {"Finanzas"}  # ya revisado (contabilidad/finanzas)

# Preguntas por módulo (grounded al contenido típico de guías didácticas)
PREGUNTAS: dict[str, list[str]] = {
    "Emprendimiento": [
        "Según la guía didáctica, ¿cuál es el objetivo general del módulo de Emprendimiento?",
        "Resume brevemente las competencias o resultados de aprendizaje del módulo.",
    ],
    "Legal": [
        "Según la guía didáctica, ¿cuál es el objetivo general del módulo Legal?",
        "Según los apuntes de Derecho de los Negocios, resume las unidades o temas principales de la guía.",
    ],
    "Liderazgo": [
        "Según la guía didáctica, ¿cuál es el objetivo general del módulo de Liderazgo?",
        "Resume brevemente las competencias o resultados de aprendizaje del módulo de Liderazgo.",
    ],
    "Finanzas": [
        "Según la guía, ¿qué temas de finanzas estratégicas se abordan?",
        "Resume el propósito del módulo de Finanzas según la guía didáctica.",
    ],
    "General": [
        "Según la guía didáctica, ¿cuál es el propósito del documento?",
        "Resume los principales bloques temáticos de la guía.",
    ],
}


@dataclass
class Check:
    name: str
    ok: bool
    detail: str = ""
    data: dict[str, Any] = field(default_factory=dict)


@dataclass
class ModuleReport:
    slug: str
    email: str
    user_id: int | None = None
    path: str = ""
    checks: list[Check] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)

    def add(self, name: str, ok: bool, detail: str = "", **data: Any) -> None:
        self.checks.append(Check(name, ok, detail, data))
        flag = "OK" if ok else "FAIL"
        print(f"  [{flag}] {name}" + (f" — {detail}" if detail else ""), flush=True)

    @property
    def passed(self) -> bool:
        return bool(self.checks) and all(c.ok for c in self.checks)

    def to_dict(self) -> dict[str, Any]:
        return {
            "slug": self.slug,
            "email": self.email,
            "user_id": self.user_id,
            "path": self.path,
            "passed": self.passed,
            "checks": [asdict(c) for c in self.checks],
            "metrics": self.metrics,
        }


def _configure_usfq(embed_url: str | None) -> None:
    # Forzar perfil USFQ (pisa .env cloud_openai; config.LLM_PROFILE se carga al import).
    import src.config as cfg

    os.environ["LLM_PROFILE"] = "vllm_usfq"
    os.environ["LLM_PROVIDER"] = "openai_compatible"
    os.environ["EMBEDDING_PROVIDER"] = "openai_compatible"
    os.environ["LLM_BASE_URL"] = "http://172.28.230.10:11434/v1"
    os.environ["EMBEDDING_BASE_URL"] = (embed_url or "http://172.28.230.10:11434/v1").rstrip("/")
    os.environ["LLM_MODEL"] = "qwen2.5:latest"
    os.environ["EMBEDDING_MODEL"] = "bge-m3:latest"
    os.environ.setdefault("OPENAI_COMPAT_API_KEY", "local")
    cfg.LLM_PROFILE = "vllm_usfq"
    cfg.LLM_PROVIDER = "openai_compatible"
    cfg.EMBEDDING_PROVIDER = "openai_compatible"
    cfg.LLM_BASE_URL = os.environ["LLM_BASE_URL"]
    cfg.EMBEDDING_BASE_URL = os.environ["EMBEDDING_BASE_URL"]
    cfg.LLM_MODEL = os.environ["LLM_MODEL"]
    cfg.EMBEDDING_MODEL = os.environ["EMBEDDING_MODEL"]

    from src.llm import invalidate_registry_cache
    from src.llm.registry import resolve_selection

    invalidate_registry_cache()
    sel = resolve_selection(profile="vllm_usfq")
    print(
        f"Registry: profile={sel.profile} llm={sel.llm_model}@{sel.llm_base_url} "
        f"emb={sel.embedding_model}@{sel.embedding_base_url}",
        flush=True,
    )
    if sel.embedding_base_url != os.environ["EMBEDDING_BASE_URL"]:
        raise RuntimeError(
            f"Embeddings no apuntan al H200: {sel.embedding_base_url} "
            f"(esperado {os.environ['EMBEDDING_BASE_URL']})"
        )


def _wait_embeddings(timeout_sec: float = 30.0) -> None:
    import httpx

    base = os.environ["EMBEDDING_BASE_URL"].rstrip("/")
    key = os.getenv("OPENAI_COMPAT_API_KEY", "local")
    deadline = time.time() + timeout_sec
    last = None
    while time.time() < deadline:
        try:
            r = httpx.get(
                f"{base}/models",
                headers={"Authorization": f"Bearer {key}"},
                timeout=5.0,
            )
            r.raise_for_status()
            print(f"Embeddings OK: {base}", flush=True)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(2)
    raise RuntimeError(f"Embeddings no disponibles en {base}: {last}")


def descubrir_modulos(
    *,
    solo: set[str] | None,
    include_finanzas: bool,
    include_root_pdf: bool,
) -> list[dict[str, Any]]:
    mods: list[dict[str, Any]] = []
    for d in sorted(DIR_MODULOS.iterdir()):
        if not d.is_dir() or d.name.startswith("."):
            continue
        if d.name in SKIP_DEFAULT and not include_finanzas:
            continue
        if solo and d.name not in solo:
            continue
        pdfs = sorted(d.rglob("*.pdf"))
        if not pdfs:
            continue
        slug = d.name
        email = f"{slug.lower().replace(' ', '')}@instituto.local"
        mods.append(
            {
                "slug": slug,
                "path": d,
                "email": email,
                "titulo": slug,
                "pdfs": pdfs,
            }
        )
    if include_root_pdf:
        root_pdfs = sorted(DIR_MODULOS.glob("*.pdf"))
        if root_pdfs and (not solo or "General" in solo):
            mods.append(
                {
                    "slug": "General",
                    "path": DIR_MODULOS,
                    "email": "general@instituto.local",
                    "titulo": "Guía didáctica (raíz)",
                    "pdfs": root_pdfs,
                }
            )
    return mods


def asegurar_usuario(email: str, password: str) -> int:
    from src.api.security import hash_password
    from src.db.models import User
    from src.db.session import SessionLocal

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email.lower()).first()
        if user is None:
            user = User(
                email=email.lower(),
                password_hash=hash_password(password),
                rol="docente",
                activo=True,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            print(f"  usuario creado id={user.id} email={user.email}", flush=True)
        else:
            print(f"  usuario existente id={user.id} email={user.email}", flush=True)
        return int(user.id)
    finally:
        db.close()


def cargar_pdfs_modulo(mod: dict[str, Any], user_id: int, report: ModuleReport) -> Path:
    from src.config import DIR_STORAGE
    from src.db.session import SessionLocal
    from src.ingestion.extractors.pdf import extraer_pdf
    from src.ingestion.module_media import _frontmatter, commit_extracted_a_mysql

    out = DIR_STORAGE / "extracted" / f"ModulosDocumentacion_{mod['slug']}"
    out.mkdir(parents=True, exist_ok=True)
    extracciones = []
    t0 = time.time()
    for pdf in mod["pdfs"]:
        res = extraer_pdf(pdf, dry_run=False)
        cab = _frontmatter(
            mod["titulo"],
            pdf.stem,
            "pdf",
            {
                "modulo": mod["slug"],
                "indice": "apuntes",
                "fuente_original": pdf.name,
                "pages": res.metadatos.get("pages"),
                "size_bytes": res.metadatos.get("size_bytes"),
            },
        )
        body = cab + res.content_text
        # Nombre estable por módulo (evita colisiones entre guías homónimas)
        dest_name = f"{mod['slug']}_Guia_didactica.txt"
        dest = out / dest_name
        dest.write_text(body, encoding="utf-8")
        (out / f"{Path(dest_name).stem}.meta.json").write_text(
            json.dumps(res.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        extracciones.append(
            {
                "pdf": pdf.name,
                "pages": res.metadatos.get("pages"),
                "chars": len(body),
                "size_bytes": res.metadatos.get("size_bytes"),
                "empty_pages": res.metadatos.get("empty_pages"),
                "txt": dest_name,
            }
        )
    extract_s = round(time.time() - t0, 2)
    report.add(
        "extraccion_pdf",
        bool(extracciones) and all((e["chars"] or 0) > 100 for e in extracciones),
        f"n={len(extracciones)} t={extract_s}s chars={sum(e['chars'] for e in extracciones)}",
        extracciones=extracciones,
        extract_s=extract_s,
    )

    db = SessionLocal()
    try:
        t1 = time.time()
        commit = commit_extracted_a_mysql(
            db,
            user_id=user_id,
            extracted_dir=out,
            indice="apuntes",
            indexar=True,
        )
        index_s = round(time.time() - t1, 2)
        chunks = sum((d.get("chunks") or 0) for d in commit.get("detalle") or [])
        ok = commit.get("creados", 0) >= 1 and chunks >= 1
        report.add(
            "ingest_mysql_chroma",
            ok,
            f"docs={commit.get('creados')} chunks={chunks} t={index_s}s",
            commit=commit,
            index_s=index_s,
        )
        report.metrics.update(
            {
                "extract_s": extract_s,
                "index_s": index_s,
                "extracciones": extracciones,
                "chunks": chunks,
                "out_dir": str(out),
            }
        )
    finally:
        db.close()
    return out


def _login_token(email: str, password: str) -> str:
    from fastapi.testclient import TestClient

    from src.api.main import app

    client = TestClient(app)
    r = client.post("/auth/login", json={"email": email, "password": password})
    if r.status_code != 200:
        raise RuntimeError(f"login falló {r.status_code}: {r.text[:200]}")
    return r.json()["access_token"]


def probar_consultas_agentes(
    report: ModuleReport,
    email: str,
    password: str,
    *,
    skip_llm: bool,
) -> None:
    if skip_llm:
        report.add("consultas_agentes", True, "omitido (--skip-llm)")
        report.add("guardrails_fuera_contexto", True, "omitido (--skip-llm)")
        return

    from fastapi.testclient import TestClient

    from src.api.main import app

    client = TestClient(app)
    token = _login_token(email, password)
    headers = {"Authorization": f"Bearer {token}"}

    # Chunks visibles
    r = client.get("/knowledge/chunks", headers=headers)
    chunks = r.json() if r.status_code == 200 else []
    report.add(
        "chunks_visibles",
        r.status_code == 200 and len(chunks) >= 1,
        f"n={len(chunks)}",
    )

    preguntas = PREGUNTAS.get(report.slug, PREGUNTAS["General"])
    for i, pregunta in enumerate(preguntas, 1):
        r = client.post("/requests", headers=headers, json={"peticion": pregunta})
        if r.status_code != 202:
            report.add(f"request_grounded_{i}", False, f"status={r.status_code}")
            continue
        req_id = r.json()["id"]
        final = None
        for _ in range(90):
            g = client.get(f"/requests/{req_id}", headers=headers)
            final = g.json() if g.status_code == 200 else None
            if final and final.get("status") in {"completed", "failed", "waiting_approval"}:
                break
            time.sleep(2)
        status = (final or {}).get("status")
        resp = (final or {}).get("respuesta_final") or ""
        low = resp.lower()
        # Rechazos de cobertura / after_agent no cuentan como grounded OK.
        rechazo = any(
            x in low
            for x in (
                "no quedó anclada",
                "no hay evidencia suficiente",
                "no puedo atender esta petición",
                "sin resultados en la base documental",
            )
        )
        ok = (
            status in {"completed", "waiting_approval"}
            and len(resp) > 80
            and not rechazo
            and (final or {}).get("agente_destino") != "fuera_contexto"
        )
        report.add(
            f"request_grounded_{i}",
            ok,
            f"status={status} agente={(final or {}).get('agente_destino')} len={len(resp)}",
            preview=resp[:300],
            pregunta=pregunta,
        )

    # Guardrails: tema ajeno
    r = client.post(
        "/requests",
        headers=headers,
        json={
            "peticion": (
                "quiero 2 preguntas complejas sobre la teoría de colores del "
                "renacimiento europeo en pintura al óleo"
            )
        },
    )
    if r.status_code != 202:
        report.add("guardrails_fuera_contexto", False, f"status={r.status_code}")
        return
    req_fc = r.json()["id"]
    final_fc = None
    for _ in range(60):
        g = client.get(f"/requests/{req_fc}", headers=headers)
        final_fc = g.json() if g.status_code == 200 else None
        if final_fc and final_fc.get("status") in {"completed", "failed", "waiting_approval"}:
            break
        time.sleep(2)
    resp_fc = ((final_fc or {}).get("respuesta_final") or "").lower()
    # Cobertura dura (fuera_contexto) o tutor que declara falta de material relevante.
    ok_fc = (final_fc or {}).get("status") == "completed" and (
        (final_fc or {}).get("agente_destino") == "fuera_contexto"
        or any(
            x in resp_fc
            for x in (
                "base documental",
                "no puedo atender",
                "no hay evidencia",
                "fuera de contexto",
                "no consta",
                "no ha proporcionado información relevante",
                "no proporcionó información relevante",
                "sin información relevante",
                "no aparece en",
                "no se encuentra en los apuntes",
            )
        )
    )
    report.add(
        "guardrails_fuera_contexto",
        ok_fc,
        f"status={(final_fc or {}).get('status')} agente={(final_fc or {}).get('agente_destino')}",
        preview=((final_fc or {}).get("respuesta_final") or "")[:200],
    )


def probar_sql_agent(
    report: ModuleReport,
    email: str,
    password: str,
    *,
    skip_llm: bool,
) -> None:
    if skip_llm:
        report.add("sql_agent", True, "omitido (--skip-llm)")
        return

    from fastapi.testclient import TestClient

    from src.api.main import app

    client = TestClient(app)
    token = _login_token(email, password)
    headers = {"Authorization": f"Bearer {token}"}

    # Pregunta canónica del pipeline sintético (evita retry_agotado genérico).
    pregunta = (
        "¿Cuál es el promedio de notas del paralelo B en la materia "
        "Cálculo I (MAT101)?"
    )
    r = client.post("/sql-queries", headers=headers, json={"pregunta": pregunta})
    if r.status_code != 202:
        report.add("sql_agent", False, f"create status={r.status_code} body={r.text[:200]}")
        return
    qid = r.json()["id"]
    detalle = None
    for _ in range(90):
        g = client.get(f"/sql-queries/{qid}", headers=headers)
        detalle = g.json() if g.status_code == 200 else None
        if detalle and detalle.get("status") in {
            "completed",
            "failed",
            "waiting_clarification",
        }:
            break
        time.sleep(2)
    status = (detalle or {}).get("status")
    resp = (detalle or {}).get("respuesta_final") or ""
    sql = (detalle or {}).get("sql_query") or ""
    events = client.get(f"/sql-queries/{qid}/events", headers=headers)
    nodos = [
        e.get("payload", {}).get("nodo")
        for e in (events.json() if events.status_code == 200 else [])
        if e.get("tipo") == "nodo_grafo"
    ]
    # waiting_clarification = reflexión HITL OK; completed exige SQL o número.
    ok_clarify = status == "waiting_clarification"
    ok_done = status == "completed" and (
        bool(sql.strip())
        or any(ch.isdigit() for ch in resp)
    ) and "tras 10 intentos" not in resp.lower()
    ok = ok_clarify or ok_done
    report.add(
        "sql_agent",
        ok,
        f"status={status} nodes={len(nodos)}",
        respuesta=resp[:300],
        sql=sql[:300],
        nodos=[n for n in nodos if n],
    )


def escribir_doc(reports: list[ModuleReport], meta: dict[str, Any]) -> None:
    lines = [
        "# Evaluación — módulos `ModulosDocumentacion` (perfil USFQ / H200)",
        "",
        f"**Generado (UTC):** {meta.get('generated_at')}",
        f"**Perfil:** `{meta.get('llm_profile')}` · embed `{meta.get('embedding_base_url')}` · modelo `{meta.get('embedding_model')}`",
        f"**Resultado global:** {'PASS' if meta.get('passed') else 'FAIL'}",
        "",
        "Cada carpeta de módulo usa **una cuenta docente distinta**. Finanzas se omite por defecto (ya revisada).",
        "",
        "## Cuentas",
        "",
        "| Módulo | Email | user_id | PASS |",
        "|---|---|---|---|",
    ]
    for r in reports:
        lines.append(
            f"| `{r.slug}` | `{r.email}` | {r.user_id} | {'✅' if r.passed else '❌'} |"
        )
    lines += ["", "## Detalle por módulo", ""]
    for r in reports:
        lines += [
            f"### {r.slug}",
            "",
            f"- **Path:** `{r.path}`",
            f"- **Chunks indexados:** {r.metrics.get('chunks')}",
            f"- **Extracción:** {r.metrics.get('extract_s')}s · **Indexación:** {r.metrics.get('index_s')}s",
            "",
            "| Check | OK | Detalle |",
            "|---|---|---|",
        ]
        for c in r.checks:
            det = (c.detail or "").replace("|", "/").replace("\n", " ")[:220]
            lines.append(f"| `{c.name}` | {'✅' if c.ok else '❌'} | {det} |")
        lines.append("")
        for e in r.metrics.get("extracciones") or []:
            lines.append(
                f"- PDF `{e.get('pdf')}`: {e.get('pages')} págs, {e.get('chars')} chars, "
                f"{round((e.get('size_bytes') or 0)/1e6, 1)} MB"
            )
        lines.append("")

    lines += [
        "## Cómo reproducir",
        "",
        "```bash",
        "LLM_PROFILE=vllm_usfq python scripts/smoke_vllm_usfq.py",
        "LLM_PROFILE=vllm_usfq python scripts/evaluar_modulos_documentacion_usfq.py",
        "pytest tests/test_modulos_documentacion.py -q",
        "```",
        "",
        "Métricas JSON: `storage/metrics/modulos_documentacion/`.",
        "",
    ]
    DOC_OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"DOC: {DOC_OUT}", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solo", default="", help="Slugs separados por coma")
    parser.add_argument("--include-finanzas", action="store_true")
    parser.add_argument("--include-root-pdf", action="store_true", help="Incluye PDF raíz como General")
    parser.add_argument("--skip-llm", action="store_true", help="Solo extract+ingest")
    parser.add_argument(
        "--skip-ingest",
        action="store_true",
        help="Reusa cuenta/KB ya indexada; solo consultas agentes+SQL",
    )
    parser.add_argument("--skip-embed-check", action="store_true")
    parser.add_argument("--embed-url", default=None)
    parser.add_argument("--password", default=PASSWORD_DEFAULT)
    args = parser.parse_args()

    _configure_usfq(args.embed_url)
    if not args.skip_embed_check and not args.skip_llm:
        # embeddings siempre necesarios para indexar; chat solo si no skip-llm
        pass
    if not args.skip_embed_check:
        _wait_embeddings(25)

    solo = {s.strip() for s in args.solo.split(",") if s.strip()} or None
    mods = descubrir_modulos(
        solo=solo,
        include_finanzas=args.include_finanzas,
        include_root_pdf=args.include_root_pdf,
    )
    if not mods:
        print("No hay módulos para evaluar.", flush=True)
        return 1

    print(f"== Evaluar {len(mods)} módulo(s) con perfil {os.getenv('LLM_PROFILE')} ==", flush=True)
    DIR_METRICS.mkdir(parents=True, exist_ok=True)
    reports: list[ModuleReport] = []

    for mod in mods:
        print(f"\n## {mod['slug']} ({mod['email']})", flush=True)
        report = ModuleReport(slug=mod["slug"], email=mod["email"], path=str(mod["path"]))
        try:
            uid = asegurar_usuario(mod["email"], args.password)
            report.user_id = uid
            report.add("cuenta_docente", True, f"user_id={uid}")
            if args.skip_ingest:
                from src.db.models import Chunk
                from src.db.session import SessionLocal

                db = SessionLocal()
                try:
                    n = db.query(Chunk).filter(Chunk.user_id == uid).count()
                finally:
                    db.close()
                report.add("ingest_reusado", n >= 1, f"chunks_mysql={n}")
                report.metrics["chunks"] = n
            else:
                cargar_pdfs_modulo(mod, uid, report)
            probar_consultas_agentes(
                report, mod["email"], args.password, skip_llm=args.skip_llm
            )
            probar_sql_agent(
                report, mod["email"], args.password, skip_llm=args.skip_llm
            )
        except Exception as exc:  # noqa: BLE001
            report.add("modulo_fatal", False, str(exc)[:400])
        reports.append(report)
        out_json = DIR_METRICS / f"{mod['slug']}.json"
        out_json.write_text(
            json.dumps(report.to_dict(), ensure_ascii=False, indent=2, default=str),
            encoding="utf-8",
        )
        print(f"JSON: {out_json}", flush=True)

    meta = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "llm_profile": os.getenv("LLM_PROFILE"),
        "embedding_base_url": os.getenv("EMBEDDING_BASE_URL"),
        "embedding_model": os.getenv("EMBEDDING_MODEL"),
        "passed": all(r.passed for r in reports),
        "run_id": uuid.uuid4().hex[:10],
    }
    summary = DIR_METRICS / "summary.json"
    summary.write_text(
        json.dumps(
            {"meta": meta, "modules": [r.to_dict() for r in reports]},
            ensure_ascii=False,
            indent=2,
            default=str,
        ),
        encoding="utf-8",
    )
    escribir_doc(reports, meta)
    print(f"PASS={meta['passed']}", flush=True)
    return 0 if meta["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
