#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Per-crossing LaBSE line-cosine, colour and sound, joined with the census
verdict. One axis-general walk (generalises crossing_cosine.py, the gc161
colour build and the gc162 sound build).

  python analysis/line_cosine.py --axis color --axis sound

Reuses the committed instrument VERBATIM as a library (mdtest -> LaBSE id, the
descriptive scorer's seed-48 embed certificate, the law; linegrain_census_v43_60
-> the crossing walk). For each COUNTED crossing on the axis it records the
census (cell, source_state, kept) and line_cosine = cos(LaBSE(source line),
LaBSE(rendering line)).

ALL rendering text is carried in the committed score legs, so this walk is
self-contained: it recomputes every crossing's cosine from the repository
alone, with no external corpus and no environment configuration.

CORRECTNESS GATE: the per-axis cell Counter from this walk MUST equal the
committed findings_v6 per_field[axis]; the script refuses to emit cosines
otherwise. OUTPUT IS METRICS ONLY — no source or rendering text is ever written.

The census of record this repo ships has the three Google Translate control
seats removed (Anneliese's D1), so this walk and its outputs are MT-free.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "instrument"))
import mdtest as M                              # noqa: E402 (adds publishable to path)
D, LAW = M.D, M.LAW
import linegrain_census_v43_60 as C             # noqa: E402

FINDINGS = REPO / "instrument" / "reports" / "findings_v6_linegrain_0729_63.json"

# source_state + kept derived generically from the 15-cell law (axis-agnostic):
#   src3  = CELL15 pair[0]            (stated / latent / ghost / absent)
#   kept  = None if source absent, else (seat side != absent)
CELL_META = {}
for (a, b), cell in LAW.CELL15.items():
    CELL_META[cell] = (a, None if a == "absent" else (b != "absent"))


BOARD_SRCLANG = {}
_orig_load = LAW.load_board


def _make_loader():
    def _loader(board):
        d, l, extra = _orig_load(board)
        BOARD_SRCLANG[board] = d["source_lang"]
        return d, l, extra
    return _loader


# ------------------------------------------------------------------ walk
def _rend_text(readings, rid, seat_lis):
    parts = []
    for j in seat_lis:
        if 0 <= j < len(readings[rid]):
            t = readings[rid][j].get("text")
            if t:
                parts.append(t)
    return " ".join(parts)


def walk(axis):
    cuts = LAW.cuts()
    align = C.alignments()
    cut, _t, lc = cuts.get(axis, (None, "", None))
    reading_key = axis
    rows, cc = [], Counter()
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
            if axis not in fd:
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
                scored = C._crossing_cells(axis, d, l, src, li, srow, sbool,
                                           rid, seat_lis, readings, bools, cut, lc)
                if scored is None:
                    continue
                cell, _wcell, starred = scored
                if cell is None:
                    continue
                cc[cell] += 1
                st, kept = CELL_META.get(cell, ("?", None))
                stext = srow.get("text")
                rtext = _rend_text(readings, rid, seat_lis)
                rows.append(dict(
                    board=board, rid=rid,
                    direction=f"{d['source_lang']}->{rid.split(':', 1)[0]}",
                    src_line_no=srow.get("line_no"), seat_lines=[j + 1 for j in seat_lis],
                    cell=cell, source_state=st, kept=kept, starred=bool(starred),
                    **{f"src_{reading_key}_reading": float(srow.get("reading", {}).get(axis, float("nan")))},
                    _stext=stext, _rtext=rtext,
                    text_available=bool(stext) and bool(rtext),
                ))
    return rows, cc


def _summ(xs):
    if not xs:
        return {"n": 0}
    a = np.asarray(xs, float)
    q = lambda p: round(float(np.percentile(a, p)), 6)
    return {"n": len(xs), "mean": round(float(a.mean()), 6), "median": round(float(np.median(a)), 6),
            "min": round(float(a.min()), 6), "max": round(float(a.max()), 6),
            "p5": q(5), "p25": q(25), "p50": q(50), "p75": q(75), "p95": q(95)}


def run_axis(axis, out_dir, model, committed_all):
    committed = committed_all[axis]
    rows, cc = walk(axis)
    if dict(cc) != committed:
        print(f"!! [{axis}] GATE FAILED — walk cells != committed findings_v6 per_field[{axis}].")
        print("   mine     :", dict(cc.most_common()))
        print("   committed :", committed)
        sys.exit(2)
    print(f"[{axis}] GATE PASS — {sum(cc.values())} crossings reproduce committed cells.")
    avail = [r for r in rows if r["text_available"]]
    print(f"[{axis}] both-text crossings: {len(avail)}/{len(rows)}"
          + ("" if model else "  (metrics/coverage only; --no-model)"))

    for r in rows:
        r["line_cosine"] = None
    if model is not None and avail:
        inv = sorted({r["_stext"] for r in avail} | {r["_rtext"] for r in avail})
        E, drift = D.embed_inventory(model, inv)
        idx = {t: i for i, t in enumerate(inv)}
        print(f"[{axis}] embedded {len(inv)} unique lines; certificate drift {drift:.2e}")
        for r in avail:
            r["line_cosine"] = round(float(np.dot(E[idx[r["_stext"]]], E[idx[r["_rtext"]]])), 6)

    # metrics-only records (strip the private _stext/_rtext)
    recs = [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows]
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{axis}_crossing_cosine.json").write_text(
        json.dumps(recs, ensure_ascii=False, indent=1), encoding="utf-8")

    # coverage + diststats sidecars
    carried = ("stated", "ghost") if axis == "color" else ("stated", "latent", "ghost")
    def ss(state): return [r for r in rows if r["source_state"] == state]
    def wc(L): return [r for r in L if r["line_cosine"] is not None]
    cov = dict(field=axis, gate=True, n_rows=len(rows),
               committed=dict(cc), committed_sum=sum(cc.values()),
               both_text_total=len(avail),
               n_stated=len(ss("stated")), n_ghost=len(ss("ghost")), n_absent=len(ss("absent")),
               both_text_stated=len(wc(ss("stated"))), both_text_ghost=len(wc(ss("ghost"))),
               both_text_absent=len(wc(ss("absent"))),
               self_contained=True,
               mt_removed=True)
    if axis == "sound":
        cov["n_latent"] = len(ss("latent")); cov["both_text_latent"] = len(wc(ss("latent")))
    srcc = [r for r in rows if r["source_state"] in carried and r["line_cosine"] is not None]
    kept = [r for r in srcc if r["kept"] is True]
    lost = [r for r in srcc if not (r["kept"] is True)]
    dist = dict(field=axis, n_rows=len(rows), n_with_cosine=len(avail),
                source_carried_pooled=_summ([r["line_cosine"] for r in srcc]),
                kept=_summ([r["line_cosine"] for r in kept]),
                lost=_summ([r["line_cosine"] for r in lost]), mt_removed=True)
    (out_dir / f"{axis}_coverage.json").write_text(json.dumps(cov, ensure_ascii=False, indent=1), encoding="utf-8")
    (out_dir / f"{axis}_diststats.json").write_text(json.dumps(dist, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[{axis}] wrote {axis}_crossing_cosine.json (+coverage,+diststats) to {out_dir}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--axis", action="append", choices=["color", "sound"],
                    help="axis to compute (repeatable); default both")
    ap.add_argument("--out-dir", default=str(REPO / "analysis" / "results"))
    ap.add_argument("--no-model", action="store_true",
                    help="gate + coverage only, skip LaBSE/cosine")
    args = ap.parse_args()
    axes = args.axis or ["color", "sound"]
    out_dir = Path(args.out_dir)

    LAW.load_board = _make_loader()

    model = None
    if not args.no_model:
        from sentence_transformers import SentenceTransformer
        print("loading LaBSE (cpu) …")
        model = SentenceTransformer(str(M.LABSE), device="cpu")

    committed_all = json.loads(FINDINGS.read_text(encoding="utf-8"))["per_field"]
    for axis in axes:
        run_axis(axis, out_dir, model, committed_all)


if __name__ == "__main__":
    main()
