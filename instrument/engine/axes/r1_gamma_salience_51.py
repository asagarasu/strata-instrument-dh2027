# -*- coding: utf-8 -*-
"""R1-gamma — CLEAN-ROOM REVALIDATION, salience fields (color / plant
/ sound-realized). #51, 2026-07-19. PRE-REGISTERED: this header +
committed inputs BEFORE the run, per the R1 program's standing go
(codex_triage.md R1: "chair, one registered run; her go"; the
illumination leg ran as R1-alpha/beta d323f44/60439a8; the remaining
fields "queue behind the same harness" — RULERS.md banner, #50a
letter, #50 bequest). Chair status: #51, unexposed (SEAL_BREACH
terminal entry: quarantine-by-personnel; seal holds for successor).
This run consults NO marks of any kind: word-list batteries + Cilin/
Leipzig corpora only; dev sheets and the sealed exam pack untouched.

WHAT IT REPAIRS (review F2/F3/F12 for the three salience shelf
credentials, invalidated as substring-built — color .790 / plant
.712 / sound-v3 .783 are EXPLORATORY pending this run):
  F2 — TOKEN-TRUE items: eval word = exact corpus token (Cilin tags /
    jieba-posseg), host POS not in {nh,ns,ni,nz,ws,nr,nt,eng};
    deletion removes the token, never a substring. LATENT tier
    (layer-pair doctrine, her 波黑 class): single-char eval graphs
    INSIDE >=2-char host tokens, host NOT itself in the field's full
    lexicon (STRENGTHENED vs R1-beta, which excluded eval words only
    — an adoption-half host would leak realized signal into the
    latent row; declared here, choice-free), names allowed.
  F3 — battery hash-disjoint from the axes' ACTUAL whitening sample:
    all three axes live in the illum-v2 shared space whose whitening
    drew 3000 zh_HIT lines; those lines are replayed + verified
    (r1_gamma_split_replay_51.py, cap_ids MATCH) and every item/
    control sentence with a matching sha256 is excluded. R1-beta's
    fresh 3000-line whitening draw entered no reported number
    (r1_clean_room_light_50.py:273 placeholder no-op; scoring is in
    each shipped axis's own space, as here) — the draw is therefore
    NOT repeated; stated plainly rather than re-performed as gesture.
  F12 — rarity by EXACT token frequency, median split, word-clustered
    bootstrap CI on the rare−common AUC gap. Report-only.

EVAL WORD SETS (choice-free, era-authentic — results/
r1_gamma_eval_words_51.json, ALL VERIFIED): each shipped ruler's own
seed-48 LOCKED half, stream-replayed and certified against recorded
provenance (color: pos_image_ids match + 55 locked items · plant:
match + 102 · sound: 989-lexicon + 145 items). Spent-as-words,
re-measured honestly (R1 illumination precedent). No cleaning rules
applied: the sweep's both-carrier/AA drops are polarity/classical-
family arrangements with no salience analog (declared).

METRIC (the shipped batteries' own form, token-true): per-item
delta = score(sentence) − score(sentence minus token) on the field's
SHIPPED axis, scored in that axis's OWN npz space. Realized-tier
AUC of target deltas vs length-matched field-free control deltas,
word-clustered bootstrap CI (2000x, controls fixed) — the exact
form behind the invalidated credentials, so numbers are comparable.
Field-free = no full-lexicon word as substring (the era batteries'
own control rule, strictest available) + F3 hash exclusion.
CONTROLS: per realized item, delete a random non-name token of the
same length from a free sentence (R1-beta form, <=200-sentence
search window per target).

AXES SCORED (REDUCED to colour+sound, 2026-11 DH2027 refactor; the plant leg and
the illumination R1-alpha/beta history below are kept as record only):
color -> color_salience_axis_48.npz · sound -> sound_salience_axis_v3_49.npz
(the promoted shelf ruler = CREDENTIAL TARGET) with
sound_salience_axis_48.npz (v1 clean-construction reference) beside
it as a report-only continuity row (R1-beta's 48-axis-beside-v3
pattern).

REGISTERED BANDS (fields independent — a floor fire aborts that
field only):
  1. Certificates < 1e-6 (batch_size=1 + re-order replay) gate each
     field's inventory.
  2. Floors: realized >= 15 words with >= 1 item each, else that
     field records ABORT and issues no number (R1-alpha precedent).
  3. DECISION RULE (pre-committed): the field's shipped-axis
     realized-tier token-true AUC >= .60 -> RE-CREDENTIALED at
     development tier with that number; < .60 -> flagged UNVALIDATED
     pending redesign. Latent tier / |Δ| separation / rarity gap /
     sound-v1 continuity: report-only at any n.
  4. Pins: model config hashes + weight sizes, corpus + eval-words +
     whitening-hash-set sha256s, battery sha, per-item unit manifest
     in the result JSON; registration commit recorded by the result
     commit. Dev tier per R6: confirmatory remains the sealed exams.
"""
import hashlib
import json
import random
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from sentence_transformers import SentenceTransformer

