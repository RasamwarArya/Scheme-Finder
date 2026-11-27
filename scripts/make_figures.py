"""Generate the figures used in the final report."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
FIGS = ROOT / "docs" / "figures"
FIGS.mkdir(parents=True, exist_ok=True)

GREEN = "#0f5132"
GREEN2 = "#1c7d52"
GREEN_L = "#e6f4ec"
SAFF = "#f0a202"
INK = "#14201a"
MUTED = "#6b7a74"
RED = "#b3261e"
BLUE = "#2166ac"
GREY = "#8a9a93"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.edgecolor": MUTED,
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "figure.dpi": 200,
    "savefig.dpi": 200,
})


def box(ax, x, y, w, h, text, fc="#ffffff", ec=GREEN, tc=INK, size=8.5, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.02",
                                fc=fc, ec=ec, lw=1.3, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size,
            color=tc, zorder=3, fontweight="bold" if bold else "normal", linespacing=1.45)


def arrow(ax, x1, y1, x2, y2, color=GREEN2, style="-|>", lw=1.3, ls="-"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=11,
                                 color=color, lw=lw, linestyle=ls, zorder=1,
                                 shrinkA=1, shrinkB=1))


# ---------------------------------------------------------------- Figure 1
def fig_architecture():
    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.set_xlim(0, 100); ax.set_ylim(0, 56); ax.axis("off")

    ax.text(50, 53, "System Architecture of the Scheme Finder",
            ha="center", fontsize=13, fontweight="bold", color=GREEN)
    ax.text(50, 50, "Layer 1 — input and speech   |   Layer 2 — understanding   |   "
            "Layer 3 — verified decision   |   Layer 4 — delivery",
            ha="center", fontsize=8.5, color=MUTED)

    # layer 1
    box(ax, 3, 35, 20, 11, "Voice input\n(faster-whisper, offline)", fc=GREEN_L, size=8)
    box(ax, 3, 21, 20, 11, "Typed input\nTelugu / English", fc=GREEN_L, size=8)
    box(ax, 3, 7, 20, 11, "Browser Web Speech API\n(static site)", fc=GREEN_L, size=8)

    # layer 2
    box(ax, 30, 35, 21, 11, "NVIDIA NIM — fast model\nnemotron-3.5-bolt-e4b\n(0.9 s)",
        fc="#fff4dc", ec=SAFF, size=7.6)
    box(ax, 30, 21, 21, 11, "Profile extraction\nage, gender, state, caste,\noccupation, land, income",
        fc="#fff4dc", ec=SAFF, size=7.6)
    box(ax, 30, 7, 21, 11, "Local fallback\nrule-based parsing\n(no key required)",
        fc="#fff4dc", ec=SAFF, size=7.6)

    # layer 3
    box(ax, 58, 26, 22, 20,
        "RULE ENGINE\ncore/eligibility.py\n\n• state check\n• age bounds per group\n"
        "• family / individual\n• demographic restriction\n\nno LLM · no network",
        fc="#ffffff", ec=RED, size=7.6, bold=False)
    box(ax, 58, 7, 22, 13, "Scheme corpus\ndata/schemes.json\n18 schemes · en + te\n"
        "government API Setu", fc=GREEN_L, size=7.6)

    # layer 4
    box(ax, 86, 38, 12, 9, "Web app\nFastAPI + static", fc=GREEN_L, size=8)
    box(ax, 86, 26, 12, 9, "Streamlit\ndemo UI", fc=GREEN_L, size=8)
    box(ax, 86, 14, 12, 9, "gTTS\nvoice out", fc=GREEN_L, size=8)
    box(ax, 86, 3, 12, 9, "NVIDIA NIM\nquality model\nre-wording", fc="#fff4dc", ec=SAFF, size=7)

    arrow(ax, 23, 40.5, 30, 40.5)
    arrow(ax, 23, 26.5, 30, 26.5)
    arrow(ax, 23, 12.5, 30, 12.5)
    arrow(ax, 51, 40.5, 58, 38)
    arrow(ax, 51, 26.5, 58, 34)
    arrow(ax, 51, 12.5, 58, 30)
    arrow(ax, 80, 36, 86, 42)
    arrow(ax, 80, 33, 86, 30)
    arrow(ax, 80, 30, 86, 18)
    arrow(ax, 80, 27, 86, 7)
    arrow(ax, 69, 20, 69, 26, color=GREY, ls="--")
    ax.text(70.5, 22.5, "rules + facts", fontsize=7, color=MUTED)

    ax.text(50, 0.5, "The LLM never enters the decision path — it only understands the user "
            "and re-words verified government facts.",
            ha="center", fontsize=8, color=RED, style="italic")

    fig.tight_layout()
    fig.savefig(FIGS / "fig-architecture.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- Figure 2
def fig_flow():
    fig, ax = plt.subplots(figsize=(10.5, 6.6))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    ax.text(50, 97, "Proposed Methodology — end-to-end flow", ha="center",
            fontsize=12.5, fontweight="bold", color=GREEN)

    steps = [
        ("User voice input\n(Telugu / English)", GREEN_L, GREEN),
        ("Speech-to-Text\nfaster-whisper (offline)", GREEN_L, GREEN),
        ("Profile extraction\nNVIDIA NIM fast model", "#fff4dc", SAFF),
        ("Scheme database matching\nRULE ENGINE over government rules", "#ffffff", RED),
        ("Result: MATCH / UNKNOWN / INELIGIBLE\nwith the reason for each", GREEN_L, GREEN),
        ("LLM re-wording of verified facts\n+ gTTS voice output", "#fff4dc", SAFF),
        ("Display + documents + apply steps\n+ official portal link", GREEN_L, GREEN),
    ]
    x = 30
    w, h = 40, 9
    y = 86
    for i, (text, fc, ec) in enumerate(steps):
        box(ax, x, y, w, h, text, fc=fc, ec=ec, size=8.2)
        if i < len(steps) - 1:
            arrow(ax, x + w / 2, y, x + w / 2, y - 4.6)
        y -= 13.2

    box(ax, 4, 74, 22, 13,
        "Government source\nmyScheme API Setu\n5,204 schemes indexed\n18 in our corpus",
        fc="#f2f5f3", ec=GREY, size=7.6)
    arrow(ax, 26, 80.5, 30, 78.5, color=GREY, ls="--")
    arrow(ax, 26, 78, 30, 44.5, color=GREY, ls="--")
    ax.text(27.4, 60, "eligibility rules\n+ bilingual text", fontsize=7, color=MUTED)

    box(ax, 74, 30, 22, 13,
        "Future scope\n• new-scheme alerts\n• more languages\n• district-level\n  scheme coverage",
        fc="#f2f5f3", ec=GREY, size=7.6)
    arrow(ax, 70, 33, 74, 36, color=GREY, ls="--")

    fig.tight_layout()
    fig.savefig(FIGS / "fig-flow.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- Figure 3
def fig_benchmark():
    data = [
        ("nemotron-3.5-bolt-e4b", 0.9, "usable", GREEN2),
        ("nemotron-3-nano-omni", 3.6, "garbled", RED),
        ("minimax-m3.1-flash", 27.4, "accurate", BLUE),
        ("laguna-xs-2.1", 22.6, "wrong facts", RED),
        ("step-5-preview", 1.3, "ok", GREEN2),
        ("poolside/laguna-xs-2.1", 0.3, "wrong facts", RED),
    ]
    names = [d[0] for d in data]
    secs = [d[1] for d in data]
    verdict = [d[2] for d in data]
    colours = [d[3] for d in data]

    fig, ax = plt.subplots(figsize=(9.6, 4.6))
    y = range(len(names))
    bars = ax.barh(list(y), secs, color=colours, alpha=0.85, height=0.6)
    ax.set_yticks(list(y)); ax.set_yticklabels(names, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Response time (seconds) — same Telugu task", fontsize=9)
    ax.set_xscale("symlog", linthresh=1)
    ax.grid(axis="x", alpha=0.25)
    for b, s, v in zip(bars, secs, verdict):
        ax.text(b.get_width() + 0.15, b.get_y() + b.get_height() / 2,
                f"{s}s  ({v})", va="center", fontsize=7.6, color=INK)
    ax.set_title("NVIDIA NIM model benchmark — latency and factual safety",
                 fontsize=11, fontweight="bold", color=GREEN, pad=12)
    fig.tight_layout()
    fig.savefig(FIGS / "fig-benchmark.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- Figure 4
def fig_corpus():
    recs = json.loads((ROOT / "data" / "schemes.json").read_text(encoding="utf-8"))
    telangana = [r for r in recs if r["level"] == "state"]
    central = [r for r in recs if r["level"] == "central"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.4),
                                   gridspec_kw={"width_ratios": [1, 1.25]})

    vals = [len(telangana), len(central)]
    labels = ["Telangana\n(state)", "Central\n(applies in Telangana)"]
    ax1.bar(labels, vals, color=[GREEN2, SAFF], width=0.55)
    for i, v in enumerate(vals):
        ax1.text(i, v + 0.15, str(v), ha="center", fontsize=10, fontweight="bold")
    ax1.set_ylabel("schemes", fontsize=9)
    ax1.set_title("Corpus composition", fontsize=10.5, fontweight="bold", color=GREEN)
    ax1.set_ylim(0, max(vals) + 2)
    ax1.spines[["top", "right"]].set_visible(False)

    cats = {}
    for r in recs:
        for c in (r.get("category") or "Uncategorised").split(","):
            cats[c.strip()] = cats.get(c.strip(), 0) + 1
    top = sorted(cats.items(), key=lambda kv: -kv[1])[:8][::-1]
    ax2.barh([t[0][:34] for t in top], [t[1] for t in top], color=GREEN2, height=0.62)
    ax2.set_title("Schemes by government category", fontsize=10.5, fontweight="bold", color=GREEN)
    ax2.set_xlabel("schemes", fontsize=9)
    ax2.spines[["top", "right"]].set_visible(False)
    for i, (_, v) in enumerate(top):
        ax2.text(v + 0.08, i, str(v), va="center", fontsize=8)

    fig.tight_layout()
    fig.savefig(FIGS / "fig-corpus.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- Figure 5
def fig_tests():
    fig, ax = plt.subplots(figsize=(9.2, 4.2))
    groups = [
        ("Corpus integrity", 8, GREEN2),
        ("State rule", 3, GREEN2),
        ("Age rule", 4, GREEN2),
        ("Unknown is not a no", 3, BLUE),
        ("Scheme-for rule", 3, BLUE),
        ("Demographic restriction", 4, BLUE),
        ("Gender from source text", 4, SAFF),
        ("Matching and ranking", 6, GREEN2),
        ("Engine purity", 8, GREEN),
    ]
    names = [g[0] for g in groups]
    counts = [g[1] for g in groups]
    colours = [g[2] for g in groups]
    ax.barh(names[::-1], counts[::-1], color=colours[::-1], height=0.62)
    for i, v in enumerate(counts[::-1]):
        ax.text(v + 0.1, i, str(v), va="center", fontsize=8.5)
    ax.set_xlabel("assertions", fontsize=9)
    ax.set_title(f"Rule-engine test suite — {sum(counts)} assertions, all passing",
                 fontsize=11, fontweight="bold", color=GREEN, pad=10)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIGS / "fig-tests.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    fig_architecture(); print("fig-architecture.png")
    fig_flow(); print("fig-flow.png")
    fig_benchmark(); print("fig-benchmark.png")
    fig_corpus(); print("fig-corpus.png")
    fig_tests(); print("fig-tests.png")
    print("figures written to", FIGS)
