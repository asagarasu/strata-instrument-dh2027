# -*- coding: utf-8 -*-
"""GENERATING SCRIPT for the shared whitening transform.

Produces results/whitening_48.npz — the **shared v2 balanced whitening**
(mu, W) used by every salience ruler. This is one canonical transform: the
committed color/sound/… axis npz each embed a byte-identical copy of it, and
field_ruler_48.py and sound_ruler_v3_49.py load (mu, W) from here to put every
axis in the same whitened LaBSE space.

Provenance / de-coupling note
-----------------------------
Historically (mu, W) was bundled INSIDE illum_polarity_axis_48.npz (the
illumination-polarity axis file), so a sound/colour run loaded its whitening
from the illumination axis — an indefensible cross-axis dependency. The
illumination axis has since been retired (colour+sound-only instrument); the
whitening now has its own home in whitening_48.npz, and this script documents
its construction independently of any retired axis.

The committed whitening_48.npz is the ADOPTED artifact (identity-pinned in
docs/rebuild_manifest.tsv). It was taken byte-for-byte from the adopted
whitening run. Re-running this script requires COCO val2017 captions, the news
whitening sample, the zh cilin corpus and LaBSE, and (like every embedding
artifact in this repo) will not byte-match the committed npz (float + zip
non-determinism); it is provided as a faithful record of the derivation.

Deterministic: v2 balanced whitening (seed 48). mu = mean(embeddings);
W = V diag(1/sqrt(lambda + 1e-5)) V^T on cov(X - mu) (symmetric ZCA whitening).
batch_size=1 everywhere.
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
LEX = Path(__file__).resolve().parents[2] / "lexical_resources"
COCO = ROOT / "data/coco"
sys.path.insert(0, str(ROOT))
from sentence_transformers import SentenceTransformer

import json
import random

rng = random.Random(48)

# --- whitening sample: 1500 news + 1500 COCO val2017 captions + 3000 zh cilin lines ---
news = [l.strip() for l in (ROOT / "data/whitening_sample.txt").read_text(
    encoding="utf-8").splitlines() if l.strip()]
caps_json = json.loads((COCO / "annotations/captions_val2017.json").read_text())
all_caps = [a["caption"].strip() for a in caps_json["annotations"]]
zh_lines = []
for ln in (LEX / "cilin/词性-词义_合并结果.txt").read_text(encoding="gb18030").splitlines():
    toks = [t.split("/")[0] for t in ln.split() if "/" in t]
    s = "".join(toks)
    if 10 <= len(s) <= 60:
        zh_lines.append(s)
wh_news = rng.sample(news, 1500)
wh_caps = rng.sample(all_caps, 1500)
wh_zh = rng.sample(zh_lines, 3000)
wh = wh_news + wh_caps + wh_zh

model = SentenceTransformer(str(ROOT / "models/LaBSE"), device="cpu")


def embed(s):
    return np.asarray(model.encode(s, normalize_embeddings=True, batch_size=1))


print("whitening…", flush=True)
X = embed(wh)
mu = X.mean(axis=0)
vals, vecs = np.linalg.eigh(np.cov(X - mu, rowvar=False))
W = vecs @ np.diag(1.0 / np.sqrt(vals + 1e-5)) @ vecs.T

np.savez(ROOT / "results/whitening_48.npz", mu=mu, W=W)
print(f"→ results/whitening_48.npz  (mu {mu.shape} {mu.dtype}, W {W.shape} {W.dtype})")
