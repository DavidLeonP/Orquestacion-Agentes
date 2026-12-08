#!/usr/bin/env python3
"""Poster diagrams — large sans-serif labels, lean wording."""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from PIL import Image

ASSETS = Path(__file__).resolve().parent / "assets"
ASSETS.mkdir(exist_ok=True)

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica Neue", "Helvetica", "DejaVu Sans"],
    "axes.unicode_minus": False,
})

UI, ORCH, AGENT, RAG, DB = "#D6EAF8", "#D5F5E3", "#FDEBD0", "#E8DAEF", "#D5D8DC"
MEM = "#FCE4EC"
EDGE, RED, WHITE, DARK = "#1A1A1A", "#B41E1E", "#FFFFFF", "#1A1A1A"
FONT = "Arial"


def _box(ax, x, y, w, h, text, facecolor, *, fontsize=17, weight="bold"):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            linewidth=2.2, edgecolor=EDGE, facecolor=facecolor,
        )
    )
    ax.text(
        x + w / 2, y + h / 2, text, ha="center", va="center",
        fontsize=fontsize, fontweight=weight, color=DARK, fontfamily=FONT, linespacing=1.2,
    )


def _arrow(ax, p1, p2, text=None, *, fontsize=14, color=EDGE):
    ax.add_patch(
        FancyArrowPatch(
            p1, p2, arrowstyle="-|>", mutation_scale=18, linewidth=2.4, color=color,
        )
    )
    if text:
        ax.text(
            (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 + 0.14, text,
            ha="center", va="bottom", fontsize=fontsize, fontweight="bold",
            color=color, fontfamily=FONT,
            bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.96),
        )