LEX = Path("/path/to/strata-lab/lexical_resources")
NAME_POS = {"nh", "ns", "ni", "nz", "ws", "nr", "nt", "eng"}

def sha16(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]

frozen = json.load(open(ROOT / "results/r1_gamma_eval_words_51.json"))
if not frozen["all_verified"]:
    print("eval-words file not verified — refusing to run")
    sys.exit(3)
WH_EXCL = set(frozen["whitening_zh_hashes"])

# ---- tokenized corpus (R1-beta form: Cilin + Leipzig) ----
CILIN = LEX / "cilin/词性-词义_合并结果.txt"
LEIP = LEX / "leipzig_zh/leipzig_tokenized.txt"
sents = []
for ln in CILIN.read_text(encoding="gb18030").splitlines():
    toks = []
    for t in ln.split():
        parts = t.split("/")
        if len(parts) >= 2 and parts[0]:
            toks.append((parts[0], parts[1]))
    s = "".join(w for w, _ in toks)
    if 10 <= len(s) <= 60 and toks:
        sents.append((toks, s))
n_cilin = len(sents)
for ln in open(LEIP, encoding="utf-8"):
    toks = []
    for t in ln.split():
        if "/" in t:
            w, p = t.rsplit("/", 1)
            if w:
                toks.append((w, p))
    s = "".join(w for w, _ in toks)
    if 10 <= len(s) <= 60 and toks:
        sents.append((toks, s))
print(f"tokenized sentences: {len(sents)} (cilin {n_cilin} + leipzig)")
tokfreq_all = {}
for toks, _s in sents:
    for w, _p in toks:
        tokfreq_all[w] = tokfreq_all.get(w, 0) + 1

model = SentenceTransformer(str(ROOT / "models/LaBSE"), device="cpu")
mpin = {}
for f in ("config.json", "modules.json"):
    p = ROOT / "models/LaBSE" / f
    if p.exists():
        mpin[f] = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
for wf in sorted((ROOT / "models/LaBSE").glob("*.safetensors")) + \
          sorted((ROOT / "models/LaBSE").glob("*.bin")):
    mpin[f"{wf.name}_size"] = wf.stat().st_size

def cert_embed(texts, tag):
    def emb(ts):
        return np.asarray(model.encode(ts, normalize_embeddings=True,
                                       batch_size=1))
    E1 = emb(texts)
    order = np.random.RandomState(48).permutation(len(texts))
    E2 = np.empty_like(E1)
    E2[order] = emb([texts[i] for i in order])
    d = float(np.max(np.abs(E1 - E2)))
    print(f"  certificate[{tag}] ({len(texts)}): {d:.2e}", flush=True)
    if d > 1e-6:
        sys.exit(1)
    return E1, d

def axis_scores(npz_path, key, E_raw):
    z = np.load(npz_path)
    E = (E_raw - z["mu"]) @ z["W"]
    E /= np.linalg.norm(E, axis=1, keepdims=True)
    return E @ z[key]

