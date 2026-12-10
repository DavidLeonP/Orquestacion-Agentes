#!/usr/bin/env python3
"""Build MMIA/MSDS symposium poster 64×90 cm — large type & large figures, filled layout."""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Cm, Emu, Pt

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUT = ROOT / "poster_orquestacion_agentes.pptx"

W_CM, H_CM = 64.0, 90.0
FONT = "Arial"

USFQ_RED = RGBColor(0xB4, 0x1E, 0x1E)
DARK = RGBColor(0x1A, 0x1A, 0x1A)
GRAY = RGBColor(0x4A, 0x4A, 0x4A)
MUTED = RGBColor(0x5A, 0x5A, 0x5A)
LIGHT = RGBColor(0xF2, 0xF2, 0xF2)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SOFT = RGBColor(0xD8, 0xD8, 0xD8)
ACCENT_DARK = RGBColor(0x2C, 0x2C, 0x2C)
OK_GREEN = RGBColor(0x1F, 0x6B, 0x3A)
CLOUD_ORANGE = RGBColor(0xA8, 0x4B, 0x1A)
BLUE = RGBColor(0x1E, 0x4A, 0x7A)
OBJ_BG = RGBColor(0xF8, 0xEB, 0xEB)


def set_run(run, *, size=18, bold=False, color=DARK, font=FONT):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {})
            rPr.append(el)
        el.set("typeface", font)


def add_textbox(slide, left, top, width, height):
    return slide.shapes.add_textbox(Cm(left), Cm(top), Cm(width), Cm(height))


def write_lines(shape, lines, *, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, after=6):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    try:
        tf._txBody.bodyPr.set(
            qn("a:anchor"),
            {MSO_ANCHOR.TOP: "t", MSO_ANCHOR.MIDDLE: "ctr", MSO_ANCHOR.BOTTOM: "b"}[valign],
        )
    except Exception:
        pass
    first = True
    for item in lines:
        if isinstance(item, str):
            text, size, bold, color = item, 16, False, DARK
        else:
            text, size, bold, color = item
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        p.space_before = Pt(0)
        p.space_after = Pt(after)
        run = p.add_run()
        run.text = text
        set_run(run, size=size, bold=bold, color=color)


def add_rect(slide, left, top, width, height, fill, *, line=None, radius=0.08):
    sh = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Cm(left), Cm(top), Cm(width), Cm(height)
    )
    sh.adjustments[0] = radius
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1.4)
    return sh


def add_sharp_rect(slide, left, top, width, height, fill, *, line=None):
    sh = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Cm(left), Cm(top), Cm(width), Cm(height)
    )
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1.4)
    return sh


def section_bar(slide, left, top, width, title, *, height=1.2):
    add_sharp_rect(slide, left, top, width, height, USFQ_RED)
    tb = add_textbox(slide, left + 0.3, top + 0.2, width - 0.6, height - 0.35)
    write_lines(tb, [(title, 22, True, WHITE)], valign=MSO_ANCHOR.MIDDLE, after=0)


def set_cell(cell, text, *, size=15, bold=False, color=DARK, align=PP_ALIGN.CENTER, fill=None):
    if fill is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill
    else:
        cell.fill.background()
    tf = cell.text_frame
    tf.clear()
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    set_run(run, size=size, bold=bold, color=color)


def picture_size_cm(path: Path, *, width_cm: float | None = None, height_cm: float | None = None):
    with Image.open(path) as im:
        iw, ih = im.size
    ar = iw / ih
    if width_cm is not None and height_cm is None:
        return width_cm, width_cm / ar
    if height_cm is not None and width_cm is None:
        return height_cm * ar, height_cm
    if width_cm is not None and height_cm is not None:
        box_ar = width_cm / height_cm
        if ar >= box_ar:
            return width_cm, width_cm / ar
        return height_cm * ar, height_cm
    raise ValueError("Provide width_cm and/or height_cm")


