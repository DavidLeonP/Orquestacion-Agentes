"""Cobertura documental / Guardrail de relevancia (sin red ni Chroma)."""

from __future__ import annotations

from src.rag import cobertura as cob
from src.rag import context as rag_context


class _RetrieverFake:
    def __init__(self, chunks, scored, *, sem=None):
        self.chunks = chunks
        self._scored = scored
        self._sem = sem if sem is not None else [(c["id"], s) for c, s in scored]

    def buscar_con_score(self, consulta, k=4):
        return self._scored[:k]

    def _ranking_semantico_scored(self, consulta, n):
        return self._sem[:n]


def test_sin_user_id_no_bloquea():
    assert cob.evaluar_cobertura("cualquier tema", ("apuntes",)).suficiente is True


def test_kb_vacia_insuficiente(monkeypatch):
    token = rag_context.set_rag_user_id(99)
    try:
        monkeypatch.setattr(
            cob, "obtener_retriever", lambda uid, indice: _RetrieverFake([], [])
        )
        r = cob.evaluar_cobertura("ley de Ohm", ("apuntes",))
        assert r.suficiente is False
        assert "vacía" in r.motivo
    finally:
        rag_context.reset_rag_user_id(token)


def test_tema_ajeno_baja_relevancia(monkeypatch):
    token = rag_context.set_rag_user_id(99)
    try:
        chunks = [
            {
                "id": "c1",
                "texto": "La ley de Ohm relaciona tensión, intensidad y resistencia.",
                "metadatos": {
                    "fuente": "electricidad.pdf",
                    "asignatura": "Tecnología",
                    "curso": "3º ESO",
                },
            }
        ]
        # Similitud semántica muy baja (tema renacimiento vs electricidad)
        monkeypatch.setattr(
            cob,
            "obtener_retriever",
            lambda uid, indice: _RetrieverFake(chunks, [(chunks[0], 0.05)]),
        )
        r = cob.evaluar_cobertura(
            "teoría de colores de los artistas del renacimiento",
            ("apuntes",),
            umbral=0.38,
        )
        assert r.suficiente is False
        assert r.asignatura == "Tecnología"
        assert "electricidad.pdf" in r.fuentes
    finally:
        rag_context.reset_rag_user_id(token)


def test_tema_alineado_suficiente(monkeypatch):
    token = rag_context.set_rag_user_id(99)
    try:
        chunks = [
            {
                "id": "c1",
                "texto": "Circuitos en serie y paralelo. Ley de Ohm V=I*R.",
                "metadatos": {
                    "fuente": "apuntes_ohm.pdf",
                    "asignatura": "Tecnología",
                    "curso": "3º ESO",
                    "tema": "electricidad",
                },
            }
        ]
        monkeypatch.setattr(
            cob,
            "obtener_retriever",
            lambda uid, indice: _RetrieverFake(chunks, [(chunks[0], 0.72)]),
        )
        r = cob.evaluar_cobertura("Genera un examen sobre la ley de Ohm", ("apuntes",))
        assert r.suficiente is True
        assert r.temas_sugeridos[:1] == ["electricidad"]
        assert "apuntes_ohm.pdf" in r.resumen_para_prompt
    finally:
        rag_context.reset_rag_user_id(token)


def test_mensaje_rechazo_no_inventa():
    r = cob.CoberturaKB(suficiente=False, motivo="score bajo")
    assert "No inventaré" in r.mensaje_rechazo() or "no invent" in r.mensaje_rechazo().lower()


def test_peticion_generica_no_pasa_por_palabras_comodin(monkeypatch):
    """Regresión: «resumen/importancia» no deben dar cobertura a un tema ajeno."""
    token = rag_context.set_rag_user_id(99)
    try:
        chunks = [
            {
                "id": "c1",
                "texto": (
                    "Resumen: la importancia de la ley de Ohm en circuitos. "
                    "Ejemplo de preguntas para el examen de electricidad."
                ),
                "metadatos": {"fuente": "apuntes_ohm.pdf", "tema": "electricidad"},
            }
        ]
        monkeypatch.setattr(
            cob,
            "obtener_retriever",
            # similitud media: típica de embeddings entre textos no relacionados
            lambda uid, indice: _RetrieverFake(chunks, [(chunks[0], 0.40)]),
        )
        r = cob.evaluar_cobertura(
            "Dame un resumen de Importancia del Giro de Negocio, 5 preguntas para el examen",
            ("apuntes",),
        )
        assert r.suficiente is False
    finally:
        rag_context.reset_rag_user_id(token)


def test_plural_y_tildes_siguen_dando_cobertura(monkeypatch):
    token = rag_context.set_rag_user_id(99)
    try:
        chunks = [
            {
                "id": "c1",
                "texto": "Circuito en serie y en paralelo: la corriente eléctrica.",
                "metadatos": {"fuente": "circuitos.pdf"},
            }
        ]
        monkeypatch.setattr(
            cob,
            "obtener_retriever",
            lambda uid, indice: _RetrieverFake(chunks, [(chunks[0], 0.30)]),
        )
        r = cob.evaluar_cobertura("Resume los circuitos eléctricos", ("apuntes",))
        assert r.suficiente is True
    finally:
        rag_context.reset_rag_user_id(token)


def test_metadatos_solo_de_fragmentos_relevantes(monkeypatch):
    """Regresión: otro índice con otra materia no impone su asignatura/curso/temas."""
    token = rag_context.set_rag_user_id(99)
    try:
        finanzas = {
            "id": "f1",
            "texto": "El giro de negocio define qué activos son productivos.",
            "metadatos": {"fuente": "clase_finanzas.mp4"},
        }
        electricidad = {
            "id": "e1",
            "texto": "Examen de electricidad: ley de Ohm y circuitos.",
            "metadatos": {
                "fuente": "examen_electricidad.txt",
                "asignatura": "Tecnología",
                "curso": "3º ESO",
                "tema": "electricidad",
            },
        }
        retrievers = {
            "apuntes": _RetrieverFake([finanzas], [(finanzas, 0.9)], sem=[]),
            "examenes": _RetrieverFake([electricidad], [(electricidad, 0.5)], sem=[("e1", 0.44)]),
        }
        monkeypatch.setattr(cob, "obtener_retriever", lambda uid, indice: retrievers[indice])
        r = cob.evaluar_cobertura("resumen del giro de negocio", ("apuntes", "examenes"))
        assert r.suficiente is True
        assert r.fuentes == ["clase_finanzas.mp4"]
        assert r.asignatura is None and r.curso is None
        assert "electricidad" not in " ".join(r.temas_sugeridos).lower()
        assert "Ohm" not in r.resumen_para_prompt
    finally:
        rag_context.reset_rag_user_id(token)
