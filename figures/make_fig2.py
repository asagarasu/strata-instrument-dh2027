#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figure 2 — axis survival in translation: of the SOURCE-CARRIED crossings
(the source carries the axis in any form) that have a line-cosine, the rendering
form the translation gives it — stated / latent / ghost / lost — for colour and
sound side by side.

Denominator = source-carried-with-cosine (colour 562, sound 741), the same set
the paper's table reports over; kept = stated + latent + ghost. (The earlier
source-active framing is retired: it gave a sound denominator, 530, that appears
nowhere in the text; source-carried matches the table — colour 391/562, sound
558/741.)

Rendering form is read from each crossing's committed CELL15 label:
    stated = SURVIVAL / RENDERED / REVIVAL           (the rendering names the axis)
    latent = PARTIAL-LOSS / GHOST-GROUNDED / LATENT-CARRY
    ghost  = ECHO / GHOST-CARRY / LATENT-ECHO
    lost   = DEFORMATION / UNHEARD / LATENT-UNREALIZED  (the rendering drops it)
Source-absent cells (STIRRED / INVENTION / LATENT-INVENTION) are not source-carried
and are excluded. Counts reproduce model-free from
analysis/results/{color,sound}_crossing_cosine.json.

MT-removed census of record (Anneliese's D1). No metric compute, no text.
"""
import json
from collections import Counter
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "sans-serif"]

REPO = Path(__file__).resolve().parent.parent
AR = REPO / "analysis" / "results"
FIGS = REPO / "figures"

RENDER_FORM = {
    "SURVIVAL": "stated", "RENDERED": "stated", "REVIVAL": "stated",
    "PARTIAL-LOSS": "latent", "GHOST-GROUNDED": "latent", "LATENT-CARRY": "latent",
    "ECHO": "ghost", "GHOST-CARRY": "ghost", "LATENT-ECHO": "ghost",
    "DEFORMATION": "lost", "UNHEARD": "lost", "LATENT-UNREALIZED": "lost",
}
FORM_ORDER = ["stated", "latent", "ghost", "lost"]
FORM_LABEL = {
    "stated": "stated\n(word kept)",
    "latent": "latent\n(written/referent)",
    "ghost": "ghost\n(metre/echo)",
    "lost": "lost\n(deformation)",
}


def axis_counts(field):
    recs = json.loads((AR / f"{field}_crossing_cosine.json").read_text(encoding="utf-8"))
    carried = [r for r in recs if r["source_state"] in ("stated", "ghost", "latent")
               and r.get("line_cosine") is not None]
    c = Counter(RENDER_FORM[r["cell"]] for r in carried)
    out = {f: c.get(f, 0) for f in FORM_ORDER}
    out["n"] = sum(out.values())
    out["kept"] = out["stated"] + out["latent"] + out["ghost"]
    assert out["n"] == len(carried), (out["n"], len(carried))
    return out


THEMES = {
    "light": dict(bg="#ffffff", panel="#ffffff", text="#1a1a1a", sub="#5a5f66", grid="#e4e6ea",
                  colors={"stated": "#0b3d63", "latent": "#CC79A7", "ghost": "#A7C4B8", "lost": "#D1584E"},
                  on_dark="#ffffff", on_light="#1a1a1a", out="fig2_survival.png"),
    "dark":  dict(bg="#121417", panel="#121417", text="#e8eaed", sub="#9aa0a6", grid="#2a2e34",
                  colors={"stated": "#4292c6", "latent": "#c47da6", "ghost": "#8fb0a3", "lost": "#d1584e"},
                  on_dark="#ffffff", on_light="#121417", out="fig2_survival_dark.png"),
}
AXIS_HUE = {"color": "#b22222", "sound": "#0f766e"}
AXIS_LABEL = {"color": "COLOUR", "sound": "SOUND"}
DARK_SEG = {"stated", "lost"}


def draw(theme_name, counts):
    T = THEMES[theme_name]
    fields = ["color", "sound"]
    fig, ax = plt.subplots(figsize=(11.6, 4.5), dpi=200)
    fig.patch.set_facecolor(T["bg"])
    ax.set_facecolor(T["panel"])
    bar_h = 0.52
    y_of = {"color": 1.0, "sound": 0.0}

    for field in fields:
        c = counts[field]
        total = c["n"]
        y = y_of[field]
        left = 0.0
        for key in FORM_ORDER:
            n = c[key]
            if n == 0:
                continue
            frac = n / total
            col = T["colors"][key]
            ax.barh(y, frac, left=left, height=bar_h, color=col,
                    edgecolor=T["bg"], linewidth=1.4, zorder=3)
            txtcol = T["on_dark"] if key in DARK_SEG else T["on_light"]
            pct = 100.0 * frac
            if frac >= 0.045:
                ax.text(left + frac / 2, y, f"{n}\n{pct:.0f}%", ha="center", va="center",
                        fontsize=9.5, fontweight="bold", color=txtcol, zorder=4, linespacing=1.0)
            else:
                yoff = bar_h / 2 + 0.07
                ax.text(left + frac / 2, y + yoff, f"{n} ({pct:.1f}%)", ha="center",
                        va="bottom", fontsize=8.0, color=T["text"], zorder=5)
                ax.plot([left + frac / 2, left + frac / 2], [y + bar_h / 2, y + yoff],
                        color=T["sub"], lw=0.7, zorder=5)
            left += frac
        ax.text(-0.015, y + bar_h / 2 + 0.18, AXIS_LABEL[field], ha="left", va="bottom",
                fontsize=13.5, fontweight="bold", color=AXIS_HUE[field])
        ax.text(1.004, y, f"n = {total}", ha="left", va="center", fontsize=10.5, color=T["sub"])
        # "kept on the axis" bracket = stated+latent+ghost (everything but lost)
        kept_end = 1.0 - c["lost"] / total
        kpct = 100.0 * c["kept"] / total
        yb = y - bar_h / 2 - 0.085
        ax.plot([0.0, kept_end], [yb, yb], color=T["text"], lw=1.3, zorder=6)
        for xx in (0.0, kept_end):
            ax.plot([xx, xx], [yb, yb + 0.035], color=T["text"], lw=1.3, zorder=6)
        ax.text(kept_end / 2, yb - 0.02,
                f"kept on the axis:  {c['kept']} / {total}  ({kpct:.0f}%)",
                ha="center", va="top", fontsize=9.0, style="italic", color=T["text"])

    ax.set_xlim(-0.02, 1.10)
    ax.set_ylim(-0.75, 1.95)
    ax.set_yticks([])
    ax.set_xticks([0, .25, .5, .75, 1.0])
    ax.set_xticklabels(["0", "25", "50", "75", "100%"], fontsize=9, color=T["sub"])
    ax.tick_params(length=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(T["grid"])
    ax.set_axisbelow(True)
    ax.xaxis.grid(True, color=T["grid"], lw=0.8, zorder=0)

    # in-image title/subtitle removed (the PDF figcaption carries the figure identity)

    handles = [Patch(facecolor=T["colors"][k], edgecolor=T["bg"],
                     label=FORM_LABEL[k].replace("\n", " ")) for k in FORM_ORDER]
    leg = ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.30),
                    ncol=4, frameon=False, fontsize=8.6, handlelength=1.4,
                    columnspacing=1.6, labelcolor=T["text"])
    for t in leg.get_texts():
        t.set_color(T["text"])

    fig.subplots_adjust(left=0.065, right=0.90, top=0.92, bottom=0.21)
    fig.savefig(FIGS / T["out"], facecolor=T["bg"], dpi=200)
    plt.close(fig)
    print(f"wrote {FIGS / T['out']}  "
          f"colour: n={counts['color']['n']} kept={counts['color']['kept']} "
          f"(stated {counts['color']['stated']}/latent {counts['color']['latent']}/"
          f"ghost {counts['color']['ghost']}/lost {counts['color']['lost']})  |  "
          f"sound: n={counts['sound']['n']} kept={counts['sound']['kept']} "
          f"(stated {counts['sound']['stated']}/latent {counts['sound']['latent']}/"
          f"ghost {counts['sound']['ghost']}/lost {counts['sound']['lost']})")


if __name__ == "__main__":
    counts = {f: axis_counts(f) for f in ("color", "sound")}
    draw("light", counts)
    draw("dark", counts)