def add_picture_ar(slide, path: Path, left, top, *, width_cm=None, height_cm=None):
    w, h = picture_size_cm(path, width_cm=width_cm, height_cm=height_cm)
    return slide.shapes.add_picture(str(path), Cm(left), Cm(top), width=Cm(w), height=Cm(h)), w, h


def build():
    required = [
        "fig_arquitectura.png",
        "fig_results_dual.png",
        "fig_coste_impacto.png",
        "image5.png",
    ]
    missing = [ASSETS / n for n in required if not (ASSETS / n).exists()]
    if missing:
        raise SystemExit("Missing assets — run render_diagrams.py first:\n" + "\n".join(map(str, missing)))

    prs = Presentation()
    prs.slide_width = Emu(int(W_CM / 2.54 * 914400))
    prs.slide_height = Emu(int(H_CM / 2.54 * 914400))
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_sharp_rect(slide, 0, 0, W_CM, H_CM, WHITE)

    margin = 1.1
    content_w = W_CM - 2 * margin
    gap = 0.35

    # Content flows; compact footer sits flush under refs
    content_limit = 87.8

    # === HEADER: logo left (explicit AR), title/authors to the right ===
    logo_path = ASSETS / "logo_usfq_posgrados.png"
    if not logo_path.exists():
        logo_path = ASSETS / "image5.png"
    logo_h = 2.35
    logo_w, _ = picture_size_cm(logo_path, height_cm=logo_h)
    slide.shapes.add_picture(str(logo_path), Cm(margin), Cm(0.3), width=Cm(logo_w), height=Cm(logo_h))
    text_left = margin + logo_w + 0.55
    text_w = W_CM - text_left - margin
    title = add_textbox(slide, text_left, 0.3, text_w, 1.3)
    write_lines(title, [("Multi-agent orchestration with private RAG for teaching", 28, True, DARK)], after=0)
    authors = add_textbox(slide, text_left, 1.7, text_w, 1.15)
    write_lines(
        authors,
        [
            ("David León Pilco  ·  Cristian David Chushig Muzo", 16, True, DARK),
            ("MMIA  ·  Universidad San Francisco de Quito USFQ", 14, False, GRAY),
        ],
        after=2,
    )

    # === INTRO | OBJECTIVE + CONTRIBUTIONS (wording from paper only) ===
    y = 3.0
    left_w = content_w * 0.52
    right_w = content_w * 0.455
    right_x = margin + left_w + 0.4
    band_h = 11.4
    y_band_end = y + band_h

    section_bar(slide, margin, y, left_w, "INTRODUCTION")
    intro = add_textbox(slide, margin + 0.3, y + 1.45, left_w - 0.55, band_h - 1.7)
    write_lines(
        intro,
        [
            (
                "Problem. Higher-education institutions face a practical dilemma: how to adopt generative AI without losing pedagogical control. Teachers already hold digitized PDF guides, notes and recordings, yet course topics often remain scattered. Turning that material into a linear teaching line, preparing assessments and answering academic-data questions still consumes time.",
                14,
                False,
                DARK,
            ),
            (
                "Motivation. The bottleneck is not access to files but operationalization: giving linearity to loose themes, drafting exams aligned with the guide, tutoring with the course vocabulary, and consulting grades without leaving the institutional stack.",
                14,
                False,
                DARK,
            ),
            (
                "Context (problem to solve). Generic chatbots answer quickly, but they invent content, mix subjects and send every token to an external provider. For universities that already invest in local GPUs, that pattern is neither pedagogically safe nor economically sustainable. The complexity is twofold: (i) do not invent content outside the course material; (ii) do not expose every request to a recurring external API with cost and privacy risk.",
                14,
                True,
                DARK,
            ),
        ],
        after=9,
    )

    section_bar(slide, right_x, y, right_w, "OBJECTIVE")
    obj_h = 4.5
    add_rect(slide, right_x, y + 1.4, right_w, obj_h, OBJ_BG, line=USFQ_RED, radius=0.06)
    obj = add_textbox(slide, right_x + 0.35, y + 1.55, right_w - 0.65, obj_h - 0.4)
    write_lines(
        obj,
        [
            (
                "Design and implement a multi-agent teaching assistant (LangGraph + Router/ReAct) with a private hybrid RAG per teacher account (user_id isolation), coverage guardrails before routing, and a read-only SQL agent with tool-calling and AST validation.",
                13,
                False,
                DARK,
            ),
            (
                "Support daily teaching work beyond one chat turn: organizing the guide, preparing assessment under rubric constraints, tutoring with cited sources, and querying academic data safely.",
                13,
                False,
                DARK,
            ),
            (
                "Evaluate the system from cost estimation (OpenAI vs USFQ H200) through a multi-account campaign, closing with pipeline checks on real modules under cloud_openai and vllm_usfq profiles.",
                13,
                False,
                DARK,
            ),
        ],
        after=8,
    )

    contrib_y = y + 1.4 + obj_h + 0.3
    section_bar(slide, right_x, contrib_y, right_w, "CONTRIBUTIONS")
    contrib_box_h = y_band_end - (contrib_y + 1.35) - 0.1
    aportes = add_textbox(slide, right_x + 0.3, contrib_y + 1.35, right_w - 0.55, contrib_box_h)
    write_lines(
        aportes,
        [
            ("1. Private KB + hybrid RAG (BM25 + vectors + RRF) isolated by user_id, so each teacher recovers only its own guide.", 13, False, DARK),
            ("2. Coverage guardrails and prompt templates that force grounded answers or an explicit fuera_contexto refusal.", 13, False, DARK),
            ("3. Read-only SQL agent with tool-calling and AST validation for academic lookups.", 13, False, DARK),
            ("4. Interchangeable LLM profile (cloud_openai vs vllm_usfq) without changing API contracts.", 13, False, DARK),
            ("5. Empirical evaluation on four teacher accounts (Finance, Entrepreneurship, Legal, Leadership), culminating in 22/22 pipeline checks on three H200 modules.", 13, False, DARK),
        ],
        after=6,
    )

    # === METHODOLOGY — evaluation via accounts/roles (paper §caso) ===
    y = y_band_end + gap
    section_bar(slide, margin, y, content_w, "METHODOLOGY — EVALUATION ACCOUNTS AND PROTOCOL")
    meth = add_textbox(slide, margin + 0.25, y + 1.3, content_w - 0.5, 2.15)
    write_lines(
        meth,
        [
            (
                "We evaluate the system with teaching tasks mapped to four teacher accounts. Each account has a pedagogical objective and an engineering role in the study (cost pilot, anchored tutoring, isolation, full extract+index).",
                14,
                False,
                DARK,
            ),
            (
                "An anchored query means the Tutor answers using only that account's indexed PDF fragments; if the topic is absent, the system must refuse or declare missing evidence. Model profiles used: cloud_openai (gpt-4o-mini + text-embedding-3-small) and vllm_usfq (qwen2.5 + bge-m3 on H200).",
                14,
                False,
                DARK,
            ),
        ],
        after=6,
    )

    table = slide.shapes.add_table(5, 3, Cm(margin), Cm(y + 3.6), Cm(content_w), Cm(4.5)).table
    headers = ["Account", "Teaching objective", "Study role"]
    data = [
        ["Finance", "Contabilidad financiera (PDF + video)", "Cost pilot (F1); ASR/embedding estimate; not in final H200 campaign"],
        ["Entrepreneurship", "Raise odds of creating a product", "Anchored-query pilot; user_id=81"],
        ["Legal", "Business law (Ecuador frame)", "Isolation test (no lexical mix); user_id=82"],
        ["Leadership", "Management 3.0: grow organizations", "Full extract+index path; user_id=83"],
    ]
    widths = [content_w * 0.18, content_w * 0.34, content_w * 0.48]
    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)
    for j, h in enumerate(headers):
        set_cell(table.cell(0, j), h, size=14, bold=True, color=WHITE, fill=USFQ_RED, align=PP_ALIGN.LEFT)
    for i, row in enumerate(data, start=1):
        fill = LIGHT if i % 2 else WHITE
        for j, val in enumerate(row):
            set_cell(table.cell(i, j), val, size=13, color=DARK, fill=fill, align=PP_ALIGN.LEFT)

    protocol = add_textbox(slide, margin + 0.25, y + 8.3, content_w - 0.5, 1.25)
    write_lines(
        protocol,
        [
            (
                "Shared protocol: register teacher → extract PDF → vector index → KB visibility → two anchored Tutor queries → out-of-context probe (Renaissance colors) → SQL Agent for parallel B / MAT101 mean ≈ 7.0.",
                14,
                False,
                GRAY,
            ),
        ],
        after=0,
    )
    y_meth_end = y + 9.7

    # === ARCHITECTURE (reinforced; Process section removed) ===
    y = y_meth_end + gap
    section_bar(slide, margin, y, content_w, "ARCHITECTURE AND METHODS")
    arch_lead = add_textbox(slide, margin + 0.25, y + 1.3, content_w - 0.5, 2.0)
    write_lines(
        arch_lead,
        [
            (
                "The teacher authenticates (JWT), uploads material, and the orchestrator applies coverage and routes to ReAct agents or the SQL Agent. A model registry swaps OpenAI and H200 without changing API contracts.",
                14,
                False,
                DARK,
            ),
            (
                "Router/ReAct: each request enters LangGraph; the router selects curriculum, exams, rubric, tutor or fuera_contexto. Agents reason and call tools. The exam generator adds Reflexion and human approval. The SQL Agent follows tables → schema → SQL → correct → execute → validate (SELECT-only + AST).",
                14,
                False,
                DARK,
            ),
        ],
        after=6,
    )

    call_w = (content_w - 0.4) / 3
    call_y = y + 3.45
    call_h = 3.55
    callouts = [
        (
            "1–2 ACCESS + ORCHESTRATION",
            "UI/scripts and FastAPI+JWT admit the request. LangGraph orchestrator + coverage guardrail decide the skill. Model registry binds chat/embeddings to cloud_openai or vllm_usfq.",
        ),
        (
            "3 AGENTS",
            "Teaching path: Curriculum / Exam / Rubric / Tutor (ReAct) retrieve from the private guide. SQL path: SQL Agent under the registry for grade-style queries on a read-only academic DB.",
        ),
        (
            "4 DATA",
            "Hybrid RAG (BM25 + Chroma) and MySQL metadata hold the private KB per account. Academic DB is read-only. Coverage also admits the SQL path when the request is in scope.",
        ),
    ]
    for i, (head, body) in enumerate(callouts):
        cx = margin + i * (call_w + 0.2)
        add_rect(slide, cx, call_y, call_w, call_h, LIGHT, line=SOFT)
        tb = add_textbox(slide, cx + 0.22, call_y + 0.18, call_w - 0.44, call_h - 0.35)
        write_lines(
            tb,
            [(head, 13, True, USFQ_RED), (body, 13, False, DARK)],
            after=5,
        )

    # Architecture: grow into remaining budget; keep results+conc+refs+footer compact
    FOOTER_H = 2.4
    CONC_REFS = 7.7
    RESULTS_FIXED = 1.2 + 2.5 + 4.3 + 0.6  # bar + metrics + table + gaps
    arch_top = call_y + call_h + 0.25
    remaining = 90.0 - FOOTER_H - CONC_REFS - RESULTS_FIXED - arch_top - 1.4
    arch_box_h = max(14.0, remaining * 0.62)
    chart_budget = max(7.5, remaining * 0.38)
    arch_box_w = content_w - 0.15
    # Fit picture inside reserved box; advance layout by full box height so lower bands stay flush
    aw, ah_pic = picture_size_cm(ASSETS / "fig_arquitectura.png", width_cm=arch_box_w, height_cm=arch_box_h)
    ah = arch_box_h
    add_rect(slide, margin, arch_top, content_w, ah + 0.15, LIGHT, line=SOFT)
    arch_left = margin + 0.08 + (arch_box_w - aw) / 2
    add_picture_ar(
        slide,
        ASSETS / "fig_arquitectura.png",
        arch_left,
        arch_top + 0.08 + max(0, (ah - ah_pic) / 2),
        width_cm=aw,
    )

    arch_note = add_textbox(slide, margin + 0.25, arch_top + ah + 0.2, content_w - 0.5, 1.0)
    write_lines(
        arch_note,
        [
            (
                "Diagram: teaching path (orchestrator → agents → RAG/MySQL); control (coverage, DecisionRouter, fuera_contexto, HITL); SQL/models (registry → SQL Agent → academic DB). Same API contracts on OpenAI and H200.",
                13,
                False,
                GRAY,
            ),
        ],
        after=0,
    )
    y_arch_end = arch_top + ah + 1.25

    # === RESULTS ===
    y = y_arch_end + gap
    section_bar(slide, margin, y, content_w, "RESULTS")

    metrics = [
        ("22/22", "H200 checks", OK_GREEN),
        ("16/16", "OpenAI pipeline", BLUE),
        ("$5.48 → $0", "Finance cost API", CLOUD_ORANGE),
        ("0.98 vs 0.65", "GLM > qwen judge", ACCENT_DARK),
        ("991", "chunks (3 modules)", USFQ_RED),
    ]
    mw = (content_w - 0.25 * 4) / 5
    mx, my = margin, y + 1.25
    metric_h = 2.4
    for value, label, color in metrics:
        add_rect(slide, mx, my, mw, metric_h, color)
        tb = add_textbox(slide, mx + 0.12, my + 0.28, mw - 0.24, metric_h - 0.45)
        write_lines(
            tb,
            [(value, 20, True, WHITE), (label, 12, False, WHITE)],
            align=PP_ALIGN.CENTER,
            after=3,
        )
        mx += mw + 0.25

    charts_top = my + metric_h + 0.2
    dual_w = content_w * 0.56 - 0.1
    dw, dh_pic = picture_size_cm(ASSETS / "fig_results_dual.png", width_cm=dual_w, height_cm=chart_budget)
    dh = chart_budget
    add_rect(slide, margin, charts_top, content_w * 0.56, dh + 0.15, LIGHT, line=SOFT)
    add_picture_ar(
        slide,
        ASSETS / "fig_results_dual.png",
        margin + 0.1,
        charts_top + 0.08 + max(0, (dh - dh_pic) / 2),
        width_cm=dw,
    )

    rx = margin + content_w * 0.575
    rw = content_w * 0.425
    cw, ch_pic = picture_size_cm(ASSETS / "fig_coste_impacto.png", width_cm=rw - 0.18, height_cm=dh)
    add_rect(slide, rx, charts_top, rw, dh + 0.15, LIGHT, line=SOFT)
    add_picture_ar(
        slide,
        ASSETS / "fig_coste_impacto.png",
        rx + 0.09,
        charts_top + 0.08 + max(0, (dh - ch_pic) / 2),
        width_cm=cw,
    )

    table_top = charts_top + dh + 0.2
    acct = slide.shapes.add_table(6, 5, Cm(margin), Cm(table_top), Cm(content_w), Cm(4.0)).table
    headers = ["Account", "Pages", "Chunks", "SQL", "Checks"]
    data = [
        ["Finance (cost pilot)", "—", "~1004 est.", "—", "not in F5 H200"],
        ["Entrepreneurship", "161", "242", "≈7.0", "7/7"],
        ["Legal", "262", "291", "≈7.0", "7/7"],
        ["Leadership", "338", "458", "≈7.0", "8/8"],
        ["H200 total (3 modules)", "761", "991", "—", "22/22"],
    ]
    each = content_w / 5
    for i in range(5):
        acct.columns[i].width = Cm(each)
    for j, h in enumerate(headers):
        set_cell(acct.cell(0, j), h, size=14, bold=True, color=WHITE, fill=USFQ_RED)
    for i, row in enumerate(data, start=1):
        fill = LIGHT if i % 2 else WHITE
        if i == 5:
            fill = SOFT
        for j, val in enumerate(row):
            color = USFQ_RED if val == "22/22" else (
                OK_GREEN if val in ("7/7", "8/8", "≈7.0") else DARK
            )
            set_cell(
                acct.cell(i, j),
                val,
                size=13,
                bold=(i == 5),
                color=color,
                fill=fill,
                align=PP_ALIGN.CENTER if j else PP_ALIGN.LEFT,
            )
    y_res_end = table_top + 4.2

    # === CONCLUSION ===
    y = y_res_end + gap
    section_bar(slide, margin, y, content_w, "CONCLUSION")
    conc = add_textbox(slide, margin + 0.3, y + 1.2, content_w - 0.6, 2.95)
    write_lines(
        conc,
        [
            ("• Educational AI must organize digitized material without surrendering the teacher's guide.", 15, False, DARK),
            ("• Multi-agent orchestration with private RAG, coverage guardrails and a validated SQL agent meets that need on university infrastructure.", 15, False, DARK),
            ("• Empirical outcome: 22/22 pipeline checks on three H200 modules; 0 USD embedding API on campus versus ≈$5.48 cloud API for one video-heavy module.", 15, False, DARK),
            ("• Limit: OK rates are pipeline checks, not an external judge. Future work: controlled OpenAI-versus-H200 comparison on the same accounts.", 14, False, GRAY),
        ],
        after=4,
    )
    y_conc_end = y + 4.3

    # === REFERENCES ===
    y = y_conc_end + 0.12
    section_bar(slide, margin, y, content_w, "REFERENCES", height=1.0)
    refs = add_textbox(slide, margin + 0.25, y + 1.1, content_w - 0.5, 1.7)
    write_lines(
        refs,
        [
            ("[1] Yao et al., ReAct, ICLR 2023.  [2] Shinn et al., Reflexion, NeurIPS 2023.  [3] Cormack et al., RRF, SIGIR 2009.  [4] Chen et al., BGE M3, 2024.", 13, False, MUTED),
            ("[5] Zheng et al., LLM-as-a-judge, 2023.  [6] LangChain Guardrails, 2025.  [7] Ramos Cerdas, Signos 2015.  [8] Aveleyra et al., RITE 2025.", 13, False, MUTED),
        ],
        after=3,
    )
    y_refs_end = y + 2.95

    # Fixed compact footer at page bottom
    footer_top = 90.0 - FOOTER_H
    add_sharp_rect(slide, 0, footer_top, W_CM, FOOTER_H, ACCENT_DARK)
    footer = add_textbox(slide, margin, footer_top + 0.55, content_w, 1.3)
    write_lines(
        footer,
        [("MMIA / MSDS Symposium  ·  64 × 90 cm  ·  USFQ Graduate School", 15, True, WHITE)],
        align=PP_ALIGN.CENTER,
        after=0,
    )

    prs.save(OUT)
    print(f"Wrote {OUT}")
    print(f"Size cm: {prs.slide_width/914400*2.54:.3f} × {prs.slide_height/914400*2.54:.3f}")
    print(
        f"band={y_band_end:.1f} meth={y_meth_end:.1f} arch={y_arch_end:.1f} "
        f"res={y_res_end:.1f} conc={y_conc_end:.1f} "
        f"refs_end={y_refs_end:.1f} footer={footer_top:.1f} gap_to_footer={footer_top - y_refs_end:.1f}"
    )


if __name__ == "__main__":
    build()
