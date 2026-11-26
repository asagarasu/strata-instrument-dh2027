#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Source-side colour-GHOST lines (appendix A.3).

A source line is colour-ghost when LAW.line_state("color", ...) == "ghost": the
colour probe fires through the metre/token channel but no inventory word or
written carrier accounts for it. These are a property of the (public-domain)
SOURCE lines, so they are unaffected by the MT-control removal. Emits
appendix/ghost_lines.json and a per-board summary; the source line text is
public domain.

Run with the repo's own venv Python. Adapted (re-pointed) from
scratchpad/stratainvest_B_gc162/ghost_audit.py.
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "instrument" / "publishable"))
import linegrain_law_60 as LAW  # noqa: E402

CUTS = LAW.cuts()
color_cut, _tier, color_line_cut = CUTS["color"]

out = []
for board in LAW.BOARDS:
    d, l, _ = LAW.load_board(board)
    readings = d["scalar_readings"]
    bools = d.get("booleans") or {}
    src_lang = d["source_lang"]
    src = next(r for r in readings if r.startswith(src_lang + ":"))
    rows = readings[src]
    brows = bools.get(src) or [{}] * len(rows)
    wrows = (l.get("written_row") or {}).get(src) or [{}] * len(rows)
    for i, row in enumerate(rows):
        boolrow = brows[i] if i < len(brows) else {}
        writrow = wrows[i] if i < len(wrows) else {}
        state, source, two_state = LAW.line_state(
            "color", boolrow, writrow, l, src, i, color_cut, row, color_line_cut)
        if state == "ghost":
            trigs = LAW.triggered_tokens(row, "color", color_cut)
            top_trig = max(trigs, key=lambda x: x[1]) if trigs else (None, None)
            reading = row.get("reading", {}).get("color")
            z = LAW.z_of(src_lang, "color", reading) if reading is not None else None
            out.append({
                "board": board, "lang": src_lang, "rid": src, "line_no": i + 1,
                "text": row.get("text") or "", "reading": reading, "z": z, "cut": color_cut,
                "top_trig_token": top_trig[0], "top_trig_delta": top_trig[1],
                "n_trigs": len(trigs), "trigs": [(t, round(d, 5)) for t, d in trigs[:5]],
                "source_leg": source, "two_state_star": two_state,
            })

(REPO / "appendix" / "ghost_lines.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

print(f"Total source-side colour-ghost lines: {len(out)}")
print(f"Colour cut (adopted p95): {color_cut:.6f}")
by_board = {}
for r in out:
    by_board.setdefault(r["board"], []).append(r)
for b, rs in by_board.items():
    print(f"  {b} ({len(rs)}): L{', L'.join(str(r['line_no']) for r in rs)}")
