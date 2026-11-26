# REBUILD

How to reproduce the paper's numbers and, if you want to rebuild the fetched
inputs from scratch, how to re-fetch and hash-check them.

## 1. Reproduce the paper's numbers (no external fetch needed for the census)

```
pip install -r requirements.txt
python instrument/publishable/linegrain_census_v6_63.py   # model-free; v6→v51 tripwire
python appendix/count_ledger.py                            # per-axis / pairs / retention / cosine
python appendix/ghost_lines.py                             # colour-ghost source lines
```

The census chain is model-free over the committed score legs; it regenerates
`findings_v6` + `findings_v51` and exits non-zero unless they reproduce exactly.

## 2. Reproduce the line-cosine, cutoff and figures (needs LaBSE)

```
python analysis/line_cosine.py --axis color --axis sound   # LaBSE (pinned revision)
python analysis/flores_cutoff.py                           # fetches FLORES-200 (sha-pinned)
python figures/make_fig1.py; python figures/make_fig2.py; python figures/make_fig3.py
python twobytwo.py --run
```

- LaBSE revision is pinned in `requirements.txt`
  (`836121a0533e5664b21c7aacc5d22951f2b8b25b`); CPU is sufficient.
- The committed `analysis/results/*.json` carry the full set of line-cosines;
  no extra fetch is needed to reproduce them.
- FLORES-200 (25 MB, CC BY-SA) is fetched by `flores_cutoff.py`, never vendored;
  only `threshold.json` is committed.

## 3. External inputs (`fetch_verify.sh` + `docs/rebuild_manifest.tsv`)

`./fetch_verify.sh` reads `docs/rebuild_manifest.tsv` and either prints it
(`--list`), hashes what is on disk against each pin (`--verify-local`), or
re-fetches each artifact into a directory and verifies it (`--fetch DIR`). This is
needed only to rebuild the axis / labeler `vectors/` tree from scratch — the
trained `.npz` and the committed score legs are already in the repository, so the
numbers in §1–§2 reproduce without any fetch.

The manifest is trimmed to the rows the colour+sound pipeline actually uses
(29 rows). They are:

- **Encoder:** `LaBSE`.
- **Whitening + axes:** `whitening_sample`, `whitening_48`, `coco2017_annotations`,
  `coco2017_val2017`, `cilin`, `sewrl` (HowNet), `audio_witness` (the colour and
  sound salience axes and the shared ZCA whitening).
- **Colour labeler:** `xkcd_rgb`, `color_lexicon`, `de_color_inventory` (upstream
  `de_dict_prose`), `fr_color_inventory` (upstream `fr` = GLAWI/EtymDB).
- **Sound labeler:** `wordnet30` (fetch unit `wndb_tar`), `erya_shiyue`,
  `erya_shitian`, `unihan_irgsources`, `guangyun`.
- **Census fold + news norms:** `unihan_zip` (the census reads `Unihan_Variants.txt`
  from it), `leipzig_en` / `leipzig_de` / `leipzig_fr` / `leipzig_zh` /
  `leipzig_zh_tokenized` (the per-language news norms, and the English whitening
  sample).
- **Latent / etymology:** `etym` (Skeat), `impression_norms` (CCFD truth-side
  context).
- **Calibration only:** `cmudict` — used by `trait_labelers.py` for the private
  `--calibrate` end-rhyme channel, not by any shipping field.

Rows that no colour+sound code or doc references were dropped: the other encoders
(`bge-m3`, `gbert-base`, `multilingual-e5-large`, `sikubert`, `sikuroberta`), the
`nltk_data` bundles (the paper's WordNet is the vendored `wordnet30` tree, not
nltk), `glove-wiki-gigaword-50`, `coco_cn` (×4), `places365` (×4), `lifespan`,
`ru`, `xeno_canto`, `gcide`, `kaikki_en`, `zh_dict_prose`, `hownet_sentiment`,
`html`, and the retired plant-axis Erya sections `erya_shicao` / `erya_shimu`.