def render_architecture(path: Path):
    fig, ax = plt.subplots(figsize=(26, 7.0), dpi=280)
    ax.set_xlim(0, 26)
    ax.set_ylim(0, 7.0)
    ax.axis("off")
    ax.set_title(
        "Teaching path  |  Control  |  SQL / models",
        fontsize=22, fontweight="bold", pad=8, color=DARK, fontfamily=FONT,
    )

    ax.add_patch(Rectangle((0.25, 0.35), 11.3, 6.15, facecolor=UI, edgecolor="none", alpha=0.16))
    ax.add_patch(Rectangle((11.7, 0.35), 6.1, 6.15, facecolor=ORCH, edgecolor="none", alpha=0.16))
    ax.add_patch(Rectangle((18.0, 0.35), 7.7, 6.15, facecolor=AGENT, edgecolor="none", alpha=0.12))
    for x, lab in [(5.9, "TEACHING"), (14.75, "CONTROL"), (21.85, "SQL / MODELS")]:
        ax.text(x, 6.65, lab, ha="center", fontsize=16, fontweight="bold", color=EDGE, fontfamily=FONT)

    bh = 0.85
    y_user, y_api, y_orch, y_agents, y_data, y_mem = 5.55, 4.5, 3.45, 2.2, 1.2, 0.38

    _box(ax, 0.5, y_user, 5.0, bh, "Teacher / Student", UI, fontsize=16)
    _box(ax, 5.9, y_user, 5.0, bh, "Streamlit UI", UI, fontsize=16)
    _arrow(ax, (5.5, y_user + 0.42), (5.9, y_user + 0.42))
    _box(ax, 2.4, y_api, 6.8, bh, "FastAPI + JWT", UI, fontsize=16)
    _arrow(ax, (8.4, y_user), (5.8, y_api + bh), "HTTP", fontsize=13)
    _box(ax, 2.4, y_orch, 6.8, bh, "LangGraph orchestrator", ORCH, fontsize=16)
    _arrow(ax, (5.8, y_api), (5.8, y_orch + bh), "request", fontsize=13)

    ag_w = 2.55
    ag_xs = [0.45, 3.25, 6.05, 8.85]
    for x, lab in zip(ag_xs, ["Curriculum", "Exam +\nReflexion", "Rubric", "Tutor"]):
        _box(ax, x, y_agents, ag_w, 0.95, lab, AGENT, fontsize=14)
    ax.plot([5.8, 5.8], [y_orch, y_orch - 0.12], color=EDGE, lw=2.2)
    ax.plot([ag_xs[0] + ag_w / 2, ag_xs[-1] + ag_w / 2], [y_orch - 0.12, y_orch - 0.12], color=EDGE, lw=2.2)
    for x in ag_xs:
        ax.annotate(
            "", xy=(x + ag_w / 2, y_agents + 0.95), xytext=(x + ag_w / 2, y_orch - 0.12),
            arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=2.0, mutation_scale=14),
        )
    ax.text(5.8, y_orch - 0.32, "route", ha="center", fontsize=13, fontweight="bold", fontfamily=FONT)

    _box(ax, 0.5, y_data, 5.1, 0.85, "Hybrid RAG (BM25+Chroma)", RAG, fontsize=14)
    _box(ax, 5.95, y_data, 5.1, 0.85, "MySQL + Chroma KB", DB, fontsize=14)
    _arrow(ax, (3.0, y_agents), (3.0, y_data + 0.85), "retrieve", fontsize=13)

    _box(ax, 0.5, y_mem, 5.1, 0.72, "Exam lessons", MEM, fontsize=14)
    _box(ax, 5.95, y_mem, 5.1, 0.72, "Chroma cases ← HITL", MEM, fontsize=14)
    _arrow(ax, (4.5, y_agents), (3.0, y_mem + 0.72), "Reflexion", fontsize=13, color=RED)
    _arrow(ax, (4.5, y_agents), (8.5, y_mem + 0.72), "archive", fontsize=13, color=RED)

    _box(ax, 12.0, y_user, 5.5, bh, "HITL approve", UI, fontsize=15)
    _box(ax, 12.0, y_api, 5.5, bh, "Coverage guardrail", ORCH, fontsize=15)
    _box(ax, 12.0, y_orch, 5.5, bh, "DecisionRouter", ORCH, fontsize=15)
    _box(ax, 12.0, y_agents, 5.5, 0.95, "fuera_contexto", MEM, fontsize=15)
    _arrow(ax, (9.2, y_api + 0.42), (12.0, y_api + 0.42), "check", fontsize=12)
    _arrow(ax, (14.75, y_api), (14.75, y_orch + bh), "OK", fontsize=14)
    _arrow(ax, (12.0, y_orch + 0.42), (9.2, y_orch + 0.42), "skills", fontsize=12)
    ax.plot([17.5, 17.85], [y_api + 0.42, y_api + 0.42], color=RED, lw=2.2)
    ax.plot([17.85, 17.85], [y_api + 0.42, y_agents + 0.47], color=RED, lw=2.2)
    ax.annotate(
        "", xy=(17.5, y_agents + 0.47), xytext=(17.85, y_agents + 0.47),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=2.2, mutation_scale=14),
    )
    ax.text(18.05, (y_api + y_agents) / 2 + 0.45, "FAIL", fontsize=13, fontweight="bold",
            color=RED, fontfamily=FONT)
    ax.plot([14.75, 14.75], [y_user, y_mem + 0.36], color=RED, lw=2.0)
    ax.annotate(
        "", xy=(11.05, y_mem + 0.36), xytext=(14.75, y_mem + 0.36),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=2.0, mutation_scale=14),
    )
    ax.text(12.9, y_mem + 0.52, "approve", fontsize=12, fontweight="bold", color=RED, fontfamily=FONT)

    _box(ax, 18.3, y_user, 7.2, bh, "Registry · OpenAI ↔ H200", AGENT, fontsize=15)
    _box(ax, 18.3, y_api, 7.2, bh, "SQL path (if OK)", ORCH, fontsize=15)
    _box(ax, 18.3, y_orch, 7.2, bh, "SQL Agent · SELECT+AST", ORCH, fontsize=15)
    _box(ax, 18.3, y_agents, 7.2, 0.95, "Academic DB (RO)", DB, fontsize=15)
    _box(ax, 18.3, y_data, 7.2, 0.85, "Chroma SQL memory", MEM, fontsize=14)
    _box(ax, 18.3, y_mem, 7.2, 0.72, "MySQL history", DB, fontsize=14)

    _arrow(ax, (17.5, y_api + 0.42), (18.3, y_api + 0.42), "OK", fontsize=13)
    cx = 21.9
    _arrow(ax, (cx, y_user), (cx, y_api + bh), "models", fontsize=12)
    _arrow(ax, (cx, y_api), (cx, y_orch + bh))
    _arrow(ax, (cx, y_orch), (cx, y_agents + 0.95), "SELECT", fontsize=13)
    _arrow(ax, (cx, y_agents), (cx, y_data + 0.85), "memory", fontsize=12, color=RED)
    _arrow(ax, (cx, y_data), (cx, y_mem + 0.72))

    ax.text(
        13.0, 0.08,
        "JWT isolation  ·  Same contracts on OpenAI and H200",
        ha="center", fontsize=14, style="italic", color=EDGE, fontfamily=FONT,
    )
    fig.tight_layout(pad=0.25)
    fig.savefig(path, dpi=280, bbox_inches="tight", facecolor=WHITE, pad_inches=0.1)
    plt.close(fig)
    print("wrote", path)


