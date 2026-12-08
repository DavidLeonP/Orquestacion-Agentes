#!/usr/bin/env python3
"""Build MMIA/MSDS symposium poster 64×90 cm — large type, lean content."""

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
            text, size, bold, color = item, 18, False, DARK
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
        sh.line.width = Pt(1.5)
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
        sh.line.width = Pt(1.5)
    return sh


def section_bar(slide, left, top, width, title, *, height=1.35):
    add_sharp_rect(slide, left, top, width, height, USFQ_RED)
    tb = add_textbox(slide, left + 0.35, top + 0.22, width - 0.7, height - 0.4)
    write_lines(tb, [(title, 24, True, WHITE)], valign=MSO_ANCHOR.MIDDLE, after=0)


def h_arrow(slide, left, top, width=0.7, height=0.55, color=USFQ_RED):
    arrow = slide.shapes.add_shape(
        MSO_SHAPE.RIGHT_ARROW, Cm(left), Cm(top), Cm(width), Cm(height)
    )
    arrow.fill.solid()
    arrow.fill.fore_color.rgb = color
    arrow.line.fill.background()


def set_cell(cell, text, *, size=16, bold=False, color=DARK, align=PP_ALIGN.CENTER, fill=None):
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
        "fig_seq_tutor.png",
        "fig_seq_reflexion.png",
        "fig_seq_sql.png",
        "fig_results_dual.png",
        "fig_coste_impacto.png",
        "footer_band.png",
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

    margin = 1.2
    content_w = W_CM - 2 * margin

    # === HEADER ===
    slide.shapes.add_picture(str(ASSETS / "image5.png"), Cm(margin), Cm(0.3), height=Cm(2.7))
    title = add_textbox(slide, 10.5, 0.2, 52.1, 2.6)
    write_lines(
        title,
        [
            ("Multi-agent orchestration with private RAG for teaching", 26, True, DARK),
            ("Cloud OpenAI versus local LLMs (USFQ H200)", 22, True, USFQ_RED),
        ],
        after=3,
    )
    authors = add_textbox(slide, 10.5, 2.95, 52.1, 1.55)
    write_lines(
        authors,
        [
            ("David León Pilco  ·  Cristian David Chushig Muzo", 17, True, DARK),
            ("MMIA  ·  Universidad San Francisco de Quito USFQ", 15, False, GRAY),
        ],
        after=4,
    )

    # Take-home — below affiliation so MMIA line is fully visible
    y = 4.7
    add_sharp_rect(slide, margin, y, content_w, 1.2, ACCENT_DARK)
    strip = add_textbox(slide, margin + 0.35, y + 0.22, content_w - 0.7, 0.85)
    write_lines(
        strip,
        [
            (
                "TAKE-HOME: Private RAG + guardrails + Reflexion/HITL + Chroma → grounded agents on OpenAI and H200",
                18,
                True,
                WHITE,
            )
        ],
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
        after=0,
    )

    metrics = [
        ("22/22", "H200 checks", OK_GREEN),
        ("16/16", "OpenAI pipeline", BLUE),
        ("$5.48 → $0", "cloud → H200", CLOUD_ORANGE),
        ("0.98 vs 0.65", "GLM > qwen", ACCENT_DARK),
        ("Chroma", "self-learning", USFQ_RED),
    ]
    mw = (content_w - 0.3 * 4) / 5
    mx, my = margin, y + 1.4
    for value, label, color in metrics:
        add_rect(slide, mx, my, mw, 2.95, color)
        tb = add_textbox(slide, mx + 0.15, my + 0.35, mw - 0.3, 2.3)
        write_lines(
            tb,
            [(value, 26, True, WHITE), (label, 15, False, WHITE)],
            align=PP_ALIGN.CENTER,
            after=5,
        )
        mx += mw + 0.3

    # === PROBLEM | CONTRIBUTIONS ===
    y = 9.25
    col_w = (content_w - 0.45) / 2
    section_bar(slide, margin, y, col_w, "PROBLEM AND OBJECTIVE")
    intro = add_textbox(slide, margin + 0.3, y + 1.5, col_w - 0.55, 3.85)
    write_lines(
        intro,
        [
            ("LLMs invent beyond the course guide; cloud APIs add cost and privacy risk.", 19, False, DARK),
            ("Goal: private RAG + guardrails + Reflexion/HITL + safe SQL on OpenAI and H200.", 19, True, DARK),
        ],
        after=12,
    )
    section_bar(slide, margin + col_w + 0.45, y, col_w, "CONTRIBUTIONS")
    aportes = add_textbox(slide, margin + col_w + 0.7, y + 1.5, col_w - 0.55, 4.0)
    write_lines(
        aportes,
        [
            ("1. Private KB per account (JWT)", 18, False, DARK),
            ("2. Coverage guardrails before routing", 18, False, DARK),
            ("3. Exam Reflexion + teacher HITL", 18, False, DARK),
            ("4. Chroma cases + SQL memory", 18, False, DARK),
            ("5. SQL Agent: SELECT-only + AST", 18, False, DARK),
        ],
        after=8,
    )

    # === METHOD ===
    y = 14.9
    section_bar(slide, margin, y, content_w, "METHOD — F1 → F5")
    phases = [
        ("F1 Cost", "~$5.48\ncloud"),
        ("F2 Local", "14/14\nH200"),
        ("F3 OpenAI", "16/16\nPASS"),
        ("F4 SQL", "B ≈ 7.0\n+ memory"),
        ("F5 Scale", "22/22\n3 modules"),
    ]
    gap, aw = 0.28, 0.6
    usable = content_w - 4 * (gap + aw)
    bw = usable / 5
    bx, by, bh = margin, y + 1.5, 3.1
    for i, (t, body) in enumerate(phases):
        add_rect(slide, bx, by, bw, bh, LIGHT, line=USFQ_RED)
        ht = add_textbox(slide, bx + 0.1, by + 0.25, bw - 0.2, 0.85)
        write_lines(ht, [(t, 18, True, USFQ_RED)], align=PP_ALIGN.CENTER, after=0)
        bt = add_textbox(slide, bx + 0.1, by + 1.2, bw - 0.2, 1.7)
        write_lines(
            bt,
            [(ln, 16, False, DARK) for ln in body.split("\n")],
            align=PP_ALIGN.CENTER,
            after=4,
        )
        if i < 4:
            h_arrow(slide, bx + bw + 0.05, by + bh / 2 - 0.25, width=aw, height=0.5)
        bx += bw + gap + aw

    # === ARCHITECTURE ===
    y = 19.8
    section_bar(slide, margin, y, content_w, "ARCHITECTURE")
    arch_box_w = content_w - 0.2
    arch_box_h = 14.8
    aw, ah = picture_size_cm(
        ASSETS / "fig_arquitectura.png", width_cm=arch_box_w, height_cm=arch_box_h
    )
    add_rect(slide, margin, y + 1.45, content_w, ah + 0.28, LIGHT, line=SOFT)
    arch_left = margin + 0.1 + (arch_box_w - aw) / 2
    add_picture_ar(slide, ASSETS / "fig_arquitectura.png", arch_left, y + 1.55, width_cm=aw)
    arch_h = ah

    # === PROCESS ===
    y = y + 1.45 + arch_h + 0.4
    section_bar(slide, margin, y, content_w, "PROCESS — GUARDRAILS · REFLEXION · CHROMA")
    third = (content_w - 0.4) / 3
    panels = [
        ("fig_seq_tutor.png", margin),
        ("fig_seq_reflexion.png", margin + third + 0.2),
        ("fig_seq_sql.png", margin + 2 * (third + 0.2)),
    ]
    seq_inner_w = third - 0.26
    _, seq_h = picture_size_cm(ASSETS / "fig_seq_tutor.png", width_cm=seq_inner_w)
    for name, x in panels:
        add_rect(slide, x, y + 1.45, third, seq_h + 0.26, LIGHT, line=SOFT)
        add_picture_ar(slide, ASSETS / name, x + 0.13, y + 1.55, width_cm=seq_inner_w)

    # === RESULTS ===
    y = y + 1.45 + seq_h + 0.4
    section_bar(slide, margin, y, content_w, "RESULTS — OPENAI vs H200")
    dual_w = content_w * 0.60 - 0.2
    _, dual_h = picture_size_cm(ASSETS / "fig_results_dual.png", width_cm=dual_w)
    add_rect(slide, margin, y + 1.45, content_w * 0.60, dual_h + 0.22, LIGHT, line=SOFT)
    add_picture_ar(slide, ASSETS / "fig_results_dual.png", margin + 0.1, y + 1.55, width_cm=dual_w)

    rx = margin + content_w * 0.62
    rw = content_w * 0.38
    cost_w = rw - 0.2
    _, cost_h = picture_size_cm(ASSETS / "fig_coste_impacto.png", width_cm=cost_w)
    add_rect(slide, rx, y + 1.45, rw, cost_h + 0.22, LIGHT, line=SOFT)
    add_picture_ar(slide, ASSETS / "fig_coste_impacto.png", rx + 0.1, y + 1.55, width_cm=cost_w)

    table_top = y + 1.45 + max(dual_h, cost_h) + 0.35
    table = slide.shapes.add_table(6, 4, Cm(rx), Cm(table_top), Cm(rw), Cm(5.2)).table
    headers = ["Account", "Chunks", "OpenAI", "H200"]
    data = [
        ["Finance", "~1004", "9/9", "—"],
        ["Entrepren.", "242", "—", "7/7"],
        ["Legal", "291", "—", "7/7"],
        ["Leadership", "458", "—", "8/8"],
        ["Total", "991+", "9/9", "22/22"],
    ]
    each = rw / 4
    for i in range(4):
        table.columns[i].width = Cm(each)
    for j, h in enumerate(headers):
        set_cell(table.cell(0, j), h, size=14, bold=True, color=WHITE, fill=USFQ_RED)
    for i, row in enumerate(data, start=1):
        fill = LIGHT if i % 2 else WHITE
        if i == 5:
            fill = SOFT
        for j, val in enumerate(row):
            color = USFQ_RED if val == "22/22" else (
                OK_GREEN if val in ("9/9", "7/7", "8/8") else DARK
            )
            set_cell(
                table.cell(i, j),
                val,
                size=14,
                bold=(i == 5),
                color=color,
                fill=fill,
                align=PP_ALIGN.CENTER if j else PP_ALIGN.LEFT,
            )

    fy = max(table_top + 5.5, y + 1.45 + dual_h + 0.35)
    findings = [
        ("OpenAI", "Finance 9/9 · JWT pipeline 16/16"),
        ("Local H200", "3 accounts 22/22 · SQL ≈7.0"),
        ("Self-learning", "Chroma cases + SQL memory"),
        ("KB scale", "991+ chunks · $0 embed on H200"),
    ]
    fw = (content_w - 0.28 * 3) / 4
    fx = margin
    for head, body in findings:
        add_rect(slide, fx, fy, fw, 2.9, LIGHT, line=SOFT)
        tb = add_textbox(slide, fx + 0.2, fy + 0.3, fw - 0.4, 2.4)
        write_lines(tb, [(head, 18, True, USFQ_RED), (body, 16, False, DARK)], after=6)
        fx += fw + 0.28

    # === CONCLUSION ===
    y = fy + 3.15
    section_bar(slide, margin, y, content_w, "CONCLUSION")
    conc = add_textbox(slide, margin + 0.35, y + 1.5, content_w - 0.7, 2.5)
    write_lines(
        conc,
        [
            (
                "Same contracts on OpenAI and H200 keep answers inside the guide: 16/16 cloud, 22/22 H200, near-zero embed API cost.",
                18,
                False,
                DARK,
            ),
            (
                "Limit: pipeline checks, not an external judge.",
                16,
                False,
                GRAY,
            ),
        ],
        after=10,
    )

    y_ref = y + 4.2
    section_bar(slide, margin, y_ref, content_w, "REFERENCES", height=1.2)
    refs = add_textbox(slide, margin + 0.3, y_ref + 1.35, content_w - 0.6, 3.6)
    write_lines(
        refs,
        [
            ("[1] Yao et al., ReAct, ICLR 2023.  [2] Shinn et al., Reflexion, NeurIPS 2023.  [3] Cormack et al., RRF, SIGIR 2009.", 14, False, MUTED),
            ("[4] Chen et al., BGE M3, 2024.  [5] Zheng et al., LLM-as-a-judge, 2023.  [6] LangChain Guardrails, 2025.  [7–8] Ramos 2015; Aveleyra 2025.", 14, False, MUTED),
        ],
        after=8,
    )

    footer_path = ASSETS / "footer_band.png"
    _, footer_h = picture_size_cm(footer_path, width_cm=W_CM)
    footer_top = 90.0 - footer_h
    add_picture_ar(slide, footer_path, 0, footer_top, width_cm=W_CM)
    footer = add_textbox(slide, margin, min(87.3, footer_top + footer_h * 0.35), content_w, 1.15)
    write_lines(
        footer,
        [("MMIA / MSDS Symposium  ·  64 × 90 cm  ·  USFQ Graduate School", 15, True, WHITE)],
        align=PP_ALIGN.CENTER,
        after=0,
    )

    prs.save(OUT)
    print(f"Wrote {OUT}")
    print(f"Size cm: {prs.slide_width/914400*2.54:.3f} × {prs.slide_height/914400*2.54:.3f}")


if __name__ == "__main__":
    build()
