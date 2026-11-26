# STRATA-instrument two-pager — appendix

Supplementary to the preprint. Two parts: the census count ledger (A.1) and the
colour-ghost source lines for the reader to judge (A.2). All counts are
reproduced model-free over this repository's committed census of record by
`appendix/count_ledger.py` (per-axis crossings, the pair and source-line counts,
retention, and the cosine-section counts) and `appendix/ghost_lines.py` (the
colour-ghost source lines). Every count is over the 64 human translations. The FLORES-calibrated cutoff is the pooled
FLORES-200 5th percentile, c = 0.7543 (displayed in the body rounded to 0.75).

## A.1 Count ledger

Corpus: 1,073 distinct (source-line × seat) pairs across 8 poems and 64 human
translations, 142 source lines, 2 typed axes. The census scores 1,822 triples (a
pair is scored on an axis only where the seat's domain covers it and the
source–target pair is not double-absent): colour 867, sound 955.

A crossing's source **carries** the axis as **stated** (an inventory word fires),
**latent** (a written or referent carrier, with no inventory word), or **ghost**
(the probe fires through the metre/token channel, with neither an inventory word
nor a carrier); the source is otherwise **absent**.

| colour axis (867 crossings) | count |
|---|---:|
| source stated (14 source lines) | 127 |
| source latent | 0 |
| source ghost | 438 |
| source absent (double-absent dropped) | 302 |
| retention over source-stated: kept (SURVIVAL 70 + ECHO 40 + PARTIAL-LOSS 1) / lost (DEFORMATION 16) | 111 / 16 |
| cosine set: source-carried with a line-cosine (stated 125 + ghost 437) | 562 |
| of 562: kept (stated-kept 111 + ghost-kept 280) / dropped | 391 / 171 |
| pooled median line-cosine (562) / kept median (391) / lost median (171) | 0.610 / 0.616 / 0.590 |
| kept below the cutoff c = 0.7543 | 307 / 391 (79%) |
| clean subset (source states a colour word, kept, with cosine) below cutoff | 86 / 111 (77%) |

*Colour cosine-set note (data provenance):* the colour line-cosine set is built
over the full local corpus, so every source-carried crossing that has an aligned
rendering line carries a cosine; 2 stated crossings and 1 ghost crossing have no aligned rendering
line (the translator merged or dropped the line) and sit outside the 562. The
colour axis has **no latent-carrier crossings** (latent n = 0); its carriers are
stated or ghost only.

| sound axis (955 crossings) | count |
|---|---:|
| source stated (6 source lines) | 35 |
| source latent | 10 |
| source ghost | 697 |
| source absent (double-absent dropped) | 213 |
| cosine set: source-carried with a line-cosine (stated 35 + latent 10 + ghost 696) | 741 |
| of 741: kept (stated 28 + latent 10 + ghost 520) / dropped | 558 / 183 |
| pooled median line-cosine (741) / kept median (558) / lost median (183) | 0.612 / 0.617 / 0.598 |
| kept below the cutoff c = 0.7543 | 443 / 558 (79%) |

Sound retention is reported over the source-**carried** set (stated + latent +
ghost) with a line-cosine, kept 558 of 741 (75%), matching the body. The medians
and kept-and-dropped overlap (Figure 3) are descriptive; because one source line
recurs across its translators the crossings are not independent, so no
significance test is reported (see body).

## A.2 Colour-ghost source lines (58 lines)

Source lines where the colour probe fires but no inventory word or carrier
accounts for it (`source_state = ghost`), all through the metre/token channel. A token is the line's trigger when deleting
it drops the colour reading by at least the calibrated cut, Δ ≥ 0.015 (the
per-axis 95th-percentile control cut used in the body); the **top trigger (Δ)**
column gives that token and the size of its drop, and **axis reading** is the
colour-axis value the probe assigns the whole line.
The reader weighs which carry implicit colour (e.g. 皎皎 bright white, 鬱鬱 lush
green, *lumineux*, *étoilées*) and which are probe noise (function words, metre).
No genuineness percentage is claimed.