def _v_arrow(ax, x, y1, y2, *, color=EDGE):
    ax.annotate(
        "",
        xy=(x, y2),
        xytext=(x, y1),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=2.4, mutation_scale=16),
    )


def render_sequence(path: Path, *, kind: str):
    """Architecture-style flow panels (not UML lifelines) for poster readability."""
    # Same visual language as architecture: tinted columns, large boxes, orthogonal arrows
    if kind == "tutor":
        title = "A) Guardrails + Tutor"
        cols = [
            ("INPUT", UI, [
                (UI, "Client"),
                (UI, "FastAPI + JWT"),
            ]),
            ("CONTROL", ORCH, [
                (ORCH, "Coverage\nguardrail"),
                (MEM, "FAIL → refuse\nfuera_contexto"),
            ]),
            ("ANSWER", AGENT, [
                (ORCH, "Orch. → Tutor"),
                (RAG, "Hybrid RAG"),
                (AGENT, "Grounded answer"),
            ]),
        ]
        links = [
            ((0, 1), (1, 0), "check", EDGE),
            ((1, 0), (2, 0), "OK", EDGE),
            ((1, 0), (1, 1), "FAIL", RED),
        ]
        note = "OK path: Tutor retrieves evidence from RAG"
    elif kind == "reflexion":
        title = "B) Reflexion + HITL"
        cols = [
            ("GENERATE", UI, [
                (UI, "Teacher"),
                (AGENT, "Exam Gen"),
            ]),
            ("VALIDATE", ORCH, [
                (ORCH, "Rules check"),
                (RAG, "Rubric Agent"),
            ]),
            ("LEARN", MEM, [
                (MEM, "Reflexion lesson\n→ repair"),
                (UI, "HITL approve"),
                (MEM, "Chroma casos_*"),
            ]),
        ]
        links = [
            ((0, 1), (1, 0), "validate", EDGE),
            ((1, 1), (2, 0), "reject", RED),
            ((1, 1), (2, 1), "pass", EDGE),
        ]
        note = "Approved exams archive to Chroma memory"
    else:
        title = "C) SQL + AST + memory"
        cols = [
            ("ASK", UI, [
                (UI, "Teacher"),
                (ORCH, "SQL Agent"),
            ]),
            ("BUILD", AGENT, [
                (DB, "Schema + recall"),
                (AGENT, "Propose SELECT"),
            ]),
            ("RUN", DB, [
                (ORCH, "AST → execute"),
                (DB, "Academic DB"),
                (MEM, "Chroma SQL mem"),
            ]),
        ]
        links = [
            ((0, 1), (1, 0), "load", EDGE),
            ((1, 1), (2, 0), "SELECT", EDGE),
            ((2, 1), (2, 2), "archive", RED),
        ]
        note = "Clarifications reinjected on next queries"

    fig, ax = plt.subplots(figsize=(12.8, 6.6), dpi=280)
    W, H = 12.8, 6.6
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    ax.set_title(title, fontsize=20, fontweight="bold", pad=8, fontfamily=FONT)

    n_cols = 3
    gap = 0.3
    left = 0.35
    usable = W - left - 0.35
    cw = (usable - 2 * gap) / n_cols
    col_top, col_bot = 5.65, 0.55
    col_h = col_top - col_bot

    centers = []
    for ci, (lab, tint, steps) in enumerate(cols):
        x0 = left + ci * (cw + gap)
        ax.add_patch(Rectangle((x0, col_bot), cw, col_h, facecolor=tint, edgecolor="none", alpha=0.18))
        ax.text(x0 + cw / 2, col_top + 0.2, lab, ha="center", fontsize=14, fontweight="bold",
                color=EDGE, fontfamily=FONT)

        n = len(steps)
        bh = 1.0 if n <= 2 else 0.9
        top_y = col_top - 0.18 - bh
        bot_y = col_bot + 0.22
        ys = [top_y] if n == 1 else [top_y - i * (top_y - bot_y) / (n - 1) for i in range(n)]

        col_centers = []
        for si, (fc, text) in enumerate(steps):
            bx = x0 + 0.2
            bw = cw - 0.4
            by = ys[si]
            _box(ax, bx, by, bw, bh, text, fc, fontsize=15)
            col_centers.append((bx + bw / 2, by + bh / 2))
            if si < n - 1:
                arrow_color = RED if (kind == "tutor" and ci == 1 and si == 0) else EDGE
                _v_arrow(ax, bx + bw / 2, by, ys[si + 1] + bh, color=arrow_color)
        centers.append(col_centers)

    for (c1, s1), (c2, s2), label, color in links:
        if c1 == c2:
            continue
        x1, y1 = centers[c1][s1]
        x2, y2 = centers[c2][s2]
        # stop at box edges for cleaner look
        if x2 > x1:
            x1e, x2e = x1 + (cw - 0.4) / 2 - 0.02, x2 - (cw - 0.4) / 2 + 0.02
        else:
            x1e, x2e = x1 - (cw - 0.4) / 2 + 0.02, x2 + (cw - 0.4) / 2 - 0.02
        mid_x = (x1e + x2e) / 2
        if abs(y1 - y2) < 0.2:
            ax.annotate(
                "", xy=(x2e, y2), xytext=(x1e, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2.4, mutation_scale=16),
            )
            tx, ty = mid_x, y1 + 0.24
        else:
            ax.plot([x1e, mid_x], [y1, y1], color=color, lw=2.4)
            ax.plot([mid_x, mid_x], [y1, y2], color=color, lw=2.4)
            ax.annotate(
                "", xy=(x2e, y2), xytext=(mid_x, y2),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2.4, mutation_scale=16),
            )
            tx, ty = mid_x, (y1 + y2) / 2
        if label:
            ax.text(
                tx, ty, label, ha="center", va="center", fontsize=13, fontweight="bold",
                color=color, fontfamily=FONT,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.96),
            )

    ax.text(W / 2, 0.18, note, ha="center", fontsize=13, style="italic", color=EDGE, fontfamily=FONT)

    fig.tight_layout(pad=0.25)
    fig.savefig(path, dpi=280, bbox_inches="tight", facecolor=WHITE, pad_inches=0.08)
    plt.close(fig)
    print("wrote", path)


