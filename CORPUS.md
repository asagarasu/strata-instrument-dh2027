# CORPUS

The board × seat roster, the Google-Translate decision, the alignment
verification, and the sha256 of every shipped source/seat file.

## Roster (8 boards, 64 human translations) — MT seats removed (D1)

| board | source | translations (seats) |
|---|---|---|
| sonnet18 | en:shakespeare_1609 | de:bodenstedt_1862, de:george_1909, de:gildemeister_1871, de:regis_1836, de:wolff_1903, jp:tsubouchi, zh:gu_zhengkun, zh:liang_shiqiu, zh:liang_zongdai, zh:tu_an_1955 |
| qingqing (古詩十九首 II) | zh:gushi19_02 | de:bethge_1907, de:heilmann_1905, en:giles_1898, en:pound_1915, en:waley_1918, en:birrell, en:owen, en:watson, en:xu_yuanchong |
| tiaotiao (古詩十九首 X) | zh:gushi19_10 | de:forke_1899, en:waley_1918, en:birrell, en:owen, en:watson, en:xu_yuanchong |
| xibei (古詩十九首 V) | zh:gushi19_05 | en:waley_1918, en:birrell, en:owen, en:watson, en:xu_yuanchong |
| albatros | fr:baudelaire_1861 | de:george_1901, de:kalckreuth_1907, en:aggeler, en:campbell, en:dillon, en:leclercq, en:wilbur, zh:dai_wangshu, zh:guo_hongan, zh:qian_chunqi |
| correspondances | fr:baudelaire_1861 | de:george_1901, en:scott_1909, en:sturm_1906, en:aggeler, en:campbell, en:dillon, en:leclercq, en:wilbur, zh:dai_wangshu, zh:guo_hongan, zh:qian_chunqi |
| invitation | fr:baudelaire_1861 | en:aggeler, en:campbell, en:millay, en:wilbur, zh:dai_wangshu, zh:guo_hongan, zh:qian_chunqi |
| elevation | fr:baudelaire_1861 | en:aggeler, en:campbell, en:dillon, zh:dai_wangshu, zh:guo_hongan, zh:qian_chunqi |

Each seat id encodes language, translator surname and (where recorded) year —
the identifying key the instrument uses throughout (`findings_v6.aligned_via_file`,
the score legs, `corpus_breadth_runner_56.py` BOARDS). The board definitions carry
only that key plus a parse spec and an expected line count, so a fuller
bibliographic table (translator full name, edition, ISBN/URL) is not derivable
from them; it is left for a future pass. In-copyright modern translations ship as
line-count/alignment records with their text nulled.

## Google Translate control seats — REMOVED (decision D1)

This release removes the machine-translation control. The three Google Translate
control seats (`zh:google_translate` on sonnet18; `en:google_translate` on
tiaotiao and xibei) are dropped from both the corpus and the census of record.
The census is therefore over the **64 human translations**; the headline counts
changed accordingly. The source repo's full record (67 seats) remains the
historical artifact; this repo is the scoped public release. The capture-date and
engine-setting provenance of the three GT seats lived in a source-repo appendix
and is not reproduced here.

## Alignment verification

The five hand-built line-alignment maps (`instrument/corpus/alignments/*.json`)
are chair-verified and PI-approved and are used as law by the census
(`findings_v6.aligned_via_file`).

## sha256 of shipped source/seat files

(First 16 hex chars; full digests via `sha256sum`.)

```
415d9b569cb59585  baudelaire/en_target/scott_echoes_correspondances_1909.txt
12148b2b02ba27e0  baudelaire/en_target/sturm_correspondences_1906.txt
ee65d771103db367  baudelaire/fr_source/albatros_fr_1861.txt
0d3bf1f26c98b85c  baudelaire/fr_source/correspondances_fr_1861.txt
ff6b8fd882017771  baudelaire/fr_source/elevation_fr_1861.txt
6a4203d2d3f0122a  baudelaire/fr_source/invitation_au_voyage_fr_1861.txt
53e8898fbfadd868  ensemble/baudelaire_albatros/george_de_1901.md
176463bac134b06d  ensemble/baudelaire_albatros/kalckreuth_de_1907.md
3e354a4e45a9befc  ensemble/baudelaire_correspondances/george_de_1901.md
8938dd9c67cb6a95  ensemble/qingqing_hepancao/bethge_de_1907.md
4baa7e5e6156b2ba  ensemble/qingqing_hepancao/giles_en_1898.md
a7c71c2dcfd69848  ensemble/qingqing_hepancao/heilmann_de_1905.md
2d4f09b3791ac864  ensemble/qingqing_hepancao/pound_en_1915.md
09ac206f7f446b39  ensemble/qingqing_hepancao/waley_en_1918.md
a20095997e2c94f6  ensemble/sonnet_18/bodenstedt_de_1862.md
d62ae605fdf5506a  ensemble/sonnet_18/george_de_1909.md
be24f83238c3911f  ensemble/sonnet_18/gildemeister_de_1871.md
eb50559a12c8ec37  ensemble/sonnet_18/regis_de_1836.md
3a7102d2d2effcdb  ensemble/sonnet_18/wolff_de_1903.md
19ee7c0153886da7  ensemble/tiaotiao_qianniuxing/forke_de_1899.md
8aaa96259db9a6d3  ensemble/tiaotiao_qianniuxing/waley_en_1918.md
ad0f8ab737305cdb  ensemble/xibei_you_gaolou/waley_en_1918.md
c034783d8bf44670  sonnets/en_source/shakespeare_sonnet18_1609.txt
b89dbc7e07f637a9  sonnets/jp_target/tsubouchi_sonnet18.txt
f0f03216b8f56d54  tang_en/zh_source/gushi19shou_02_qingqing_hepan_cao.txt
bf311626f383b538  tang_en/zh_source/gushi19shou_05_xibei_you_gaolou.txt
66698795d35cb471  tang_en/zh_source/gushi19shou_10_tiaotiao_qianniuxing.txt
```

## Third-party inputs (fetched, not vendored)

LaBSE (Apache-2.0), MS-COCO 2017 captions (CC BY 4.0), AudioCaps (MIT) /
AudioSet (CC BY 4.0), FLORES-200 dev (CC BY-SA 4.0), HowNet via SE-WRL, Cilin,
Leipzig corpora (CC BY), WordNet/CMUdict/Unihan/爾雅/廣韻/xkcd, kaikki.org (de)
and GLAWI (fr) Wiktionary-derived (CC BY-SA). See `docs/DATA_PROVENANCE.md` and
`docs/rebuild_manifest.tsv`.
