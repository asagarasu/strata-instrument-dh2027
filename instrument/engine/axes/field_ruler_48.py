# -*- coding: utf-8 -*-
"""FIELD SALIENCE RULERS — color / sound (#48, 07-16; REDUCED to colour+sound
2026-11 DH2027 refactor — the plant/temporal field specs were retired; the SOUND
pre-registration block and the construction prose below are kept as history).
Shared v2 whitened space (mu/W from whitening_48.npz — declared).

CONSTRUCTION (per field, all derived):
  zh lexicon: HowNet W_C whose DEF HEAD sememe ∈ declared set.
  en lexicon: HowNet W_E, same rule (single-token alpha only).
  SALIENCE axis (presence contrast): COCO captions containing an
    en-lexicon word (∧ witness agreement where a witness exists:
    plant → instance annotation contains a plantish object;
    color → image chroma above median; temporal → NO witness,
    disclosed) MINUS matched-n caption sample containing none.
  Holdout: image-parity split-half; d′ reported.
  BATTERY (zh, adoption/locked split BY WORD, seed 48): items = HIT
    sentences containing the word (≤2/word). Metric: AUC of
    Δ(field word) vs Δ(length-matched control span from field-free
    sentences); cluster bootstrap CI by word. No estimator contest
    (mean adopted program-wide) → adoption half = split-half check,
    LOCKED half = headline, scored once.
  DEV EVALUATION: line projection vs human field-presence marks
    (v3.4 map, union over markers), AUC + bootstrap CI.
  Certificates on every encode inventory. Provenance JSON with IDs,
  seeds, checksums. batch_size=1 everywhere.

SOUND (added #49, 07-16 — PRE-REGISTERED, this block written before
its first run; #48's text above unchanged):
  sememes: her sound-referent seeds VERBATIM (marking/tools/
    sound_referent.py, her definition 07-15 — the four seeds the
    organ ENACTS; the docstring's fifth "Sound|声" never entered its
    SEEDS tuple and is not smuggled in here). Rule: any-position DEF
    containment, matched exactly as the organ matches (substring in
    the raw DEF line) — any-position sanctioned by her 07-16 ruling
    on NEEDS_HER item 3; applied to zh (W_C) and en (W_E) alike.
  witness: NONE — COCO carries no audio truth (disclosed, temporal
    precedent). A "soundish instance categories" proxy would be a
    chair-authored witness rule → offered in NEEDS_HER, not enacted.
  REGISTERED PREDICTION: sound is FIGURE in language, not ground
    (temporal's failure mode does not apply — "sound-free" text
    exists at scale): holdout d′ ≥ 2.0; battery LOCKED AUC CI
    excluding .5, point expected in the plant–color band (.65–.80);
    dev AUC > .5 with CI reported at face value (dev positive count
    UNSEEN at registration — construction is dev-blind, review-brief
    rule 2). If the locked CI includes .5: documented negative at
    face value, no retuning, construct question filed to NEEDS_HER.
Usage: field_ruler_48.py --field color|sound
"""
import hashlib
import json
import random
import os
import re
import sys
import glob
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(os.environ.get("STRATA_ROOT") or Path(__file__).resolve().parents[1])
sys.path.insert(0, str(ROOT))
from sentence_transformers import SentenceTransformer

LEX = Path(os.environ.get("STRATA_LEX") or Path(__file__).resolve().parents[2] / "lexical_resources")
MARK = Path(os.environ.get("STRATA_MARK") or Path(__file__).resolve().parents[2] / "marking")
COCO = ROOT / "data/coco"
FIELD = sys.argv[sys.argv.index("--field") + 1]
SPECS = {
    "color": {"sememes": {"red|红", "white|白", "green|绿", "black|黑",
                          "yellow|黄", "blue|蓝", "purple|紫", "colored|彩"},
              "witness": "chroma", "dev_fields": {"color"}},
    "sound": {"sememes": {"MusicTool|乐器", "MakeSound|发声",
                          "sound|声音", "music|音乐"},
              "witness": None, "dev_fields": {"sound"}, "rule": "any"},
}
S = SPECS[FIELD]
rng = random.Random(48)

