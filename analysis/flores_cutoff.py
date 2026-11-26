#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FLORES-200 faithful-pair cutoff for the line-cosine comparison.

Downloads the FLORES-200 dataset (sha256-pinned), embeds the dev split of the
census translation directions with LaBSE, and writes the pooled 5th-percentile
of the faithful-pair line cosine as the EXTERNAL reference floor used to read
the STRATA line-cosine distributions (threshold.json). FLORES is prose-sentence
level; STRATA crossings are poetic lines (shorter / denser), so this is a
deliberately external floor, NOT self-calibrated on STRATA.

  python analysis/flores_cutoff.py

Commits ONLY threshold.json. The 25 MB tarball and its extraction live under
analysis/flores_dl/ (gitignored) and are never vendored.

Cite: NLLB Team et al. 2022 (FLORES-200, CC BY-SA 4.0).
"""
import argparse
import hashlib
import json
import sys
import tarfile
import urllib.request
from collections import Counter
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parent.parent
LABSE = "sentence-transformers/LaBSE"   # == instrument/mdtest.py M.LABSE
FLORES_URL = "https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz"
# sha256 of flores200_dataset.tar.gz (pinned; 25,585,843 bytes).
FLORES_SHA256 = "b8b0b76783024b85797e5cc75064eb83fc5288b41e9654dabc7be6ae944011f6"

LANG2F = {"en": "eng_Latn", "fr": "fra_Latn", "de": "deu_Latn",
          "jp": "jpn_Jpan", "zh": "zho_Hans"}


def _sha256(path, buf=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(buf), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_flores(flores_dir):
    """Download (if needed) + sha-verify + extract FLORES-200. Returns the dev dir."""
    flores_dir.mkdir(parents=True, exist_ok=True)
    dev = flores_dir / "flores200_dataset" / "dev"
    if dev.is_dir() and any(dev.glob("*.dev")):
        print(f"FLORES dev split present at {dev} (reusing)")
        return dev
    tar = flores_dir / "flores200_dataset.tar.gz"
    if not tar.exists():
        print(f"downloading FLORES-200 from {FLORES_URL} ...")
        urllib.request.urlretrieve(FLORES_URL, tar)
    digest = _sha256(tar)
    if FLORES_SHA256 and digest != FLORES_SHA256:
        sys.exit(f"FLORES sha256 mismatch:\n  got    {digest}\n  pinned {FLORES_SHA256}")
    print(f"FLORES tarball sha256 OK: {digest}")
    print("extracting ...")
    with tarfile.open(tar) as tf:
        tf.extractall(flores_dir, filter="data")
    return dev


def census_directions():
    """The translation directions actually present in the committed cosine sets."""
    dirs = set()
    for axis in ("color", "sound"):
        p = REPO / "analysis" / "results" / f"{axis}_crossing_cosine.json"
        if p.exists():
            for r in json.loads(p.read_text(encoding="utf-8")):
                dirs.add(r["direction"])
    return sorted(dirs) or ["en->de", "en->jp", "en->zh",
                            "fr->de", "fr->en", "fr->zh", "zh->de", "zh->en"]


def _summ(xs):
    a = np.asarray(xs, float)
    q = lambda p: round(float(np.percentile(a, p)), 4)
    return dict(n=len(xs), mean=round(float(a.mean()), 4), median=round(float(np.median(a)), 4),
                min=round(float(a.min()), 4), max=round(float(a.max()), 4),
                p5=q(5), p25=q(25), p50=q(50), p75=q(75), p95=q(95))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--flores-dir", default=str(REPO / "analysis" / "flores_dl"))
    ap.add_argument("--out", default=str(REPO / "analysis" / "results" / "threshold.json"))
    args = ap.parse_args()

    dev = ensure_flores(Path(args.flores_dir))
    directions = census_directions()
    print("calibrating directions:", directions)

    pair_dirs = []
    need = set()
    for d_ in directions:
        s, t = d_.split("->")
        if s not in LANG2F or t not in LANG2F:
            print(f"  (skip {d_}: no FLORES lang mapping)")
            continue
        need.add(LANG2F[s])
        need.add(LANG2F[t])
        pair_dirs.append((d_, LANG2F[s], LANG2F[t]))

    def read(code):
        return (dev / f"{code}.dev").read_text(encoding="utf-8").splitlines()

    flo = {c: read(c) for c in need}
    n_dev = len(next(iter(flo.values())))
    for c in flo:
        assert len(flo[c]) == n_dev, f"{c} has {len(flo[c])} lines != {n_dev}"
    uniq = sorted({x for c in need for x in flo[c]})
    uidx = {t: i for i, t in enumerate(uniq)}

    from sentence_transformers import SentenceTransformer
    print(f"loading LaBSE (cpu); embedding {len(uniq)} unique FLORES dev sentences ...")
    model = SentenceTransformer(LABSE, device="cpu")
    FE = np.asarray(model.encode(uniq, normalize_embeddings=True, batch_size=32,
                                 show_progress_bar=False))

    per_dir = {}
    pooled = []
    for d_, sc, tc in pair_dirs:
        cs = [float(np.dot(FE[uidx[flo[sc][i]]], FE[uidx[flo[tc][i]]])) for i in range(n_dev)]
        per_dir[d_] = _summ(cs)
        pooled += cs
        print(f"  {d_:10} n={len(cs)} p5={np.percentile(cs, 5):.4f} p50={np.percentile(cs, 50):.4f}")
    bar = round(float(np.percentile(pooled, 5)), 4)

    thr = dict(
        corpus="FLORES-200 dev (997 line-aligned sentences/direction)",
        source_sha256=FLORES_SHA256, source_url=FLORES_URL,
        directions=[d for d, _, _ in pair_dirs], n_pairs_pooled=len(pooled),
        pooled=_summ(pooled), per_direction=per_dir,
        chosen_bar=bar, chosen_rule="5th percentile of pooled faithful-pair LaBSE cosine",
        crosscheck_constant=dict(value=0.80, source="IndicTrans2",
                                 meaning="raw-cosine >=0.80 = strong semantic match"),
        note=("FLORES is prose-sentence-level; STRATA crossings are poetic LINES "
              "(shorter/denser). Threshold is an EXTERNAL reference floor, "
              "deliberately NOT self-calibrated on STRATA."),
    )
    Path(args.out).write_text(json.dumps(thr, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nPOOLED faithful n={len(pooled)}  5th-pct BAR = {bar}")
    print("wrote", args.out)


if __name__ == "__main__":
    main()
