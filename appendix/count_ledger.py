#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""STRATA appendix count ledger (A.1). Read-only over this repo's committed data.

Reproduces the appendix A.1 headline counts from the census of record and the
committed line-cosine sets:
  * per-axis crossing totals (findings_v6 per_field),
  * the distinct (source-line x seat) PAIR count and the distinct source-line
    count, re-walked over the shipped colour+sound axes (the
    (source-line x seat) pair concept; model-free, mirrors the census loop),
  * colour/sound retention and cosine-section counts (from the committed
    {axis}_crossing_cosine.json),
  * the colour-ghost source-line count.

This repo ships the MT-removed census (Anneliese's D1 drops the three Google
Translate control seats), so every count is over the 64 human translations.
Re-pointed / extended from scratchpad/strata_reconcile_gc163/scripts/reconcile.py.
"""
import json
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "instrument" / "publishable"))
import linegrain_law_60 as LAW  # noqa: E402

CENSUS = REPO / "instrument" / "reports" / "findings_v6_linegrain_0729_63.json"
COLOUR_FULL = REPO / "analysis" / "results" / "color_crossing_cosine.json"
SOUND_FULL = REPO / "analysis" / "results" / "sound_crossing_cosine.json"
CUT = 0.7543
RANK = {"stated": 5, "present*": 4.5, "latent": 4, "ghost": 3, "silent": 1, "silent*": 0.9}


def _row_at(per, rid, li):
    rr = per.get(rid)
    return rr[li] if rr and li < len(rr) else {}


def walk_pairs():
    """Distinct (board, rid, src_line_no) scored on colour or sound — the
    paper's (source-line x seat) pair concept — plus distinct source lines.
    (#gc176 axis-cut: re-walked over colour+sound only; sound_device gone.)"""
    cuts = LAW.cuts()
    align = LAW.alignments()
    pairs, src_lines = set(), set()
    for board in LAW.BOARDS:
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
            fd = (trans.get(rid) or {}).get("fields_domain") or [f for f in LAW.HUE]
            # #gc176 axis-cut: keep only live axes (HUE == colour+sound).
            fd = [f for f in fd if f in LAW.HUE]
            for li in range(nsrc):
                srow = readings[src][li]
                sbool = _row_at(bools, src, li)
                seat_lis = [li] if amap is None else [j - 1 for j in amap["map"][li]["seat"]]
                scored = False
                for field in fd:
                    cut, _t, lc = cuts.get(field, (None, "", None))
                    swrit = _row_at(l.get("written_row") or {}, src, li)
                    sst = LAW.line_state(field, sbool, swrit, l, src, li, cut, srow, lc)[0]
                    seat_states = []
                    for j in seat_lis:
                        tb = _row_at(bools, rid, j)
                        tw = _row_at(l.get("written_row") or {}, rid, j)
                        seat_states.append(
                            LAW.line_state(field, tb, tw, l, rid, j, cut, readings[rid][j], lc)[0])
                    best = max(seat_states, key=lambda s: RANK[s]) if seat_states else "silent"
                    if (LAW.to3(sst), LAW.to3(best)) != ("absent", "absent"):
                        scored = True
                # #gc176 axis-cut: sound_device parallel-organ check REMOVED.
                if scored:
                    pairs.add((board, rid, li))
                    src_lines.add((board, li))
    return len(pairs), len(src_lines)


def cosine_tally(rows):
    carried = ("stated", "ghost", "latent")
    by_src = Counter(); by_src_cos = Counter(); by_src_kept_cos = Counter()
    stated_total = stated_kept = 0
    for r in rows:
        ss = r.get("source_state"); has = r.get("line_cosine") is not None
        by_src[ss] += 1
        if has:
            by_src_cos[ss] += 1
            if r.get("kept") is True:
                by_src_kept_cos[ss] += 1
        if ss == "stated":
            stated_total += 1
            if r.get("kept") is True:
                stated_kept += 1
    carried_cos = sum(by_src_cos.get(s, 0) for s in carried)
    carried_cos_kept = sum(by_src_kept_cos.get(s, 0) for s in carried)
    kept_below = sum(1 for r in rows if r.get("kept") is True
                     and r.get("source_state") in carried
                     and r.get("line_cosine") is not None and r["line_cosine"] < CUT)
    return {
        "source_states": dict(by_src),
        "retention_front": {"kept_stated": stated_kept, "stated_total": stated_total,
                            "frac": round(stated_kept / stated_total, 4) if stated_total else None},
        "cosine_section": {"source_carried_with_cosine": carried_cos,
                           "kept_with_cosine": carried_cos_kept,
                           "dropped_with_cosine": carried_cos - carried_cos_kept,
                           "kept_below_cutoff": kept_below},
    }


def main():
    census = json.loads(CENSUS.read_text(encoding="utf-8"))
    colour = json.loads(COLOUR_FULL.read_text(encoding="utf-8"))
    sound = json.loads(SOUND_FULL.read_text(encoding="utf-8"))
    per_axis = {f: sum(c.values()) for f, c in census["per_field"].items()}
    n_pairs, n_src_lines = walk_pairs()
    ghost_src = len({(r["board"], r["src_line_no"]) for r in colour
                     if r["source_state"] == "ghost"})
    out = {
        "mt_removed": True,
        "census_comparisons_scored": census["comparisons_scored"],
        "per_axis_crossings": per_axis,
        "per_axis_sum": sum(per_axis.values()),
        "distinct_source_line_x_seat_pairs": n_pairs,
        "distinct_source_lines": n_src_lines,
        "colour_ghost_source_lines": ghost_src,
        "colour": cosine_tally(colour),
        "sound": cosine_tally(sound),
    }
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