# ---- derived lexicons (head-sememe rule) ----
RE_SEM = re.compile(r"[A-Za-z~][A-Za-z0-9 ]*\|[^\s{}:=,]+")
zh_lex, en_lex = set(), set()
wc = we = None
for ln in open(LEX / "sewrl/datasets/HowNet.txt", encoding="utf-8"):
    if ln.startswith("W_C="):
        wc = ln[4:].strip() or None
    elif ln.startswith("W_E="):
        we = ln[4:].strip() or None
    elif ln.startswith("DEF="):
        if S.get("rule") == "any":  # sound: her organ's own matching
            hit = any(s in ln for s in S["sememes"])
        else:  # head-sememe rule (color), unchanged
            toks = [t for t in RE_SEM.findall(ln) if not t.startswith("~")]
            hit = bool(toks) and toks[0] in S["sememes"]
        if hit:
            if wc and re.search(r"[㐀-鿿]", wc):
                zh_lex.add(wc)
            if we and re.fullmatch(r"[A-Za-z][A-Za-z-]*", we):
                en_lex.add(we.lower())
        wc = we = None
zh_lex, en_lex = sorted(zh_lex), sorted(en_lex)
print(f"[{FIELD}] lexicons: zh {len(zh_lex)} · en {len(en_lex)}")
if len(zh_lex) < 40 or len(en_lex) < 15:
    print("derivation too thin — ABORT, log to NEEDS_HER"); sys.exit(2)
EN_RE = re.compile(r"\b(" + "|".join(map(re.escape, en_lex)) + r")\b", re.I)

# ---- COCO pools + witness ----
caps_json = json.loads((COCO / "annotations/captions_val2017.json").read_text())
by_img = {}
for a in caps_json["annotations"]:
    by_img.setdefault(a["image_id"], []).append(a["caption"].strip())
witness_ok = None
if S["witness"] == "chroma":
    print("measuring chroma…", flush=True)
    chroma = {}
    for p in sorted(q for q in (COCO / "val2017").glob("*.jpg") if not q.name.startswith("._")):
        with Image.open(p) as im:
            chroma[int(p.stem)] = float(np.asarray(
                im.convert("HSV"))[:, :, 1].mean())
    med = float(np.median(list(chroma.values())))
    witness_ok = lambda i: chroma.get(i, 0) > med

pos_pool, neg_pool = [], []
for i, cs in by_img.items():
    for c in cs:
        if EN_RE.search(c):
            if witness_ok is None or witness_ok(i):
                pos_pool.append((i, c))
        else:
            neg_pool.append((i, c))
n_pos = min(400, len(pos_pool))
pos = rng.sample(pos_pool, n_pos)
neg = rng.sample(neg_pool, n_pos)
print(f"probes: {n_pos} field-captions (witness={S['witness']}) vs {n_pos} neutral")

# ---- battery items ----
zh_shuf = zh_lex[:]
rng.shuffle(zh_shuf)
adopt_w, lock_w = zh_shuf[:len(zh_shuf)//2], zh_shuf[len(zh_shuf)//2:]
zh_lines, field_free = [], []
ZH_ANY = set("".join(zh_lex))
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
        for s in rng.sample(hits, min(2, len(hits))):
            out.append((s, w))
    return out
adopt_items, lock_items = items_of(adopt_w), items_of(lock_w)
n_ctl = max(len(adopt_items), len(lock_items))
controls = []
for s in rng.sample(field_free, min(n_ctl, len(field_free))):
    L = rng.choice([1, 2])
    st = rng.randrange(0, max(1, len(s) - L))
    controls.append((s, s[st:st+L]))
print(f"battery: adoption {len(adopt_items)} · locked {len(lock_items)} · controls {len(controls)}")

# ---- dev sheets + truth ----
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
def truth_of(units):
    marked = set()
    for poem in {p for p, _, _ in units}:
        for f in glob.glob(str(MARK / "normalized" / f"*_{poem}.txt")):
            for ln in open(f, encoding="utf-8"):
                g = re.match(r"^([LU]\d+)\s*:\s*(.*)$", ln.strip())
                if not g:
                    continue
                fs = {V34.get(x.strip().split(",")[0].strip().lower(),
                              x.strip().split(",")[0].strip().lower())
                      for x in g.group(2).split(";") if x.strip()}
                if fs & S["dev_fields"]:
                    marked.add((poem, g.group(1)))
    return np.array([(p, u) in marked for p, u, _ in units])
units = sheet_units()
truth = truth_of(units)
print(f"dev: {len(units)} units, {int(truth.sum())} {FIELD}-marked")

# ---- embed everything (shared space), certificate ----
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
    [c for _, c in pos] + [c for _, c in neg]
    + [s for s, _ in adopt_items + lock_items]
    + [s.replace(w, "", 1) for s, w in adopt_items + lock_items]
    + [s for s, _ in controls] + [s.replace(w, "", 1) for s, w in controls]
    + [t for _, _, t in units]))
