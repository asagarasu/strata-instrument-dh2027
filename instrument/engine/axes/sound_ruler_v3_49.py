# -*- coding: utf-8 -*-
"""SOUND SALIENCE RULER v3 — register-orthogonalized (#49, 07-17 midday).
PRE-REGISTERED: header written + committed BEFORE the run. Her go:
07-17 midday ("you are good to go with v3?" — new sitting, her word).
Surgery precedent: the physical dark ruler ⊥ valence (house method).

CONSTRUCTION (identical pools to v2 by seed; one declared operation):
  Rebuild v2's pos/neg/corpus pools deterministically (seeds 49/4949/
  48 — same draws). axis_raw = mean(pos) − mean(neg), as v2.
  SPLIT-HALF corpus estimates (new, and the honest part): the
  lexicon-free pools (ac_nohit 400, coco_nohit_hold 400) split by
  index parity → corpus_axis_A (even halves) and corpus_axis_B (odd
  halves). v3 axis = unit(axis_raw − (axis_raw·A)A) — orthogonalized
  against A ONLY; B stays untouched for the out-of-sample check.
  TRANSFER NEGATIVES: fresh 400 coco_nohit draw (seed 494949),
  disjoint from axis-neg and corpus pools — v2 reused its corpus
  pool here; v3 decouples them (declared improvement, noted for
  comparability).

REGISTERED GAUGES + PREDICTIONS:
  1. Certificate < 1e-6 or abort.
  2. LEAKAGE, out-of-sample: |cos(v3_axis, corpus_axis_B)|.
     PREDICTION: < 0.3 (the orthogonalization generalizes across
     halves). 0.3–0.5 = partial; > 0.5 = corpus direction is not
     one direction, surgery insufficient — report, no re-cutting.
  3. TRANSFER AUC (coco_hit vs FRESH negatives): CORE. PREDICTION:
     CI excludes .5; point ≥ .565 (v2's .595 minus .03 allowance —
     orthogonalization may cost some genuinely-shared variance).
     Hope, not requirement: ≥ v2.
  4. Battery (stream-identical to v2's split — both scripts draw
     Random(48) for battery only): PREDICTION: LOCKED within ±.05 of
     v2's .768. A drop > .05 = the corpus direction was carrying
     real sound content in zh — reported as a finding, not failure.
  5. Dev union + referent-only (both truths, v3 axis): reported with
     CIs, pilot-scale, no threshold theater. For the record: v2 was
     union .657 [.487–.812] / referent .672 [.510–.829].
  No retuning after results. If v3 beats v2 on leakage AND holds
  transfer/battery, v3 becomes the shelf's flagged-lifted candidate
  pending her eyes; if not, v2-flagged + v1-clean stand as filed.
"""
import csv
import glob
import hashlib
import json
import random
import os
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(os.environ.get("STRATA_ROOT") or Path(__file__).resolve().parents[1])
sys.path.insert(0, str(ROOT))
from sentence_transformers import SentenceTransformer

LEX = Path(os.environ.get("STRATA_LEX") or Path(__file__).resolve().parents[2] / "lexical_resources")
AW = LEX / "audio_witness"
MARK = Path(os.environ.get("STRATA_MARK") or Path(__file__).resolve().parents[2] / "marking")
COCO = ROOT / "data/coco"
rng = random.Random(49)

DEVICE_VALUES = {"repetition", "repetitive", "rhyme", "rhyming",
                 "onomatopoeia", "echo", "alliteration",
                 "叠字", "重复", "重複", "押韵", "押韻",
                 "双声", "雙聲", "叠韵", "疊韻"}

