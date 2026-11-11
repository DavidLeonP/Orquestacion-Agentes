"""Pruebas unitarias por módulo en ModulosDocumentacion (sin red / sin H200)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

from src.ingestion.extractors.pdf import inventariar_pdf

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "ModulosDocumentacion"


def _load_eval_script():
    import sys

    path = ROOT / "scripts" / "evaluar_modulos_documentacion_usfq.py"
    name = "evaluar_modulos_documentacion_usfq"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def modulos_con_pdf() -> list[Path]:
    if not DIR.exists():
        pytest.skip("ModulosDocumentacion no existe")
    out = []
    for d in sorted(DIR.iterdir()):
        if d.is_dir() and not d.name.startswith(".") and list(d.rglob("*.pdf")):
            out.append(d)
    return out


def test_carpetas_modulo_existen(modulos_con_pdf: list[Path]):
    nombres = {d.name for d in modulos_con_pdf}
    for esperado in ("Emprendimiento", "Legal"):
        assert esperado in nombres, f"Falta carpeta {esperado}"


def test_cada_modulo_tiene_al_menos_un_pdf(modulos_con_pdf: list[Path]):
    for d in modulos_con_pdf:
        pdfs = list(d.rglob("*.pdf"))
        assert pdfs, f"{d.name} sin PDF"


@pytest.mark.parametrize("slug", ["Emprendimiento", "Legal", "Finanzas"])
def test_inventario_pdf_tiene_texto(slug: str):
    carpeta = DIR / slug
    if not carpeta.exists():
        pytest.skip(f"sin {slug}")
    pdfs = list(carpeta.rglob("*.pdf"))
    assert pdfs
    inv = inventariar_pdf(pdfs[0])
    assert inv.pages and inv.pages > 10
    assert (inv.chars_extracted or 0) > 1000
    assert (inv.empty_pages or 0) < (inv.pages or 0)


def test_cuentas_por_modulo_son_unicas():
    """Contrato: un email docente distinto por carpeta de módulo."""
    script = _load_eval_script()
    mods = script.descubrir_modulos(solo=None, include_finanzas=True, include_root_pdf=False)
    emails = [m["email"] for m in mods]
    assert len(emails) == len(set(emails))
    by_slug = {m["slug"]: m["email"] for m in mods}
    assert by_slug["Emprendimiento"] == "emprendimiento@instituto.local"
    assert by_slug["Legal"] == "legal@instituto.local"
    assert by_slug["Finanzas"] == "finanzas@instituto.local"


def test_preguntas_grounded_definidas_por_modulo():
    script = _load_eval_script()
    for slug in ("Emprendimiento", "Legal", "Finanzas"):
        assert slug in script.PREGUNTAS
        assert len(script.PREGUNTAS[slug]) >= 2


def test_descubrir_omite_finanzas_por_defecto():
    script = _load_eval_script()
    mods = script.descubrir_modulos(solo=None, include_finanzas=False, include_root_pdf=False)
    assert all(m["slug"] != "Finanzas" for m in mods)
    slugs = {m["slug"] for m in mods}
    assert "Emprendimiento" in slugs
    assert "Legal" in slugs