def auc_ctl(deltas_by_key, ctl, B=2000, seed=48):
    keys = sorted(deltas_by_key)
    ctl = np.asarray(ctl)
    flat = [d for k in keys for d in deltas_by_key[k]]
    U = sum((d > ctl).sum() + 0.5 * (d == ctl).sum() for d in flat)
    auc = U / (len(flat) * len(ctl))
    rs = np.random.RandomState(seed)
    boots = []
    for _ in range(B):
        sel = [keys[i] for i in rs.randint(0, len(keys), len(keys))]
        f2 = [d for k in sel for d in deltas_by_key[k]]
        u = sum((d > ctl).sum() + 0.5 * (d == ctl).sum() for d in f2)
        boots.append(u / (len(f2) * len(ctl)))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return [float(auc), float(lo), float(hi), len(flat), len(keys)]

FIELDS = {
    "color": {"axes": {"shipped": ("results/color_salience_axis_48.npz", "axis")}},
    "sound": {"axes": {"shipped": ("results/sound_salience_axis_v3_49.npz", "axis"),
                       "v1_continuity": ("results/sound_salience_axis_48.npz", "axis")}},
}
out = {"pins": {"model": mpin,
                "cilin_sha": hashlib.sha256(CILIN.read_bytes()).hexdigest()[:16],
                "leipzig_sha": hashlib.sha256(LEIP.read_bytes()).hexdigest()[:16],
                "eval_words_sha": hashlib.sha256(
                    (ROOT / "results/r1_gamma_eval_words_51.json").read_bytes()
                ).hexdigest()[:16],
                "whitening_excl_sha": sha16("".join(sorted(WH_EXCL)))},
       "fields": {}}

