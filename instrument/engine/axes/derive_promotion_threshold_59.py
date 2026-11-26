#!/usr/bin/env python3
"""Promotion-threshold derivation (#59, 2026-07-26).
Registered: threshold_derivation_registration_59.md (rule + bands declared PRE-RUN).
Read-only over committed artifacts; writes results/promotion_threshold_59.{json,md}.
Guarded main. batch_size=1; seed-48 re-order certificate; drift < 1e-6 hard abort.
No project-module imports (the EXEC-AT-IMPORT fleet stays untouched).
"""
import json, hashlib, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
MODEL_DIR = HERE / "models" / "LaBSE"
SEED = 48
DRIFT_MAX = 1e-6
QUANTS = (0.90, 0.95, 0.975, 0.99)
ADOPT_Q = "0.95"
REC_MIN, BAND_MAX = 0.60, 0.15   # registered analysis bands (adopt-vs-escalate only)

# REDUCED to colour+sound (2026-11 DH2027 refactor): the plant and illumination
# axes were retired. The committed promotion_threshold_59.json was NOT re-derived
# (see refactor report); it carries only color/sound entries to match.
AXES = {
    "color": ("color_salience_axis_48.npz", "axis"),
    "sound": ("sound_salience_axis_v3_49.npz", "axis"),
}
SRC = {
    "color": ("r1_gamma_salience_51.json", ("fields", "color", "items")),
    "sound": ("r1_gamma_salience_51.json", ("fields", "sound", "items")),
}


def sha256(p):
    h = hashlib.sha256()
    h.update(Path(p).read_bytes())
    return h.hexdigest()


