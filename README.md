# STRATA — instrument, census and figures (DH2027)

Code, data and figures behind *"Translators Preserve Specific Axes That
Embedding Cosine Flattens"* (DH2027): the STRATA probe and line-state law, the
8-poem / 64-translation census of record, the line-cosine comparison with a
FLORES-calibrated cutoff, and the one-line 2×2 demonstration. The instrument
scores two axes, **colour** and **sound**.

## Reproduce (in order)

```
pip install -r requirements.txt          # LaBSE revision pinned in requirements.txt
python instrument/publishable/linegrain_census_v6_63.py
                                          # model-free; regenerates the census of record
                                          # (findings_v6 + findings_v51) and tripwires v6→v51
python analysis/line_cosine.py --axis color --axis sound
                                          # LaBSE; metrics-only JSON
python analysis/flores_cutoff.py          # fetches FLORES-200 (sha-pinned), writes threshold.json
python appendix/count_ledger.py           # per-axis / pair / retention / cosine-section counts
python appendix/ghost_lines.py            # the colour-ghost source lines (appendix A.3)
python figures/make_fig1.py               # source existence-form (re-runs the classifier, gated)
python figures/make_fig2.py               # axis survival (from findings_v6)
python figures/make_fig3.py               # colour line-cosine scatter (FLORES cutoff marked)
python twobytwo.py --run                  # the one-line 2×2 demonstration
```

The census chain is **model-free** over the committed score legs, so step 2
runs without any model and tripwires (`v6`→`v51` must reproduce exactly). The
line-cosine, FLORES and figure steps need LaBSE (CPU is fine). Everything runs
from the repository alone — no external corpus or environment variable is
needed; all rendering text is carried in the committed score legs.

## Environment / encoder

LaBSE is fetched from the HuggingFace Hub at the pinned revision
`836121a0533e5664b21c7aacc5d22951f2b8b25b` (see `requirements.txt`); never
vendored. A CPU torch build suffices (`device=cpu`, `batch_size=1`).

## Layout

- `instrument/` — the probe, line-state law, census scripts, committed score
  legs, and the corpus.
- `analysis/` — the line-cosine comparison and the FLORES cutoff.
- `appendix/` — the count ledger and the colour-ghost source lines.
- `figures/` — the three figure generators and their PNGs.
- `twobytwo.py` + `data/` + `results/` — the one-line 2×2 demonstration.
- `paper/` — the render and appendix.
- `docs/` — this provenance and rebuild documentation.

See also `CORPUS.md` (board × seat roster, alignment, shas),
`docs/DATA_PROVENANCE.md` (which corpus/resource feeds which axis and labeler),
and `docs/REBUILD.md` (how to reproduce the numbers and re-fetch the inputs).

## Note on the census

This repo ships the MT-removed census: the three Google Translate control seats
are dropped (decision D1). The paper's "64 canonical human translations" is
therefore literally the corpus here.

## Citation

> Anneliese Lu. *Translators Preserve Specific Axes That Embedding Cosine
> Flattens.* DH2027.
>
> Zenodo DOI: [to fill]

## License

MIT (code) and CC BY 4.0 (text and figures); corpus and third-party inputs
retain their own licences. See `LICENSE`, `CORPUS.md`, and
`docs/rebuild_manifest.tsv`.