for field, spec in FIELDS.items():
    print(f"\n========== {field} ==========", flush=True)
    fz = frozen["fields"][field]
    full_lex = set(fz["zh_lex"])
    eval_w = set(fz["eval_words"])
    chars = {c for w in eval_w if len(w) == 1 for c in w}
    rng = random.Random(48)
    realized_pool, latent_pool, free = {}, {}, []
    for toks, s in sents:
        excl_wh = sha16(s) in WH_EXCL
        hit = False
        for i, (w, p) in enumerate(toks):
            if w in eval_w:
                hit = True
                if p not in NAME_POS and not excl_wh:
                    realized_pool.setdefault(w, []).append((toks, i))
            elif len(w) >= 2 and w not in full_lex:
                for c in w:
                    if c in chars:
                        hit = True
                        if not excl_wh:
                            latent_pool.setdefault(c, []).append((toks, i))
                        break
        if not hit and not excl_wh and not any(x in s for x in full_lex):
            free.append(toks)
    def sample_items(pool, cap=2):
        it = []
        for w in sorted(pool):
            for toks, i in rng.sample(pool[w], min(cap, len(pool[w]))):
                it.append((w, toks, i))
        return it
    realized = sample_items(realized_pool)
    latent = sample_items(latent_pool)
    n_rw = len({w for w, _, _ in realized})
    print(f"REALIZED {len(realized)} items / {n_rw} words · "
          f"LATENT {len(latent)} items / {len({w for w, _, _ in latent})} graphs · "
          f"free pool {len(free)}")
    if n_rw < 15:
        print(f"[{field}] REALIZED FLOOR UNMET — ABORT (no number issued)")
        out["fields"][field] = {"floor": {"realized_words": n_rw},
                                "verdict": "ABORT — floor fired"}
        continue
    controls = []
    for w, toks, i in realized:
        L = len(toks[i][0])
        cands = [(t, j) for t in rng.sample(free, min(200, len(free)))
                 for j, (tw, tp) in enumerate(t)
                 if len(tw) == L and tp not in NAME_POS]
        if cands:
            controls.append(rng.choice(cands))
    print(f"controls: {len(controls)} (length-matched)")

    def join(toks, skip=None):
        return "".join(w for k, (w, _) in enumerate(toks) if k != skip)

    items = []
    for w, toks, i in realized:
        items.append(("realized", w, join(toks), join(toks, i), toks[i][1]))
    for c, toks, i in latent:
        items.append(("latent", c, join(toks), join(toks, i),
                      f"{toks[i][0]}/{toks[i][1]}"))
    for toks, i in controls:
        items.append(("control", toks[i][0], join(toks), join(toks, i),
                      toks[i][1]))
    inv = list(dict.fromkeys([x for _, _, f, m, _ in items for x in (f, m)]))
    E_raw, cert = cert_embed(inv, field)
    IDX = {t: k for k, t in enumerate(inv)}

    fres = {"floor": {"realized_words": n_rw}, "certificate": cert,
            "n": {"realized_items": len(realized), "latent_items": len(latent),
                  "controls": len(controls)}, "axes": {}}
    for axname, (path, key) in spec["axes"].items():
        sc = axis_scores(ROOT / path, key, E_raw)
        deltas = {"realized": {}, "latent": {}}
        for kd, kkey, f, m, _meta in items:
            if kd in deltas:
                deltas[kd].setdefault(kkey, []).append(
                    float(sc[IDX[f]] - sc[IDX[m]]))
        ctl = [float(sc[IDX[f]] - sc[IDX[m]])
               for kd, _, f, m, _ in items if kd == "control"]
        row = {}
        row["realized_auc"] = auc_ctl(deltas["realized"], ctl)
        row["latent_auc"] = (auc_ctl(deltas["latent"], ctl)
                             if deltas["latent"] else None)
        tdel = [abs(d) for v in deltas["realized"].values() for d in v]
        row["medabs_target_vs_control"] = [float(np.median(tdel)),
                                           float(np.median(np.abs(ctl)))]
        # rarity gap (F12): rare vs common eval words by exact token freq
        per = deltas["realized"]
        med = float(np.median([tokfreq_all.get(w, 0) for w in per]))
        rs = np.random.RandomState(48)
        ctl_a = np.asarray(ctl)
        def auc_of(ws):
            f2 = [d for w in ws for d in per[w]]
            if not f2:
                return None
            u = sum((d > ctl_a).sum() + 0.5 * (d == ctl_a).sum() for d in f2)
            return u / (len(f2) * len(ctl_a))
        words = sorted(per)
        gaps = []
        for _ in range(2000):
            sel = [words[i] for i in rs.randint(0, len(words), len(words))]
            r = auc_of([w for w in sel if tokfreq_all.get(w, 0) <= med])
            c = auc_of([w for w in sel if tokfreq_all.get(w, 0) > med])
            if r is not None and c is not None:
                gaps.append(r - c)
        if gaps:
            lo, hi = np.percentile(gaps, [2.5, 97.5])
            row["rarity_gap_rare_minus_common"] = [float(np.median(gaps)),
                                                   float(lo), float(hi)]
        fres["axes"][axname] = row
        ra = row["realized_auc"]
        la = row["latent_auc"]
        print(f"axis {axname}: REALIZED AUC {ra[0]:.3f} [{ra[1]:.3f}–{ra[2]:.3f}] "
              f"n={ra[3]}/{ra[4]}w"
              + (f" · LATENT {la[0]:.3f} [{la[1]:.3f}–{la[2]:.3f}] n={la[3]}"
                 if la else " · LATENT none")
              + f" · med|Δ| tgt {row['medabs_target_vs_control'][0]:.4f}"
                f" vs ctl {row['medabs_target_vs_control'][1]:.4f}")
        if "rarity_gap_rare_minus_common" in row:
            g = row["rarity_gap_rare_minus_common"]
            print(f"   rarity gap: {g[0]:+.3f} [{g[1]:+.3f}–{g[2]:+.3f}]")
    shipped = fres["axes"]["shipped"]["realized_auc"]
    fres["verdict"] = ("RE-CREDENTIALED (development tier)"
                       if shipped[0] >= 0.60 else "UNVALIDATED — redesign")
    print(f"DECISION [{field}]: shipped realized AUC {shipped[0]:.3f} → "
          f"{fres['verdict']}")
    fres["items"] = [{"tier": kd, "key": k, "text": f, "masked": m, "meta": me}
                     for kd, k, f, m, me in items]
    out["fields"][field] = fres

json.dump(out, open(ROOT / "results/r1_gamma_salience_51.json", "w"),
          indent=1, ensure_ascii=False)
print("\n→ results/r1_gamma_salience_51.json")
