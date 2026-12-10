#!/usr/bin/env python3
"""Export symposium poster to vector PDF (64×90 cm). Optional sharp PNG via --png."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from PIL import Image as PILImage

PILImage.MAX_IMAGE_PIXELS = None

from reportlab.lib.colors import HexColor, white
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
PDF = ROOT / "poster_orquestacion_agentes.pdf"
PNG = ROOT / "poster_orquestacion_agentes_print.png"
HIRES = ROOT / "poster_orquestacion_agentes_hires.png"
LOGO = ASSETS / "logo_usfq_posgrados.png"

W, H = 64 * cm, 90 * cm
USFQ = HexColor("#B41E1E")
DARK = HexColor("#1A1A1A")
GRAY = HexColor("#4A4A4A")
MUTED = HexColor("#5A5A5A")
LIGHT = HexColor("#F2F2F2")
SOFT = HexColor("#D8D8D8")
OBJ_BG = HexColor("#F8EBEB")
OK = HexColor("#1F6B3A")
BLUE = HexColor("#1E4A7A")
ORANGE = HexColor("#A84B1A")
ACCENT = HexColor("#2C2C2C")

BAR_H = 1.05  # cm
BODY_PAD = 0.42  # clear gap under red bar so glyphs never collide

for name, path in [
    ("Arial", "/System/Library/Fonts/Supplemental/Arial.ttf"),
    ("Arial-Bold", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
]:
    if Path(path).exists():
        pdfmetrics.registerFont(TTFont(name, path))


def y_from_top(top_cm: float) -> float:
    return H - top_cm * cm


def draw_bar(c: canvas.Canvas, left, top_cm, width, title, height=BAR_H) -> float:
    """Draw section bar. Returns top_cm of the first safe content line below the bar."""
    c.setFillColor(USFQ)
    c.rect(left, y_from_top(top_cm + height), width, height * cm, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("Arial-Bold", 17)
    # Vertically center title inside the bar
    c.drawString(left + 0.35 * cm, y_from_top(top_cm + height) + height * cm * 0.32, title)
    return top_cm + height + BODY_PAD


def wrap_text(c, text, font, size, max_w):
    c.setFont(font, size)
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if c.stringWidth(trial, font, size) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_paragraphs(c, left, top_cm, width, paras, *, size=11, leading=15, color=DARK, bold=False, gap=8):
    """Top-aligned paragraphs. Glyph tops stay at/below top_cm (no climb into bars)."""
    y = y_from_top(top_cm)
    for text, *opts in paras:
        sz = opts[0] if opts else size
        is_bold = opts[1] if len(opts) > 1 else bold
        col = opts[2] if len(opts) > 2 else color
        f = "Arial-Bold" if is_bold else "Arial"
        c.setFillColor(col)
        for line in wrap_text(c, text, f, sz, width):
            c.setFont(f, sz)
            # baseline below top so ascent (~0.8·sz) stays under top_cm
            c.drawString(left, y - sz * 0.82, line)
            y -= leading * (sz / 11.0)
        y -= gap
    return (H - y) / cm


def fit_image(path: Path, max_w, max_h):
    im = PILImage.open(path)
    iw, ih = im.size
    ar = iw / ih
    box_ar = max_w / max_h
    if ar >= box_ar:
        return max_w, max_w / ar
    return max_h * ar, max_h


def draw_image(c, path: Path, left, top_cm, max_w, max_h):
    w, h = fit_image(path, max_w, max_h)
    c.drawImage(
        ImageReader(str(path)),
        left,
        y_from_top(top_cm) - h,
        width=w,
        height=h,
        preserveAspectRatio=True,
        mask="auto",
    )
    return h / cm, w / cm


def draw_logo(c, left, top_cm, height_cm):
    logo = LOGO if LOGO.exists() else ASSETS / "image5.png"
    im = PILImage.open(logo)
    ar = im.size[0] / im.size[1]
    h = height_cm * cm
    w = h * ar
    c.drawImage(ImageReader(str(logo)), left, y_from_top(top_cm) - h, width=w, height=h, mask="auto")
    return w / cm, height_cm


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--png", action="store_true", help="Also rasterize PNG via Ghostscript")
    args = parser.parse_args()

    c = canvas.Canvas(str(PDF), pagesize=(W, H))
    margin = 1.15 * cm
    content_w = W - 2 * margin
    gap = 0.40

    c.setFillColor(white)
    c.rect(0, 0, W, H, fill=1, stroke=0)

    # === HEADER ===
    logo_h = 2.35
    logo_w_cm, _ = draw_logo(c, margin, 0.35, logo_h)
    text_left = margin + logo_w_cm * cm + 0.55 * cm
    c.setFillColor(DARK)
    c.setFont("Arial-Bold", 22)
    c.drawString(text_left, y_from_top(0.95), "Multi-agent orchestration with private RAG for teaching")
    c.setFont("Arial-Bold", 12)
    c.drawString(text_left, y_from_top(1.75), "David León Pilco  ·  Cristian David Chushig Muzo")
    c.setFillColor(GRAY)
    c.setFont("Arial", 11)
    c.drawString(text_left, y_from_top(2.25), "MMIA  ·  Universidad San Francisco de Quito USFQ")

    # === INTRO | OBJECTIVE + CONTRIBUTIONS ===
    left_w = content_w * 0.52
    right_w = content_w * 0.455
    right_x = margin + left_w + 0.4 * cm
    y = 3.05

    body = draw_bar(c, margin, y, left_w, "INTRODUCTION")
    intro_end = draw_paragraphs(
        c,
        margin + 0.3 * cm,
        body,
        left_w - 0.5 * cm,
        [
            (
                "Problem. Higher-education institutions face a practical dilemma: how to adopt generative AI without losing pedagogical control. Teachers already hold digitized PDF guides, notes and recordings, yet course topics often remain scattered. Turning that material into a linear teaching line, preparing assessments and answering academic-data questions still consumes time.",
                11,
                False,
                DARK,
            ),
            (
                "Motivation. The bottleneck is not access to files but operationalization: giving linearity to loose themes, drafting exams aligned with the guide, tutoring with the course vocabulary, and consulting grades without leaving the institutional stack.",
                11,
                False,
                DARK,
            ),
            (
                "Context (problem to solve). Generic chatbots invent content, mix subjects and send every token to an external provider. For universities that invest in local GPUs, that pattern is neither pedagogically safe nor economically sustainable. Complexity: (i) do not invent content outside the course material; (ii) do not expose every request to a recurring external API with cost and privacy risk.",
                11,
                True,
                DARK,
            ),
        ],
        leading=14,
        gap=6,
    )

    body = draw_bar(c, right_x, y, right_w, "OBJECTIVE")
    obj_box_top = body
    obj_h = 4.0
    c.setFillColor(OBJ_BG)
    c.setStrokeColor(USFQ)
    c.setLineWidth(1.2)
    c.roundRect(right_x, y_from_top(obj_box_top + obj_h), right_w, obj_h * cm, 6, fill=1, stroke=1)
    draw_paragraphs(
        c,
        right_x + 0.3 * cm,
        obj_box_top + 0.18,
        right_w - 0.55 * cm,
        [
            (
                "Design and implement a multi-agent teaching assistant (LangGraph + Router/ReAct) with a private hybrid RAG per teacher account (user_id isolation), coverage guardrails before routing, and a read-only SQL agent with tool-calling and AST validation.",
                10.5,
                False,
                DARK,
            ),
            (
                "Support daily teaching work: organizing the guide, preparing assessment under rubric constraints, tutoring with cited sources, and querying academic data safely.",
                10.5,
                False,
                DARK,
            ),
            (
                "Evaluate from cost estimation (OpenAI vs USFQ H200) through a multi-account campaign under cloud_openai and vllm_usfq profiles.",
                10.5,
                False,
                DARK,
            ),
        ],
        leading=13.2,
        gap=5,
    )

    contrib_y = obj_box_top + obj_h + 0.4
    body = draw_bar(c, right_x, contrib_y, right_w, "CONTRIBUTIONS")
    contrib_end = draw_paragraphs(
        c,
        right_x + 0.3 * cm,
        body,
        right_w - 0.55 * cm,
        [
            ("1. Private KB + hybrid RAG (BM25 + vectors + RRF) isolated by user_id, so each teacher recovers only its own guide.", 10.5),
            ("2. Coverage guardrails and prompt templates that force grounded answers or an explicit fuera_contexto refusal.", 10.5),
            ("3. Read-only SQL agent with tool-calling and AST validation for academic lookups.", 10.5),
            ("4. Interchangeable LLM profile (cloud_openai vs vllm_usfq) without changing API contracts.", 10.5),
            ("5. Empirical evaluation on four teacher accounts, culminating in 22/22 pipeline checks on three H200 modules.", 10.5),
        ],
        leading=13.0,
        gap=4,
    )

    # === METHODOLOGY — starts below BOTH columns ===
    y = max(intro_end, contrib_end) + gap
    body = draw_bar(c, margin, y, content_w, "METHODOLOGY — EVALUATION ACCOUNTS AND PROTOCOL")
    meth_text_end = draw_paragraphs(
        c,
        margin + 0.25 * cm,
        body,
        content_w - 0.5 * cm,
        [
            (
                "We evaluate the system with teaching tasks mapped to four teacher accounts. Each account has a pedagogical objective and an engineering role in the study (cost pilot, anchored tutoring, isolation, full extract+index).",
                11,
            ),
            (
                "An anchored query means the Tutor answers using only that account's indexed PDF fragments; if the topic is absent, the system must refuse or declare missing evidence. Profiles: cloud_openai (gpt-4o-mini + text-embedding-3-small) and vllm_usfq (qwen2.5 + bge-m3 on H200).",
                11,
            ),
        ],
        leading=14,
        gap=5,
    )

    rows = [
        ["Account", "Teaching objective", "Study role"],
        ["Finance", "Contabilidad financiera (PDF + video)", "Cost pilot (F1); ASR/embedding estimate; not in final H200 campaign"],
        ["Entrepreneurship", "Raise odds of creating a product", "Anchored-query pilot; user_id=81"],
        ["Legal", "Business law (Ecuador frame)", "Isolation test (no lexical mix); user_id=82"],
        ["Leadership", "Management 3.0: grow organizations", "Full extract+index path; user_id=83"],
    ]
    cols = [0.18, 0.34, 0.48]
    tw = [content_w * x for x in cols]
    ty = y_from_top(meth_text_end + 0.15)
    rh = 0.78 * cm
    for i, row in enumerate(rows):
        x = margin
        for j, cell in enumerate(row):
            c.setFillColor(USFQ if i == 0 else (LIGHT if i % 2 else white))
            c.rect(x, ty - rh, tw[j], rh, fill=1, stroke=0)
            c.setFillColor(white if i == 0 else DARK)
            c.setFont("Arial-Bold" if i == 0 else "Arial", 9 if i else 10)
            txt = cell
            while c.stringWidth(txt, c._fontname, c._fontsize) > tw[j] - 0.25 * cm and len(txt) > 3:
                txt = txt[:-2] + "…"
            c.drawString(x + 0.12 * cm, ty - rh + 0.26 * cm, txt)
            x += tw[j]
        ty -= rh

    c.setFillColor(GRAY)
    c.setFont("Arial", 10)
    proto = "Shared protocol: register teacher → extract PDF → vector index → KB visibility → two anchored Tutor queries → out-of-context probe → SQL Agent (parallel B / MAT101 ≈ 7.0)."
    yy = ty - 0.28 * cm
    for line in wrap_text(c, proto, "Arial", 10, content_w - 0.5 * cm):
        c.drawString(margin + 0.25 * cm, yy, line)
        yy -= 12
    meth_end = (H - yy) / cm + 0.15

    # === ARCHITECTURE ===
    y = meth_end + gap
    body = draw_bar(c, margin, y, content_w, "ARCHITECTURE AND METHODS")
    next_y = draw_paragraphs(
        c,
        margin + 0.25 * cm,
        body,
        content_w - 0.5 * cm,
        [
            (
                "The teacher authenticates (JWT), uploads material, and the orchestrator applies coverage and routes to ReAct agents or the SQL Agent. A model registry swaps OpenAI and H200 without changing API contracts.",
                11,
            ),
            (
                "Router/ReAct: each request enters LangGraph; the router selects curriculum, exams, rubric, tutor or fuera_contexto. The exam generator adds Reflexion and human approval. The SQL Agent follows tables → schema → SQL → correct → execute → validate (SELECT-only + AST).",
                11,
            ),
        ],
        leading=13.5,
        gap=4,
    )

    call_w = (content_w - 0.4 * cm) / 3
    call_y = next_y + 0.15
    call_h = 3.0
    callouts = [
        (
            "1–2 ACCESS + ORCHESTRATION",
            "UI/scripts and FastAPI+JWT admit the request. LangGraph + coverage guardrail decide the skill. Model registry binds chat/embeddings to cloud_openai or vllm_usfq.",
        ),
        (
            "3 AGENTS",
            "Teaching path: Curriculum / Exam / Rubric / Tutor (ReAct) retrieve from the private guide. SQL path: SQL Agent for grade-style queries on a read-only academic DB.",
        ),
        (
            "4 DATA",
            "Hybrid RAG (BM25 + Chroma) and MySQL metadata hold the private KB per account. Academic DB is read-only. Coverage also admits the SQL path when in scope.",
        ),
    ]
    for i, (head, body_txt) in enumerate(callouts):
        cx = margin + i * (call_w + 0.2 * cm)
        c.setFillColor(LIGHT)
        c.setStrokeColor(SOFT)
        c.roundRect(cx, y_from_top(call_y + call_h), call_w, call_h * cm, 5, fill=1, stroke=1)
        c.setFillColor(USFQ)
        c.setFont("Arial-Bold", 10)
        c.drawString(cx + 0.2 * cm, y_from_top(call_y + 0.45), head)
        draw_paragraphs(c, cx + 0.2 * cm, call_y + 0.7, call_w - 0.4 * cm, [(body_txt, 9.5)], leading=12, gap=0)

    FOOTER_H = 2.4
    CONC_H = 4.2
    REFS_H = 2.8
    METRIC_H = 2.2
    TABLE_H = 4.0
    NOTE_H = 0.65
    arch_top = call_y + call_h + 0.18

    # Architecture: box = real image height at full content width (no empty pad)
    arch_box_w = content_w - 0.2 * cm
    _aw, arch_fit_h = fit_image(ASSETS / "fig_arquitectura.png", arch_box_w, 40 * cm)
    arch_h_cm = arch_fit_h / cm
    pad = 0.1
    c.setFillColor(LIGHT)
    c.setStrokeColor(SOFT)
    c.roundRect(
        margin,
        y_from_top(arch_top + arch_h_cm + pad),
        content_w,
        (arch_h_cm + pad) * cm,
        4,
        fill=1,
        stroke=1,
    )
    draw_image(
        c,
        ASSETS / "fig_arquitectura.png",
        margin + 0.1 * cm,
        arch_top + 0.05,
        arch_box_w,
        arch_h_cm * cm,
    )
    arch_used = arch_h_cm
    c.setFillColor(GRAY)
    c.setFont("Arial", 9.5)
    note = "Diagram: teaching path (orchestrator → agents → RAG/MySQL); control (coverage, DecisionRouter, fuera_contexto, HITL); SQL/models (registry → SQL Agent → academic DB)."
    ny = y_from_top(arch_top + arch_used + 0.25)
    for line in wrap_text(c, note, "Arial", 9.5, content_w - 0.5 * cm):
        c.drawString(margin + 0.25 * cm, ny, line)
        ny -= 11

    # === RESULTS — dual chart full-width (taller), cost + table side-by-side ===
    y = arch_top + arch_used + 0.75
    body = draw_bar(c, margin, y, content_w, "RESULTS")
    metrics = [
        ("22/22", "H200 checks", OK),
        ("16/16", "OpenAI pipeline", BLUE),
        ("$5.48 → $0", "Finance cost API", ORANGE),
        ("0.98 vs 0.65", "GLM > qwen judge", ACCENT),
        ("991", "chunks (3 modules)", USFQ),
    ]
    mw = (content_w - 0.25 * cm * 4) / 5
    my = body
    for i, (val, lab, col) in enumerate(metrics):
        x = margin + i * (mw + 0.25 * cm)
        c.setFillColor(col)
        c.roundRect(x, y_from_top(my + METRIC_H), mw, METRIC_H * cm, 6, fill=1, stroke=0)
        c.setFillColor(white)
        c.setFont("Arial-Bold", 15)
        c.drawCentredString(x + mw / 2, y_from_top(my + 0.85), val)
        c.setFont("Arial", 9)
        c.drawCentredString(x + mw / 2, y_from_top(my + 1.5), lab)

    # Budget left for dual + cost + table + conc + refs + footer
    dual_top = my + METRIC_H + 0.22
    # Reserve room for a substantial cost chart (~10cm) + table + closing sections
    reserved_below_dual = 10.0 + TABLE_H + 0.25 + CONC_H + REFS_H + FOOTER_H + 0.6
    dual_budget = max(9.0, 90.0 - dual_top - reserved_below_dual)
    # Prefer full width so the wide dual figure gains height
    dual_w = content_w - 0.15 * cm
    _dw, dual_h_pt = fit_image(ASSETS / "fig_results_dual.png", dual_w, dual_budget * cm)
    dual_h = dual_h_pt / cm
    # If still short of budget, keep natural height (do not invent empty box)

    c.setFillColor(LIGHT)
    c.setStrokeColor(SOFT)
    c.roundRect(margin, y_from_top(dual_top + dual_h + 0.1), content_w, (dual_h + 0.1) * cm, 4, fill=1, stroke=1)
    draw_image(
        c,
        ASSETS / "fig_results_dual.png",
        margin + 0.08 * cm,
        dual_top + 0.05,
        dual_w,
        dual_h * cm,
    )

    # Cost chart full-ish width (fills leftover height), then full-width table
    cost_top = dual_top + dual_h + 0.28
    cost_budget = max(7.0, 90.0 - cost_top - TABLE_H - CONC_H - REFS_H - FOOTER_H - 0.7)
    # Cap width so chart stays readable (not ultra-wide short strip)
    cost_max_w = min(content_w * 0.72, cost_budget * 1.98 * cm)
    cost_fit_w, cost_fit_h = fit_image(ASSETS / "fig_coste_impacto.png", cost_max_w, cost_budget * cm)
    cost_h = cost_fit_h / cm
    cost_w = cost_fit_w
    cost_left = margin + (content_w - cost_w) / 2

    c.setFillColor(LIGHT)
    c.setStrokeColor(SOFT)
    c.roundRect(
        cost_left - 0.08 * cm,
        y_from_top(cost_top + cost_h + 0.1),
        cost_w + 0.16 * cm,
        (cost_h + 0.1) * cm,
        4,
        fill=1,
        stroke=1,
    )
    draw_image(
        c,
        ASSETS / "fig_coste_impacto.png",
        cost_left,
        cost_top + 0.05,
        cost_w,
        cost_h * cm,
    )

    table_top = cost_top + cost_h + 0.28
    trows = [
        ["Account", "Pages", "Chunks", "SQL", "Checks"],
        ["Finance (cost pilot)", "—", "~1004 est.", "—", "not in F5 H200"],
        ["Entrepreneurship", "161", "242", "≈7.0", "7/7"],
        ["Legal", "262", "291", "≈7.0", "7/7"],
        ["Leadership", "338", "458", "≈7.0", "8/8"],
        ["H200 total (3 modules)", "761", "991", "—", "22/22"],
    ]
    tw = [content_w / 5] * 5
    rh = (TABLE_H / 6) * cm
    ty = y_from_top(table_top)
    for i, row in enumerate(trows):
        x = margin
        for j, cell in enumerate(row):
            c.setFillColor(USFQ if i == 0 else (SOFT if i == 5 else (LIGHT if i % 2 else white)))
            c.rect(x, ty - rh, tw[j], rh, fill=1, stroke=0)
            c.setFillColor(
                white
                if i == 0
                else (USFQ if cell == "22/22" else (OK if cell in ("7/7", "8/8", "≈7.0") else DARK))
            )
            c.setFont("Arial-Bold" if i in (0, 5) else "Arial", 9)
            if j == 0:
                c.drawString(x + 0.1 * cm, ty - rh + rh * 0.32, cell)
            else:
                c.drawCentredString(x + tw[j] / 2, ty - rh + rh * 0.32, cell)
            x += tw[j]
        ty -= rh

    chart_used = dual_h + cost_h
    # === CONCLUSION + REFERENCES ===
    y = table_top + TABLE_H + 0.32
    body = draw_bar(c, margin, y, content_w, "CONCLUSION")
    conc_end = draw_paragraphs(
        c,
        margin + 0.3 * cm,
        body,
        content_w - 0.6 * cm,
        [
            ("• Educational AI must organize digitized material without surrendering the teacher's guide.", 11),
            (
                "• Multi-agent orchestration with private RAG, coverage guardrails and a validated SQL agent meets that need on university infrastructure.",
                11,
            ),
            (
                "• Empirical outcome: 22/22 pipeline checks on three H200 modules; 0 USD embedding API on campus versus ≈$5.48 cloud API for one video-heavy module.",
                11,
            ),
            (
                "• Limit: OK rates are pipeline checks, not an external judge. Future work: controlled OpenAI-versus-H200 comparison on the same accounts.",
                10.5,
                False,
                GRAY,
            ),
        ],
        leading=13.0,
        gap=3,
    )

    y_ref = conc_end + 0.28
    body = draw_bar(c, margin, y_ref, content_w, "REFERENCES", height=0.95)
    refs_end = draw_paragraphs(
        c,
        margin + 0.25 * cm,
        body,
        content_w - 0.5 * cm,
        [
            (
                "[1] Yao et al., ReAct, ICLR 2023.  [2] Shinn et al., Reflexion, NeurIPS 2023.  [3] Cormack et al., RRF, SIGIR 2009.  [4] Chen et al., BGE M3, 2024.",
                9.5,
                False,
                MUTED,
            ),
            (
                "[5] Zheng et al., LLM-as-a-judge, 2023.  [6] LangChain Guardrails, 2025.  [7] Ramos Cerdas, Signos 2015.  [8] Aveleyra et al., RITE 2025.",
                9.5,
                False,
                MUTED,
            ),
        ],
        leading=11.5,
        gap=2,
    )

    footer_top_cm = refs_end + 0.12
    footer_h = H - footer_top_cm * cm
    if footer_h < 2.0 * cm:
        footer_h = 2.0 * cm
        footer_top_cm = (H - footer_h) / cm
    c.setFillColor(ACCENT)
    c.rect(0, 0, W, footer_h, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("Arial-Bold", 11)
    c.drawCentredString(W / 2, footer_h * 0.42, "MMIA / MSDS Symposium  ·  64 × 90 cm  ·  USFQ Graduate School")

    c.save()
    print(
        f"wrote {PDF} logo_w={logo_w_cm:.2f}cm meth@{max(intro_end, contrib_end) + gap:.1f} "
        f"arch={arch_used:.1f} dual={dual_h:.1f} refs_end={refs_end:.2f} footer={footer_top_cm:.2f}"
    )

    if args.png:
        for out in (PNG, HIRES):
            cmd = [
                "gs",
                "-dSAFER",
                "-dBATCH",
                "-dNOPAUSE",
                "-dQUIET",
                "-sDEVICE=png16m",
                "-r350",
                "-dTextAlphaBits=4",
                "-dGraphicsAlphaBits=4",
                f"-sOutputFile={out}",
                str(PDF),
            ]
            subprocess.run(cmd, check=True)
            subprocess.run(
                ["magick", str(out), "-units", "PixelsPerInch", "-density", "300", str(out)],
                check=True,
            )
            im = PILImage.open(out)
            print(f"wrote {out} {im.size}")


if __name__ == "__main__":
    main()
