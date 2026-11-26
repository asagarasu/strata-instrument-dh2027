# STRATA — data provenance

*Human-readable provenance map: which corpus/resource feeds which axis and
labeler. The machine-readable fetch list (source, version, sha256 per artifact)
is `docs/rebuild_manifest.tsv`; `artifact_id` values in parentheses are its keys.
Axis-construction scripts were run before release and are archival only (under
`instrument/engine/axes/`); the trained `.npz` are what the census uses, under
`instrument/engine/results/`.*

## 1. Axes — construction corpora

Two axes ship as `.npz` under `instrument/engine/results/`:
`color_salience_axis_48.npz` and `sound_salience_axis_v3_49.npz`. Encoder:
**LaBSE**, revision `836121a0533e5664b21c7aacc5d22951f2b8b25b`, CPU,
`normalize_embeddings=True`, `batch_size=1`.

Both axes live in one shared **ZCA-whitened** space. The whitening `(mu, W)` is
fit once on 1500 Leipzig-EN news lines (`whitening_sample`) + 1500 COCO-val2017
captions + 3000 Cilin lines, and is stored as the **standalone** file
`instrument/engine/results/whitening_48.npz` `{mu, W}` (`W` is symmetric, i.e.
ZCA). Both build scripts load it — `field_ruler_48.py` and `sound_ruler_v3_49.py`
each `np.load(.../whitening_48.npz)`. (This whitening was re-homed 2026-11 into
its own file; it was previously the copy bundled in the now-retired illumination
axis npz. See the `whitening_48` row in `docs/rebuild_manifest.tsv`.) Each axis is
the unit mean-difference between a positive and a negative pool in that whitened
space.

| axis (npz) | field | positive / negative pool | corpora (`artifact_id`) | build script |
|---|---|---|---|---|
| `color_salience_axis_48` | colour | COCO captions containing a HowNet colour-word (DEF-head sememe ∈ {red\|红, white\|白, green\|绿, black\|黑, yellow\|黄, blue\|蓝, purple\|紫, colored\|彩}) ∧ an image-chroma-above-median witness (val2017 images) − matched-n negatives | HowNet (`sewrl`) · COCO captions + images (`coco2017_annotations`, `coco2017_val2017`) · Cilin (`cilin`) | `engine/axes/field_ruler_48.py --field color` |
| `sound_salience_axis_v3_49` | sound | AudioCaps captions containing a HowNet sound-word (any-position DEF containment of {MusicTool\|乐器, MakeSound\|发声, sound\|声音, music\|音乐}) − COCO-caption negatives; corpus split-half orthogonalised | HowNet (`sewrl`) · AudioCaps (`audio_witness`) · COCO captions (`coco2017_annotations`) · Cilin (`cilin`) | `engine/axes/sound_ruler_v3_49.py` |

The HowNet word lists are read from `sewrl/datasets/HowNet.txt`; COCO captions
from `coco/annotations/captions_val2017.json`; the colour chroma witness from the
`coco/val2017` image files.

## 2. Labelers — lexical resources

The boolean trait labeler `instrument/marking/tools/trait_labelers.py`
(`label_unit`) emits **two fields, colour and sound** — "does this line *say* this
field", as a boolean plus a citable receipt. It reads a `vectors/` tree
(regenerable from `rebuild_manifest.tsv`, fetched not shipped) plus the committed
colour/sound variant maps and the fr/de build legs.

| labeler | resources (`artifact_id`) |
|---|---|
| colour | Berlin & Kay 11 basics (inline) · xkcd single-token survey names (`xkcd_rgb`) · 中国传统色 144 compound names + the en colour variant fold (`color_lexicon`) · 禮記·玉藻 五色 (inline) · fr leg B&K12 ∪ GLAWI adj colour-sense (`fr_color_inventory`, upstream GLAWI = `fr`) · de leg B&K12-de ∪ kaikki German adj colour-sense (`de_color_inventory`, upstream `de_dict_prose`) |
| sound (word) | WordNet 3.0 auditory ~-closure (`wordnet30`, fetch unit `wndb_tar`) + the en sound variant fold (`audio_witness`) · 爾雅釋樂 definienda (`erya_shiyue`) · Unihan radical 180 音 (`unihan_irgsources`) · 廣韻 gloss-head sound seeds (`guangyun`); a temporal-collision drop consults 爾雅釋天 (`erya_shitian`) + 廣韻 (`guangyun`) |

The fr and de colour legs are language-gated (consulted only on `lang=='fr'` /
`lang=='de'`); every other language's output is byte-identical whether or not
those build trees are present.

The older DEVICE-tier sound labeler (叠字/雙聲/叠韵/alliteration, which used
CMUdict and 廣韻) was retired in the colour+sound refactor and is no longer a
shipping field. `cmudict` is retained in the manifest only because
`trait_labelers.py` still references it for the private `--calibrate` end-rhyme
channel (not part of the public reproducibility path); the shipping colour+sound
labelers do not use it.

## 3. Census & corpus

- **Census of record:** `instrument/reports/findings_v6_linegrain_0729_63.json`
  (coverage-graded; **1822** scored comparisons — colour 867 + sound 955 — over
  the 64 human translations; the three Google Translate control seats are removed,
  decision D1; tripwired against `findings_v51` every run via
  `linegrain_census_v6_63.py`).
- **Corpus** (`instrument/corpus/`, shipped set): en (Shakespeare Sonnet 18,
  1609 Quarto), zh classical (古詩十九首: 青青河畔草, 迢迢牽牛星, 西北有高樓),
  fr (Baudelaire: L'Albatros, Correspondances, L'Invitation au voyage,
  Élévation), de (sonnet-18 ensemble + Baudelaire ensemble), jp (Tsubouchi).
  Line-alignment maps are chair-verified and PI-approved (used as law by the
  census). Full per-seat roster and shas in `CORPUS.md`.

## 4. Fetch list (hashes)

Every external artifact — source URL, version, sha256 — is in
`docs/rebuild_manifest.tsv`, trimmed to the rows the colour+sound pipeline uses.
`./fetch_verify.sh` parses the manifest (`--list`), hashes what is on disk
(`--verify-local`), or re-fetches and hash-checks each row (`--fetch DIR`); it
resolves the manifest in `docs/`. FLORES-200 is fetched separately by
`analysis/flores_cutoff.py` (sha-pinned; only `threshold.json` is committed).

## 5. Known / under-attested items

`whitening_sample` (exact Leipzig pack/year unrecoverable — stated); `cmudict`
version (the file is headerless); Erya source pages (ctext.org, inferred). LaBSE
is pinned (revision above). Per-row notes are in `docs/rebuild_manifest.tsv`.