SEEDS = {"MusicTool|乐器", "MakeSound|发声", "sound|声音", "music|音乐"}
zh_lex, en_lex = set(), set()
wc = we = None
for ln in open(LEX / "sewrl/datasets/HowNet.txt", encoding="utf-8"):
    if ln.startswith("W_C="):
        wc = ln[4:].strip() or None
    elif ln.startswith("W_E="):
        we = ln[4:].strip() or None
    elif ln.startswith("DEF="):
        if any(s in ln for s in SEEDS):
            if wc and re.search(r"[㐀-鿿]", wc):
                zh_lex.add(wc)
            if we and re.fullmatch(r"[A-Za-z][A-Za-z-]*", we):
                en_lex.add(we.lower())
        wc = we = None
zh_lex, en_lex = sorted(zh_lex), sorted(en_lex)
print(f"lexicons: zh {len(zh_lex)} · en {len(en_lex)}")
EN_RE = re.compile(r"\b(" + "|".join(map(re.escape, en_lex)) + r")\b", re.I)

ac_hit, ac_nohit = [], []
seen = set()
for f in ("train", "val", "test"):
    for row in csv.DictReader(open(AW / f"audiocaps/{f}.csv", encoding="utf-8")):
        cap = row["caption"].strip()
        if cap in seen:
            continue
        seen.add(cap)
        key = (row["youtube_id"], int(float(row["start_time"])))
        (ac_hit if EN_RE.search(cap) else ac_nohit).append((key, cap))
pos = rng.sample(ac_hit, 400)
ac_nohit_s = rng.sample(ac_nohit, 400)

caps_json = json.loads((COCO / "annotations/captions_val2017.json").read_text())
coco_all = list(dict.fromkeys(a["caption"].strip() for a in caps_json["annotations"]))
coco_hit = [c for c in coco_all if EN_RE.search(c)]
coco_nohit = [c for c in coco_all if not EN_RE.search(c)]
neg = rng.sample(coco_nohit, 400)
rng2 = random.Random(4949)
coco_hit_s = rng2.sample(coco_hit, min(400, len(coco_hit)))
neg_set = set(neg)
coco_nohit_hold = rng2.sample([c for c in coco_nohit if c not in neg_set], 400)
rng3 = random.Random(494949)
used = neg_set | set(coco_nohit_hold)
transfer_neg = rng3.sample([c for c in coco_nohit if c not in used], 400)
print(f"pools rebuilt: pos 400 · neg 400 · ac_nohit 400 · coco_hold 400 · transfer_neg 400 (fresh)")

