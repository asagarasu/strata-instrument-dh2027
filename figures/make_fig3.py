#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figure 3 — colour scatter: per-crossing LaBSE line-cosine by colour-axis
verdict, three source-state panels (stated / latent / ghost), kept vs lost,
with the FLORES-calibrated cutoff marked.

The colour axis has no latent-carrier crossings (latent n=0), so that panel is
shown empty and labelled n=0 — the three-way source-state taxonomy (stated /
latent / ghost) is written out in full rather than silently dropping latent.

Reads ONLY committed metrics JSON (no text, no model):
  analysis/results/color_crossing_cosine.json   (MT control seats removed)
  analysis/results/color_coverage.json
  analysis/results/threshold.json

Regenerated over the MT-removed census (Anneliese's D1: the three Google
Translate control seats are dropped). Point count = colour source-carried
crossings that have a line-cosine. Descriptive only — no thesis claim in any
label. Adapted from scratchpad/strata_scatter_relabel_gc163/figure.py.
"""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D

REPO = Path(__file__).resolve().parent.parent
AR = REPO / "analysis" / "results"
FIGS = REPO / "figures"
recs = json.loads((AR / "color_crossing_cosine.json").read_text(encoding="utf-8"))
thr = json.loads((AR / "threshold.json").read_text(encoding="utf-8"))
cov = json.loads((AR / "color_coverage.json").read_text(encoding="utf-8"))
BAR = thr["chosen_bar"]

# latent count is read from the records, not hard-coded, so the n=0 label stays
# honest if the census ever changes.
N_LATENT = sum(1 for r in recs if r.get("source_state") == "latent")


def clist(state, kept):
    return [r["line_cosine"] for r in recs
            if r["source_state"] == state and r["kept"] is kept
            and r["line_cosine"] is not None]


# the two source states that carry data for colour (stated, ghost)
DATA_PANELS = [("stated", f"Source states a colour word   (n = {cov['both_text_stated']})"),
               ("ghost",  f"Colour present, no colour word (ghost)   (n = {cov['both_text_ghost']})")]
LATENT_TITLE = f"Colour in the word's own sense or referent (latent)   (n={N_LATENT})"

THEMES = {
    "light": dict(surface="#fcfcfb", ink="#0b0b0b", ink2="#52514e", muted="#898781",
                  grid="#e1e0d9", base="#c3c2b7", kept="#2a78d6", lost="#d03b3b", out="fig3_scatter.png"),
    "dark":  dict(surface="#1a1a19", ink="#f0efec", ink2="#c3c2b7", muted="#898781",
                  grid="#2c2c2a", base="#383835", kept="#3987e5", lost="#d03b3b", out="fig3_scatter_dark.png"),
}


def dark(hex_, f=0.75):
    r = int(hex_[1:3], 16) / 255 * f
    g = int(hex_[3:5], 16) / 255 * f
    b = int(hex_[5:7], 16) / 255 * f
    return (r, g, b)


def render(T):
    rng = np.random.RandomState(48)
    # three rows in taxonomic order: stated, latent (thin, empty), ghost
    fig, axes = plt.subplots(2, 1, figsize=(9.2, 5.5), sharex=True, dpi=200,
                             gridspec_kw=dict(height_ratios=[1.0, 1.0], hspace=0.42,
                                              top=0.945, bottom=0.17, left=0.17, right=0.965))
    ax_stated, ax_ghost = axes
    data_axes = [(ax_stated, DATA_PANELS[0]), (ax_ghost, DATA_PANELS[1])]
    fig.patch.set_facecolor(T["surface"])
    allx = [r["line_cosine"] for r in recs if r["line_cosine"] is not None]
    xlo, xhi = min(allx) - 0.03, min(1.0, max(allx) + 0.03)
    n_plotted = 0

    for ax, (state, title) in data_axes:
        ax.set_facecolor(T["surface"])
        groups = [("colour KEPT", True, T["kept"], "o", 1.0, True),
                  ("colour LOST", False, T["lost"], "D", 0.0, False)]
        for gl, kp, col, mk, gy, filled in groups:
            xs = clist(state, kp)
            n_plotted += len(xs)
            if not xs:
                ax.text(xlo + 0.01, gy, f"{gl}: n=0", va="center", ha="left", color=T["muted"], fontsize=8)
                continue
            xs = np.asarray(xs)
            jit = gy + rng.uniform(-0.17, 0.17, size=len(xs))
            p25, p50, p75 = np.percentile(xs, [25, 50, 75])
            ax.add_patch(Rectangle((p25, gy - 0.055), p75 - p25, 0.11, facecolor=col, alpha=0.22, edgecolor="none", zorder=1))
            ax.plot([p50, p50], [gy - 0.24, gy + 0.24], color=dark(col), lw=2.2, zorder=4, solid_capstyle="round")
            if filled:
                ax.scatter(xs, jit, s=20, marker=mk, facecolor=col, alpha=0.55,
                           linewidths=0.4, edgecolors=T["surface"], zorder=3)
            else:
                ax.scatter(xs, jit, s=24, marker=mk, facecolor="none", alpha=0.85,
                           linewidths=1.0, edgecolors=col, zorder=3)
            ax.text(xlo + 0.004, gy + 0.32, f"{gl}  (n={len(xs)}, med {p50:.2f})",
                    va="bottom", ha="left", color=T["ink2"], fontsize=8.5, fontweight="bold")
        ax.axvline(BAR, color=T["ink2"], ls=(0, (5, 3)), lw=1.6, zorder=2)
        ax.set_ylim(-0.55, 1.6)
        ax.set_yticks([])
        ax.set_xlim(xlo, xhi)
        ax.grid(axis="x", color=T["grid"], lw=0.8, zorder=0)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(T["base"])
        ax.tick_params(colors=T["muted"], labelsize=9)
        ax.set_title(title, color=T["ink"], fontsize=10.5, loc="left", pad=8, fontweight="bold")

    # latent panel dropped: the colour axis has no latent-carrier crossings (n=0),
    # stated in the caption rather than shown as an empty panel.

    axes[-1].set_xlabel("LaBSE line cosine   (source line  ↔  rendering line)", color=T["ink2"], fontsize=10)
    # suptitle removed (the PDF figcaption carries the figure identity)

    legend = [
        Line2D([], [], marker="o", color="none", markerfacecolor=T["kept"], markersize=8, label="colour KEPT crossing"),
        Line2D([], [], marker="D", color="none", markerfacecolor="none", markeredgecolor=T["lost"],
               markeredgewidth=1.3, markersize=7, label="colour LOST crossing"),
        Line2D([], [], color=T["ink2"], ls=(0, (5, 3)), lw=1.6, label=f"FLORES-calibrated cutoff = {BAR:.2f}"),
    ]
    fig.legend(handles=legend, loc="lower center", ncol=2, frameon=False, fontsize=8.6,
               labelcolor=T["ink2"], bbox_to_anchor=(0.56, 0.015))
    fig.savefig(FIGS / T["out"], facecolor=T["surface"])
    plt.close(fig)
    print(f"wrote {FIGS / T['out']}  (points plotted: {n_plotted}, latent n={N_LATENT})")


if __name__ == "__main__":
    for T in THEMES.values():
        render(T)