def render_results_dual(path: Path):
    fig, axes = plt.subplots(1, 2, figsize=(18.0, 5.0), dpi=280)
    fig.suptitle(
        "OpenAI cloud vs local USFQ H200",
        fontsize=20, fontweight="bold", y=0.98, fontfamily=FONT,
    )
    left = [
        ("F1 Cost", "ASR + embed ≈ $5.48 API"),
        ("F3 Cloud", "16/16 PASS · out-of-scope refused"),
        ("F4 SQL", "Score ≈ 7.0 · top-10 in 11 s"),
        ("Learning", "Chroma SQL clarifications"),
    ]
    right = [
        ("F2 Local", "14/14 smoke · GLM 0.98 > qwen"),
        ("F2 Design", "Fewer tools for weaker models"),
        ("F5 Scale", "991 chunks · 22/22 · $0 embed"),
        ("Learning", "Exam cases → Chroma"),
    ]
    for ax, title, items, color in [
        (axes[0], "OpenAI (cloud)", left, "#A84B1A"),
        (axes[1], "Local H200", right, "#1F6B3A"),
    ]:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        ax.set_title(title, fontsize=17, fontweight="bold", color=color, pad=6, fontfamily=FONT)
        y = 8.5
        for head, body in items:
            ax.add_patch(
                FancyBboxPatch(
                    (0.3, y - 1.7), 9.4, 1.85,
                    boxstyle="round,pad=0.02,rounding_size=0.08",
                    linewidth=2.0, edgecolor=color, facecolor="#FAFAFA",
                )
            )
            ax.text(0.55, y - 0.28, head, fontsize=16, fontweight="bold", color=color,
                    va="top", fontfamily=FONT)
            ax.text(0.55, y - 0.95, body, fontsize=15, color=DARK, va="top", fontfamily=FONT)
            y -= 2.1
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(path, dpi=280, bbox_inches="tight", facecolor=WHITE, pad_inches=0.08)
    plt.close(fig)
    print("wrote", path)