print(f"embedding {len(inventory)} texts ×2 (certificate)…", flush=True)
E1 = embed(inventory)
order = np.random.RandomState(48).permutation(len(inventory))
E2 = np.empty_like(E1)
E2[order] = embed([inventory[i] for i in order])
drift = float(np.max(np.abs(E1 - E2)))
print(f"certificate: {drift:.2e}")
if drift > 1e-6:
    sys.exit(1)
WE = dict(zip(inventory, wemb(E1)))

axis = unit(np.mean([WE[c] for _, c in pos], axis=0)
          - np.mean([WE[c] for _, c in neg], axis=0))
# holdout: image-parity on pos, index-parity on neg
ax_tr = unit(np.mean([WE[c] for i, c in pos if i % 2 == 0], axis=0)
           - np.mean([WE[c] for k, (_, c) in enumerate(neg) if k % 2 == 0], axis=0))
sp = np.array([float(WE[c] @ ax_tr) for i, c in pos if i % 2 == 1])
sn = np.array([float(WE[c] @ ax_tr) for k, (_, c) in enumerate(neg) if k % 2 == 1])
dprime = float((sp.mean() - sn.mean()) / np.sqrt(0.5 * (sp.var() + sn.var())))
print(f"holdout d′: {dprime:.2f}")

def battery(items):
    per_word = {}
    for s, w in items:
        d = float(WE[s] @ axis) - float(WE[s.replace(w, "", 1)] @ axis)
        per_word.setdefault(w, []).append(d)
    ctl = [float(WE[s] @ axis) - float(WE[s.replace(w, "", 1)] @ axis)
           for s, w in controls]
    ctl = np.array(ctl)
    flat = [d for v in per_word.values() for d in v]
    U = sum((d > ctl).sum() + 0.5 * (d == ctl).sum() for d in flat)
    auc = U / (len(flat) * len(ctl))
    words = sorted(per_word)
    rs = np.random.RandomState(48)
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
pos_s, neg_s = sc[truth], sc[~truth]
U = sum((x > neg_s).sum() + 0.5 * (x == neg_s).sum() for x in pos_s)
dev_auc = U / (len(pos_s) * len(neg_s))
rs = np.random.RandomState(48)
boots = []
for _ in range(2000):
    p2 = pos_s[rs.randint(0, len(pos_s), len(pos_s))]
    n2 = neg_s[rs.randint(0, len(neg_s), len(neg_s))]
    u = sum((x > n2).sum() + 0.5 * (x == n2).sum() for x in p2)
    boots.append(u / (len(p2) * len(n2)))
lo, hi = np.percentile(boots, [2.5, 97.5])
print(f"dev salience AUC vs human {FIELD} marks: {dev_auc:.3f} "
      f"[{lo:.3f}–{hi:.3f}] ({int(truth.sum())} pos/{len(units)})")

sha = hashlib.sha256(axis.tobytes()).hexdigest()[:16]
np.savez(ROOT / f"results/{FIELD}_salience_axis_48.npz", mu=mu, W=W, axis=axis)
json.dump({"field": FIELD, "construct": f"lexical {FIELD}-salience axis",
           "space": "shared v2 whitening", "certificate": drift,
           "axis_sha256_16": sha, "seed": 48,
           "lexicon_sizes": {"zh": len(zh_lex), "en": len(en_lex)},
           "sememes": sorted(S["sememes"]), "witness": S["witness"],
           "probes": {"n_pos": n_pos,
                      "pos_image_ids": sorted({i for i, _ in pos})},
           "holdout_dprime": dprime,
           "battery": {"adoption": a_auc, "locked": l_auc,
                       "n_words": [len(adopt_w), len(lock_w)]},
           "dev_eval": {"auc": dev_auc, "ci95": [float(lo), float(hi)],
                        "n_pos": int(truth.sum()), "n_units": len(units)}},
          open(ROOT / f"results/{FIELD}_ruler_48.json", "w"), indent=1)
print(f"→ results/{FIELD}_ruler_48.json · axis sha {sha}")