| poem | source line | top trigger (Δ) | axis reading |
|---|---|---|---:|
| Shakespeare, Sonnet 18 (en) | Thou art more louely and more temperate: | temperate (0.026) | +0.045 |
|  | Rough windes do shake the darling buds of Maie, | Rough (0.024) | -0.021 |
|  | And Sommers lease hath all too short a date: | date (0.023) | -0.001 |
|  | Sometime too hot the eye of heauen shines, | shines (0.024) | +0.036 |
|  | By chance, or natures changing course vntrim'd: | vntrim'd (0.025) | +0.018 |
|  | But thy eternall Sommer shall not fade, | thy (0.015) | +0.012 |
|  | When in eternall lines to time thou grow'st, | When (0.028) | +0.046 |
|  | So long as men can breath or eyes can see, | long (0.018) | -0.006 |
|  | So long liues this, and this giues life to thee, | this (0.017) | +0.002 |
| 《青青河畔草》 Nineteen Old Poems II (zh) | 鬱鬱園中柳。 | 中柳 (0.023) | +0.017 |
|  | 皎皎當窗牖。 | 皎皎當 (0.064) | +0.013 |
|  | 今為蕩子婦。 | 子婦 (0.020) | +0.007 |
|  | 蕩子行不歸， | 歸 (0.028) | +0.023 |
| 《迢迢牵牛星》 Nineteen Old Poems X (zh) | 皎皎河汉女。 | 女 (0.018) | +0.040 |
|  | 终日不成章， | 不成 (0.019) | -0.017 |
|  | 河汉清且浅， | 清且 (0.052) | +0.024 |
|  | 相去复几许？ | 几许 (0.018) | +0.004 |
|  | 脉脉不得语。 | 脉脉 (0.017) | -0.017 |
| 《西北有高楼》 Nineteen Old Poems V (zh) | 上与浮云齐。 | 齐 (0.017) | -0.017 |
|  | 谁能为此曲？ | 谁 (0.022) | +0.026 |
|  | 无乃杞梁妻。 | 无乃杞 (0.024) | +0.014 |
|  | 清商随风发， | 清商 (0.055) | +0.017 |
|  | 中曲正徘徊。 | 正 (0.037) | +0.019 |
|  | 一弹再三叹， | 再三 (0.041) | +0.026 |
|  | 奋翅起高飞。 | 起高飞 (0.026) | +0.019 |
| Baudelaire, L'Albatros (fr) | Prennent des albatros, vastes oiseaux des mers, | albatros (0.032) | +0.009 |
|  | Le navire glissant sur les gouffres amers. | amers (0.050) | -0.029 |
| Baudelaire, Correspondances (fr) | La Nature est un temple où de vivants piliers | Nature (0.015) | -0.031 |
|  | Comme de longs échos qui de loin se confondent | longs (0.015) | +0.002 |
|  | Dans une ténébreuse et profonde unité, | unité (0.028) | -0.021 |
|  | Les parfums, les couleurs et les sons se répondent. | couleurs (0.030) | +0.015 |
|  | — Et d’autres, corrompus, riches et triomphants, | Et (0.017) | +0.000 |
| Baudelaire, L'Invitation au voyage (fr) | De ces ciels brouillés | ces (0.028) | +0.036 |
|  | Si mystérieux | Si (0.027) | +0.009 |
|  | Des meubles luisants, | meubles (0.025) | -0.002 |
|  | Décoreraient notre chambre ; | notre (0.031) | +0.010 |
|  | Les plus rares fleurs | plus (0.016) | +0.022 |
|  | Mêlant leurs odeurs | leurs (0.061) | -0.003 |
|  | Les riches plafonds, | riches (0.037) | +0.017 |
|  | Les miroirs profonds, | profonds (0.021) | -0.056 |
|  | La splendeur orientale, | splendeur (0.019) | -0.002 |
|  | Tout y parlerait | parlerait (0.017) | +0.003 |
|  | Vois sur ces canaux | ces (0.074) | +0.021 |
|  | Dormir ces vaisseaux | ces (0.027) | -0.015 |
|  | Ton moindre désir | Ton (0.023) | -0.003 |
|  | Les canaux, la ville entière, | entière (0.023) | -0.038 |
|  | Le monde s'endort | Le (0.018) | -0.026 |
|  | Dans une chaude lumière. | chaude (0.027) | -0.005 |
| Baudelaire, Élévation (fr) | Par delà le soleil, par delà les éthers, | delà (0.032) | -0.025 |
|  | Par delà les confins des sphères étoilées, | étoilées (0.068) | +0.047 |
|  | Et, comme un bon nageur qui se pâme dans l'onde, | nageur (0.017) | -0.016 |
|  | Envole-toi bien loin de ces miasmes morbides ; | ces (0.024) | +0.006 |
|  | Va te purifier dans l'air supérieur, | supérieur (0.020) | +0.001 |
|  | Et bois, comme une pure et divine liqueur, | pure (0.032) | -0.015 |
|  | S'élancer vers les champs lumineux et sereins ; | lumineux (0.031) | +0.046 |
|  | Vers les cieux le matin prennent un libre essor, | matin (0.019) | -0.018 |
|  | — Qui plane sur la vie, et comprend sans effort | sans (0.017) | -0.046 |
|  | Le langage des fleurs et des choses muettes ! | muettes (0.027) | -0.003 |

<!-- A colour-base-rates table from the gc163 draft was dropped (not referenced
by the body; its counts predated the current census). The two
parts kept are the count ledger (A.1) and the colour-ghost source lines (A.2),
both regenerated from the current census via appendix/count_ledger.py +
ghost_lines.py. Regenerate the base rates from the census if wanted back. -->