def main():
    from sentence_transformers import SentenceTransformer
    jsons = {}
    for jf, _ in SRC.values():
        if jf not in jsons:
            jsons[jf] = json.load(open(RESULTS / jf))

    def items_for(field):
        jf, acc = SRC[field]
        o = jsons[jf]
        for k in acc:
            o = o[k]
        return o

    inventory, index = [], {}

    def idx(s):
        if s not in index:
            index[s] = len(inventory)
            inventory.append(s)
        return index[s]

    rows = {f: [] for f in AXES}
    for f in AXES:
        for it in items_for(f):
            missing = [k for k in ("tier", "text", "masked") if k not in it]
            if missing:
                sys.exit(f"SCHEMA FAIL {f}: missing {missing}; keys={list(it)[:8]}")
            rows[f].append((it["tier"], idx(it["text"]), idx(it["masked"])))

    n = len(inventory)
    print(f"inventory: {n} unique sentences; encoding batch_size=1 (pass 1/2)", flush=True)
    model = SentenceTransformer(str(MODEL_DIR), device="cpu")
    E = np.asarray(model.encode(inventory, batch_size=1, show_progress_bar=False,
                                convert_to_numpy=True))
    print("pass 2/2 (re-order certificate)", flush=True)
    perm = np.random.RandomState(SEED).permutation(n)
    E2 = np.asarray(model.encode([inventory[i] for i in perm], batch_size=1,
                                 show_progress_bar=False, convert_to_numpy=True))
    drift = float(np.max(np.abs(E2 - E[perm])))
    print("certificate drift:", drift, flush=True)
    if drift >= DRIFT_MAX:
        sys.exit(f"CERTIFICATE FAILED drift={drift}")

    pins = {fn: sha256(RESULTS / fn) for fn, _ in AXES.values()}
    for jf in {s[0] for s in SRC.values()}:
        pins[jf] = sha256(RESULTS / jf)

    out = {
        "registration": "threshold_derivation_registration_59.md",
        "certificate_drift": drift,
        "n_inventory": n,
        "pins": pins,
        "law": {"quantiles": list(QUANTS), "adopt_q": ADOPT_Q,
                "realized_recall_min": REC_MIN, "band_spread_max": BAND_MAX},
        "fields": {},
    }
    lines = ["# Promotion thresholds — derived (#59, 2026-07-26)",
             f"certificate drift {drift:.2e}; n_inventory {n}", ""]
    for f, (fn, key) in AXES.items():
        z = np.load(RESULTS / fn, allow_pickle=True)
        mu, W, ax = z["mu"], z["W"], z[key]
        X = (E - mu) @ W
        X = X / np.linalg.norm(X, axis=-1, keepdims=True)
        P = X @ ax
        by = {"realized": [], "latent": [], "control": []}
        lineP = {"realized": [], "latent": [], "control": []}
        for tier, ti, mi in rows[f]:
            by.setdefault(tier, []).append(abs(float(P[ti] - P[mi])))
            lineP.setdefault(tier, []).append(float(P[ti]))
        ctl = np.asarray(sorted(by["control"]))
        rl = np.asarray(by["realized"])
        lt = np.asarray(by["latent"])
        if ctl.size < 30 or rl.size < 30:
            sys.exit(f"THIN FAIL {f}: control n={ctl.size}, realized n={rl.size}")
        qs = {str(q): float(np.quantile(ctl, q)) for q in QUANTS}
        rec = {str(q): float((rl >= qs[str(q)]).mean()) for q in QUANTS}
        lrec = {str(q): (float((lt >= qs[str(q)]).mean()) if lt.size else None)
                for q in QUANTS}
        spread = max(rec.values()) - min(rec.values())
        ok = rec[ADOPT_Q] >= REC_MIN and spread <= BAND_MAX
        verdict = "ADOPT p95" if ok else "AMBIGUOUS -> hers"
        # Sitting material (report-only; the registered rule + verdicts unchanged):
        # the z-family cuts (house z>=1.5 pattern) and the raw distributions.
        zc = {f"z{z}": float(ctl.mean() + z * ctl.std()) for z in (1.5, 2.0)}
        zrec = {k: float((rl >= v).mean()) for k, v in zc.items()}
        out["fields"][f] = {
            "n": {k: len(v) for k, v in by.items()},
            "control_median": float(np.median(ctl)),
            "realized_median": float(np.median(rl)),
            "latent_median": (float(np.median(lt)) if lt.size else None),
            "quantile_cut": qs, "realized_recall": rec, "latent_recall": lrec,
            "band_spread": float(spread), "verdict": verdict,
            "adopted_threshold": (qs[ADOPT_Q] if ok else None),
            "z_family_cut": zc, "z_family_realized_recall": zrec,
            "deltas": {k: [round(float(x), 6) for x in v] for k, v in by.items()},
            # LINE-BAR (her ruling 07-26 night: token trigger -> investigate the
            # token; line loud with NO token trigger -> straight to GHOST).
            # Null = control items' HOST-SENTENCE projections (best available
            # line null; hosts drawn from real corpora — incidental field
            # content possible, declared). Same p95 family; tiers inherit.
            "line_cut": float(np.quantile(np.asarray(lineP["control"]), 0.95)),
            "line_control_median": float(np.median(np.asarray(lineP["control"]))),
            "line_realized_recall_p95": float(
                (np.asarray(lineP["realized"]) >=
                 np.quantile(np.asarray(lineP["control"]), 0.95)).mean()),
            "line_projections": {k: [round(float(x), 6) for x in v]
                                 for k, v in lineP.items()},
        }
        lines.append(
            f"- **{f}**: {verdict} · p95 cut {qs['0.95']:.5f} · realized recall@p95 "
            f"{rec['0.95']:.3f} · latent recall@p95 "
            f"{(lrec['0.95'] if lrec['0.95'] is not None else float('nan')):.3f} · "
            f"band spread {spread:.3f} · medians ctl {np.median(ctl):.5f} / "
            f"rl {np.median(rl):.5f} · n {out['fields'][f]['n']}")
        print(lines[-1], flush=True)

    (RESULTS / "promotion_threshold_59.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False))
    (RESULTS / "promotion_threshold_59.md").write_text("\n".join(lines) + "\n")
    print("WRITTEN results/promotion_threshold_59.{json,md}", flush=True)


if __name__ == "__main__":
    main()