def render_cost_impact(path: Path):
    """Four teacher accounts: OpenAI vs local H200 pipeline checks (real study tracks)."""
    fig, ax = plt.subplots(figsize=(8.4, 4.4), dpi=280)

    accounts = ["Finance", "Entrepren.", "Legal", "Leadership"]
    # OpenAI: Finance agent review on indexed module (revision-implementacion, 9/9).
    # Emp/Legal/Lead were not re-run on cloud_openai in F5.
    openai_checks = [9, 0, 0, 0]
    # Local H200 campaign (evaluacion-modulos): Emp 7/7, Legal 7/7, Lead 8/8.
    # Finance omitted from F5 (already reviewed with video+PDF on OpenAI track).
    local_checks = [0, 7, 7, 8]
    chunks = [1004, 242, 291, 458]  # Finance ≈ dry-run; others measured

    x = list(range(len(accounts)))
    w = 0.36
    c_openai, c_local = "#A84B1A", "#1F6B3A"

    bars_o = ax.bar(
        [i - w / 2 for i in x], openai_checks, width=w,
        color=c_openai, edgecolor=EDGE, linewidth=1.2, label="OpenAI (gpt-4o-mini)",
    )
    bars_l = ax.bar(
        [i + w / 2 for i in x], local_checks, width=w,
        color=c_local, edgecolor=EDGE, linewidth=1.2, label="Local H200 (qwen2.5)",
    )

    for bar, v in zip(bars_o, openai_checks):
        if v:
            ax.text(bar.get_x() + bar.get_width() / 2, v + 0.15, str(v),
                    ha="center", fontsize=14, fontweight="bold", fontfamily=FONT, color=c_openai)
        else:
            ax.text(bar.get_x() + bar.get_width() / 2, 0.25, "—",
                    ha="center", fontsize=13, fontfamily=FONT, color="#888888")
    for bar, v in zip(bars_l, local_checks):
        if v:
            ax.text(bar.get_x() + bar.get_width() / 2, v + 0.15, str(v),
                    ha="center", fontsize=14, fontweight="bold", fontfamily=FONT, color=c_local)
        else:
            ax.text(bar.get_x() + bar.get_width() / 2, 0.25, "—",
                    ha="center", fontsize=13, fontfamily=FONT, color="#888888")

    # Chunk labels under account names (KB scale / usage)
    ax.set_xticks(x)
    ax.set_xticklabels(
        [f"{a}\n{c} chunks" for a, c in zip(accounts, chunks)],
        fontsize=12, fontfamily=FONT,
    )
    ax.set_ylabel("Pipeline checks OK", fontsize=14, fontweight="bold", fontfamily=FONT)
    ax.set_title("Four accounts — OpenAI vs local H200", fontsize=16, fontweight="bold", fontfamily=FONT)
    ax.set_ylim(0, 11)
    ax.legend(fontsize=11, frameon=False, loc="upper right")
    for label in ax.get_yticklabels():
        label.set_fontfamily(FONT)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.text(
        0.5, -0.22,
        "Finance: OpenAI agent review  ·  Emp/Legal/Lead: H200 campaign 22/22",
        transform=ax.transAxes, ha="center", fontsize=11, style="italic",
        color=EDGE, fontfamily=FONT,
    )
    fig.tight_layout()
    fig.savefig(path, dpi=280, bbox_inches="tight", facecolor=WHITE, pad_inches=0.08)
    plt.close(fig)
    print("wrote", path)


def render_footer_band(path: Path):
    src = ASSETS / "image3.png"
    im = Image.open(src).convert("RGBA")
    tw, th = im.size
    target_ar = 64.0 / 3.5
    crop_h = max(1, int(tw / target_ar))
    if crop_h > th:
        band = Image.new("RGBA", (tw, crop_h), (40, 40, 40, 255))
        band.paste(im, (0, (crop_h - th) // 2))
    else:
        top = max(0, th - crop_h)
        band = im.crop((0, top, tw, top + crop_h))
    band.save(path)
    print("wrote", path)


def main():
    render_architecture(ASSETS / "fig_arquitectura.png")
    render_sequence(ASSETS / "fig_seq_tutor.png", kind="tutor")
    render_sequence(ASSETS / "fig_seq_reflexion.png", kind="reflexion")
    render_sequence(ASSETS / "fig_seq_sql.png", kind="sql")
    render_results_dual(ASSETS / "fig_results_dual.png")
    render_cost_impact(ASSETS / "fig_coste_impacto.png")
    render_footer_band(ASSETS / "footer_band.png")


if __name__ == "__main__":
    main()
