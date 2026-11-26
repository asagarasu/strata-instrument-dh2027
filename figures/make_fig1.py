#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figure 1 — source existence-form of the colour and sound axes.

How the SOURCE line carries the axis, at the finer grain the instrument's own
per-line classification exposes (stated / latent / ghost / absent), split out of
the collapsed census cells by re-running the crossing loop and reading the
pre-collapse state LAW.line_state(...) returns:
    stated              law 'stated'   (an inventory/boolean word fires)
    latent (present*)   law 'present*' (scalar/meter-triggered, word uncovered)
    latent (written/ref)law 'latent'   (orthographic/referent carrier, word not stated)
    ghost               law 'ghost'    (meter token fires, word channel covered-silent)
    absent              law 'silent'/'silent*'

GATE (hard stop): the collapsed per-field cell Counter MUST equal the committed
findings_v51 per_field EXACTLY, or the script refuses to plot. Runs against THIS
repo's census of record, which has the three Google Translate control seats
removed (Anneliese's D1). No copyrighted text is read or emitted — only source
line STATE labels and integer counts.

Adapted from scratchpad/strata_fig2_gc161/{classify_source_state.py, plot_fig2.py}.
"""
import json
import sys
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

REPO = Path(__file__).resolve().parent.parent
PUB = REPO / "instrument" / "publishable"
COMMITTED = REPO / "instrument" / "reports" / "findings_v51_linegrain_0728_62.json"
FIGS = REPO / "figures"

sys.path.insert(0, str(PUB))
import linegrain_law_60 as LAW            # noqa: E402  (constants + pure fns)
import linegrain_census_v43_60 as C       # noqa: E402  (the census walk)

FIELDS = ("color", "sound")
FINER_ORDER = ["stated", "present*", "latent", "ghost", "silent", "silent*"]
TO3 = {s: LAW.to3(s) for s in FINER_ORDER}
CELL_SRC3 = {cell: pair[0] for pair, cell in LAW.CELL15.items()}


def walk_field(field):
    """Mirror linegrain_census_v43_60.main's crossing loop for one field,
    recording BOTH the authoritative collapsed cell and the source line's
    pre-collapse finer state over every COUNTED crossing."""
    cuts = LAW.cuts()
    align = C.alignments()
    cut, _t, lc = cuts.get(field, (None, "", None))
    finer = Counter()
    collapsed_cell = Counter()
    src3 = Counter()
    for board in C.BOARDS:
        d, l, _ = LAW.load_board(board)
        readings = d["scalar_readings"]
        src = next(r for r in readings if r.startswith(d["source_lang"] + ":"))
        nsrc = len(readings[src])
        bools = d.get("booleans") or {}
        trans = d.get("transitions") or {}
        for rid in sorted(readings):
            if rid == src:
                continue
            amap = align.get((board, rid))
            if len(readings[rid]) != nsrc and amap is None:
                continue
            fd = (trans.get(rid) or {}).get("fields_domain")
            if fd is None:
                fd = [f for f in LAW.HUE]
            if field not in fd:
                continue
            for li in range(nsrc):
                srow = readings[src][li]
                sbool = C.row_at(bools, src, li)
                if amap is None:
                    seat_lis = [li]
                else:
                    entry = amap["map"][li]
                    assert entry["src"] == li + 1
                    seat_lis = [j - 1 for j in entry["seat"]]
                scored = C._crossing_cells(field, d, l, src, li, srow, sbool,
                                           rid, seat_lis, readings, bools, cut, lc)
                if scored is None:
                    continue
                cell = scored[0]
                if cell is None:
                    continue
                swrit = C.row_at(l.get("written_row") or {}, src, li)
                sst = LAW.line_state(field, sbool, swrit, l, src, li, cut, srow, lc)[0]
                finer[sst] += 1
                collapsed_cell[cell] += 1
                src3[LAW.to3(sst)] += 1
    return finer, collapsed_cell, src3


def classify():
    committed = json.loads(COMMITTED.read_text(encoding="utf-8"))["per_field"]
    report = {"method": "re-run of linegrain_census_v43_60 crossing loop (== census "
                        "of record) over the MT-removed corpus; source finer state "
                        "from LAW.line_state(...)[0] pre-LAW.to3.",
              "mt_removed": True, "to3_collapse": TO3, "fields": {}}
    ok = True
    for field in FIELDS:
        finer, collapsed_cell, src3 = walk_field(field)
        committed_cell = dict(committed[field])
        gate1 = dict(collapsed_cell) == committed_cell
        committed_src3 = Counter()
        for cell, n in committed_cell.items():
            committed_src3[CELL_SRC3[cell]] += n
        gate2 = dict(src3) == dict(committed_src3)
        refold = Counter()
        for s, n in finer.items():
            refold[TO3[s]] += n
        gate3 = dict(refold) == dict(src3)
        # #gc176 dissolve: present* no longer exists (law folds it into ghost at
        # the source) — finer 'stated' must map cleanly to the 3-state 'stated',
        # and present* must be extinct in the finer counts.
        stated = finer.get("stated", 0)
        present = finer.get("present*", 0)
        stated3 = src3.get("stated", 0)
        fok = gate1 and gate2 and gate3 and (present == 0) and (stated == stated3)
        ok = ok and fok
        report["fields"][field] = {
            "finer_counts": {s: finer.get(s, 0) for s in FINER_ORDER},
            "collapsed_cells_mine": dict(collapsed_cell),
            "committed_cells": committed_cell,
            "source_3state": dict(src3),
            "task_existence_form": {"stated": src3.get("stated", 0),
                                    "latent": src3.get("latent", 0),
                                    "ghost": src3.get("ghost", 0),
                                    "absent": src3.get("absent", 0)},
            "latent_written_referent_3state": src3.get("latent", 0),
            "total": sum(collapsed_cell.values()),
            "gates": {"cell_reproduction": gate1, "src3_matches_committed": gate2,
                      "finer_folds_to_src3": gate3,
                      "present_star_extinct": (present == 0),
                      "stated_folds_clean": (stated == stated3)},
        }
        print(f"  [{field}] cells reproduce committed: {gate1} | src3 match: {gate2} "
              f"| finer folds: {gate3} | present*={present} (extinct) | stated folds: {stated==stated3}")
        print(f"     existence-form: {report['fields'][field]['task_existence_form']} "
              f"latent(wr)={src3.get('latent',0)} total={sum(collapsed_cell.values())}")
    report["all_gates_pass"] = ok
    (FIGS / "source_state_counts.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("  ALL GATES PASS:", ok)
    if not ok:
        sys.exit("!! GATE FAILURE — refusing to plot; inspect mismatch above.")
    return report


# ---------------- plotting (from plot_fig2.py) ----------------
AXIS_HUE = {"color": "#b22222", "sound": "#0f766e"}
AXIS_LABEL = {"color": "COLOUR", "sound": "SOUND"}
SEGMENTS = [
    ("stated",    "stated (inventory word fires)"),
    ("latent_wr", "latent (written/referent carrier)"),
    ("ghost",     "ghost (metre · word covered-silent)"),
    ("absent",    "absent (axis not carried)"),
]
THEMES = {
    "light": dict(bg="#ffffff", panel="#ffffff", text="#1a1a1a", sub="#5a5f66", grid="#e4e6ea",
                  colors={"stated": "#0b3d63", "present*": "#CC79A7", "latent_wr": "#E3A7C7",
                          "ghost": "#A7C4B8", "absent": "#DADAD8"}, out="fig1_existence.png"),
    "dark": dict(bg="#121417", panel="#121417", text="#e8eaed", sub="#9aa0a6", grid="#2a2e34",
                 colors={"stated": "#4292c6", "present*": "#c47da6", "latent_wr": "#d9a1c0",
                         "ghost": "#8fb0a3", "absent": "#585b55"}, out="fig1_existence_dark.png"),
}
DARK_SEG = {"stated"}


def _counts(report, field):
    f = report["fields"][field]
    tef = f["task_existence_form"]
    return {"stated": tef["stated"],
            "latent_wr": tef["latent"],
            "ghost": tef["ghost"], "absent": tef["absent"], "total": f["total"]}


def draw(theme_name, report):
    T = THEMES[theme_name]
    fields = ["color", "sound"]
    fig, ax = plt.subplots(figsize=(11.6, 4.5), dpi=200)
    fig.patch.set_facecolor(T["bg"])
    ax.set_facecolor(T["panel"])
    bar_h = 0.52
    y_of = {"color": 1.0, "sound": 0.0}
    for field in fields:
        c = _counts(report, field)
        total = c["total"]
        y = y_of[field]
        left = 0.0
        small_i = 0
        for key, _lab in SEGMENTS:
            n = c[key]
            if n == 0:
                continue
            frac = n / total
            col = T["colors"][key]
            ax.barh(y, frac, left=left, height=bar_h, color=col, edgecolor=T["bg"], linewidth=1.4, zorder=3)
            txtcol = "#ffffff" if key in DARK_SEG else (T["text"] if theme_name == "light" else "#121417")
            pct = 100.0 * frac
            if frac >= 0.045:
                ax.text(left + frac / 2, y, f"{n}\n{pct:.0f}%", ha="center", va="center",
                        fontsize=9.5, fontweight="bold", color=txtcol, zorder=4, linespacing=1.0)
            else:
                # tiny segments (fixed census: only SOUND's stated+latent, at the far
                # left): their labels won't fit above the thin bars without overlapping
                # each other and the axis title, so place them to the right in the open
                # space above the bar, each with a slanted leader line back to its band.
                lx = left + frac / 2
                label_x = 0.17 + 0.13 * small_i
                label_y = y + bar_h / 2 + 0.14
                ax.annotate(f"{n} ({pct:.1f}%)", xy=(lx, y + bar_h / 2),
                            xytext=(label_x, label_y), ha="center", va="bottom",
                            fontsize=8.0, color=T["text"], zorder=6,
                            arrowprops=dict(arrowstyle="-", color=T["sub"], lw=0.7,
                                            shrinkA=0, shrinkB=1))
                small_i += 1
            left += frac
        ax.text(-0.015, y + bar_h / 2 + 0.18, AXIS_LABEL[field], ha="left", va="bottom",
                fontsize=13.5, fontweight="bold", color=AXIS_HUE[field])
        ax.text(1.004, y, f"n = {total}", ha="left", va="center", fontsize=10.5, color=T["sub"])
        beyond_start = c["stated"] / total
        beyond_end = 1.0 - c["absent"] / total
        beyond_n = total - c["stated"] - c["absent"]
        beyond_pct = 100.0 * beyond_n / total
        yb = y - bar_h / 2 - 0.085
        ax.plot([beyond_start, beyond_end], [yb, yb], color=T["text"], lw=1.3, zorder=6)
        for xx in (beyond_start, beyond_end):
            ax.plot([xx, xx], [yb, yb + 0.035], color=T["text"], lw=1.3, zorder=6)
        ax.text((beyond_start + beyond_end) / 2, yb - 0.02,
                f"beyond a stated inventory word:  {beyond_n} / {total}  ({beyond_pct:.0f}%)",
                ha="center", va="top", fontsize=9.0, style="italic", color=T["text"])

    ax.set_xlim(-0.02, 1.08)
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
    handles = [Patch(facecolor=T["colors"][k], edgecolor=T["bg"], label=lab) for k, lab in SEGMENTS]
    leg = ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.30),
                    ncol=3, frameon=False, fontsize=8.6, handlelength=1.4,
                    columnspacing=1.6, labelcolor=T["text"])
    for t in leg.get_texts():
        t.set_color(T["text"])
    fig.subplots_adjust(left=0.065, right=0.90, top=0.92, bottom=0.21)
    fig.savefig(FIGS / T["out"], facecolor=T["bg"], dpi=200)
    plt.close(fig)
    print(f"wrote {FIGS / T['out']}")


if __name__ == "__main__":
    rep = classify()
    draw("light", rep)
    draw("dark", rep)