rng48 = random.Random(48)
zh_shuf = zh_lex[:]
rng48.shuffle(zh_shuf)
adopt_w, lock_w = zh_shuf[:len(zh_shuf)//2], zh_shuf[len(zh_shuf)//2:]
zh_lines, field_free = [], []
for ln in (LEX / "cilin/词性-词义_合并结果.txt").read_text(encoding="gb18030").splitlines():
    toks = [t.split("/")[0] for t in ln.split() if "/" in t]
    s = "".join(toks)
    if 10 <= len(s) <= 60:
        zh_lines.append(s)
        if not any(w in s for w in zh_lex):
            field_free.append(s)
def items_of(words):
    out = []
    for w in words:
        hits = [s for s in zh_lines if w in s]
        for s in rng48.sample(hits, min(2, len(hits))):
            out.append((s, w))
    return out
adopt_items, lock_items = items_of(adopt_w), items_of(lock_w)
n_ctl = max(len(adopt_items), len(lock_items))
controls = []
for s in rng48.sample(field_free, min(n_ctl, len(field_free))):
    L = rng48.choice([1, 2])
    st = rng48.randrange(0, max(1, len(s) - L))
    controls.append((s, s[st:st+L]))
print(f"battery: adoption {len(adopt_items)} · locked {len(lock_items)} · controls {len(controls)}")

def sheet_units():
    units = []
    for sheet in sorted(glob.glob(str(MARK / "sheets/sheet_*.md"))):
        poem = Path(sheet).stem.replace("sheet_", "")
        if poem in ("albatros", "correspondances", "haiku_basho"):
            continue
        for ln in open(sheet, encoding="utf-8"):
            g = re.match(r"^([LU]\d+)\s+(.+)$", ln.strip())
            if g:
                units.append((poem, g.group(1), g.group(2)))
    return units
sys.path.insert(0, str(MARK / "tools"))
from agreement import load_map
V34 = load_map(str(MARK / "map_session_20260711/map_v34_PREPARED.txt"))
def truths_of(units):
    union_m, ref_m = set(), set()
    for poem in {p for p, _, _ in units}:
        for f in glob.glob(str(MARK / "normalized" / f"*_{poem}.txt")):
            for ln in open(f, encoding="utf-8"):
                g = re.match(r"^([LU]\d+)\s*:\s*(.*)$", ln.strip())
                if not g:
                    continue
                for pair in g.group(2).split(";"):
                    parts = [x.strip() for x in pair.strip().split(",")]
                    if not parts or not parts[0]:
                        continue
                    fld = V34.get(parts[0].lower(), parts[0].lower())
                    if fld != "sound":
                        continue
                    union_m.add((poem, g.group(1)))
                    val = parts[1].lower() if len(parts) > 1 and parts[1] else None
                    if val is None or val not in DEVICE_VALUES:
                        ref_m.add((poem, g.group(1)))
    u = np.array([(p, x) in union_m for p, x, _ in units])
    r = np.array([(p, x) in ref_m for p, x, _ in units])
    return u, r
units = sheet_units()
truth_u, truth_r = truths_of(units)

npz = np.load(ROOT / "results/whitening_48.npz")
mu, W = npz["mu"], npz["W"]
model = SentenceTransformer(str(ROOT / "models/LaBSE"), device="cpu")
def embed(s):
    return np.asarray(model.encode(s, normalize_embeddings=True, batch_size=1))
def wemb(E):
    E = (E - mu) @ W
    return E / np.linalg.norm(E, axis=1, keepdims=True)
def unit(v):
    return v / np.linalg.norm(v)
inventory = list(dict.fromkeys(
    [c for _, c in pos] + neg + [c for _, c in ac_nohit_s] + coco_hit_s
    + coco_nohit_hold + transfer_neg
    + [s for s, _ in adopt_items + lock_items]
    + [s.replace(w, "", 1) for s, w in adopt_items + lock_items]
    + [s for s, _ in controls] + [s.replace(w, "", 1) for s, w in controls]
    + [t for _, _, t in units]))
print(f"embedding {len(inventory)} texts ×2 (certificate)…", flush=True)
E1 = embed(inventory)
order = np.random.RandomState(49).permutation(len(inventory))
E2 = np.empty_like(E1)
E2[order] = embed([inventory[i] for i in order])
drift = float(np.max(np.abs(E1 - E2)))
print(f"certificate: {drift:.2e}")
if drift > 1e-6:
    sys.exit(1)
WE = dict(zip(inventory, wemb(E1)))

axis_raw = unit(np.mean([WE[c] for _, c in pos], axis=0) - np.mean([WE[c] for c in neg], axis=0))
acA = [WE[c] for i, (_, c) in enumerate(ac_nohit_s) if i % 2 == 0]
acB = [WE[c] for i, (_, c) in enumerate(ac_nohit_s) if i % 2 == 1]
coA = [WE[c] for i, c in enumerate(coco_nohit_hold) if i % 2 == 0]
coB = [WE[c] for i, c in enumerate(coco_nohit_hold) if i % 2 == 1]
corpus_A = unit(np.mean(acA, axis=0) - np.mean(coA, axis=0))
corpus_B = unit(np.mean(acB, axis=0) - np.mean(coB, axis=0))
print(f"corpus A·B cos (halves agree?): {float(corpus_A @ corpus_B):.3f}")
axis = unit(axis_raw - float(axis_raw @ corpus_A) * corpus_A)
leak_B = float(abs(axis @ corpus_B))
leak_raw_B = float(abs(axis_raw @ corpus_B))
print(f"leakage vs held-out corpus_B: raw {leak_raw_B:.3f} → v3 {leak_B:.3f}  (registered: <0.3)")

def auc_ci(pos_s, neg_s, seed=49):
    pos_s, neg_s = np.asarray(pos_s), np.asarray(neg_s)
    U = sum((x > neg_s).sum() + 0.5 * (x == neg_s).sum() for x in pos_s)
    a = U / (len(pos_s) * len(neg_s))
    rs = np.random.RandomState(seed)
    boots = []
    for _ in range(2000):
        p2 = pos_s[rs.randint(0, len(pos_s), len(pos_s))]
        n2 = neg_s[rs.randint(0, len(neg_s), len(neg_s))]
        u = sum((x > n2).sum() + 0.5 * (x == n2).sum() for x in p2)
        boots.append(u / (len(p2) * len(n2)))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return float(a), float(lo), float(hi)

t_auc = auc_ci([float(WE[c] @ axis) for c in coco_hit_s],
               [float(WE[c] @ axis) for c in transfer_neg])
print(f"TRANSFER AUC (fresh negs): {t_auc[0]:.3f} [{t_auc[1]:.3f}–{t_auc[2]:.3f}]")

def battery(items):
    per_word = {}
    for s, w in items:
        d = float(WE[s] @ axis) - float(WE[s.replace(w, "", 1)] @ axis)
        per_word.setdefault(w, []).append(d)
    ctl = np.array([float(WE[s] @ axis) - float(WE[s.replace(w, "", 1)] @ axis)
                    for s, w in controls])
    flat = [d for v in per_word.values() for d in v]
    U = sum((d > ctl).sum() + 0.5 * (d == ctl).sum() for d in flat)
    auc = U / (len(flat) * len(ctl))
    words = sorted(per_word)
    rs = np.random.RandomState(49)
    boots = []
    for _ in range(2000):
        sel = [words[i] for i in rs.randint(0, len(words), len(words))]
        f2 = [d for w in sel for d in per_word[w]]
        u = sum((d > ctl).sum() + 0.5 * (d == ctl).sum() for d in f2)
        boots.append(u / (len(f2) * len(ctl)))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return auc, float(lo), float(hi), len(flat)
a_auc = battery(adopt_items)
l_auc = battery(lock_items)
print(f"battery adoption: AUC {a_auc[0]:.3f} [{a_auc[1]:.3f}–{a_auc[2]:.3f}] n={a_auc[3]}")
print(f"battery LOCKED:   AUC {l_auc[0]:.3f} [{l_auc[1]:.3f}–{l_auc[2]:.3f}] n={l_auc[3]}")

sc = np.array([float(WE[t] @ axis) for _, _, t in units])
out_dev = {}
for tname, tr in (("union", truth_u), ("referent_only", truth_r)):
    a = auc_ci(sc[tr], sc[~tr])
    out_dev[tname] = {"auc": a[0], "ci95": [a[1], a[2]], "n_pos": int(tr.sum())}
    print(f"dev v3 vs {tname:13s}: {a[0]:.3f} [{a[1]:.3f}–{a[2]:.3f}] ({int(tr.sum())} pos)")

sha = hashlib.sha256(axis.tobytes()).hexdigest()[:16]
np.savez(ROOT / "results/sound_salience_axis_v3_49.npz", mu=mu, W=W, axis=axis,
         corpus_A=corpus_A, corpus_B=corpus_B)
json.dump({"construct": "sound salience v3 = v2 raw axis ⊥ corpus_A (split-half)",
           "space": "shared v2 whitening", "certificate": drift, "seed": 49,
           "axis_sha256_16": sha,
           "gauges": {"corpus_halves_cos": float(corpus_A @ corpus_B),
                      "leakage_B_raw": leak_raw_B, "leakage_B_v3": leak_B,
                      "transfer_auc_fresh_negs": t_auc,
                      "battery": {"adoption": a_auc, "locked": l_auc},
                      "dev": out_dev}},
          open(ROOT / "results/sound_ruler_v3_49.json", "w"), indent=1)
print(f"→ results/sound_ruler_v3_49.json · axis sha {sha}")
