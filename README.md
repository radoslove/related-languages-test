---
license: cc-by-sa-4.0
language:
- be
- bg
- bs
- cs
- hr
- mk
- sk
- sl
- ru
- sr
- uk
- isv
- nb
- da
- sv
- pl
- de
- nl
- es
- fr
- it
- ro
pretty_name: Related languages test
size_categories:
- 1K<n<10K
task_categories:
- text-classification
configs:
- config_name: slavic
  data_files: data/slavic/standard_mixing.tsv
  default: true
- config_name: scandinavian
  data_files: data/scandinavian/standard_mixing.tsv
- config_name: romance
  data_files: data/romance/standard_mixing.tsv
- config_name: germanic
  data_files: data/germanic/standard_mixing.tsv
- config_name: english_in_subtitles
  data_files: data/english_in_subtitles/standard_mixing.tsv
- config_name: scripts
  data_files: data/scripts/script_pairs.tsv
---

# Related languages test

Does a language model (or a word list) keep closely related languages and standards apart?
Croatian `kazalište` and Serbian `pozorište`, Slovak `teda` and Czech `tedy`, Macedonian
`никогаш` and Bulgarian `никога` — a model trained on mixed web text tends to blur them.

Each row is a word form found in the word list of one standard, with a reviewed label:

| column | meaning |
|---|---|
| `lang` | ISO 639-1 code of the standard the form was found in |
| `form` | the word form, in the script of that standard |
| `label` | `standard` — belongs to that standard · `neighbour` — a form of a neighbouring standard, not normative here |
| `norm` | for `neighbour`: the normative form, when the source names it |
| `source` | the source the label rests on (normative dictionary, Wiktionary label) |
| `reviewer` | who decided |
| `date` | RRMMDD |

Data is grouped by language family, one folder each, same columns everywhere:

| family | folder | languages | state |
|---|---|---|---|
| Slavic | `data/slavic/` | be, bg, bs, cs, hr, mk, pl, ru, sk, sl, sr, uk | version 0, about 750 forms |
| Scandinavian | `data/scandinavian/` | da, nb, sv | version 0, about 80 forms; Norwegian Bokmål checked against Bokmålsordboka (ordbøkene.no, CC-BY 4.0) |
| Romance | `data/romance/` | es, fr, it, ro | version 0, about 170 forms |
| Germanic | `data/germanic/` | de, nl | version 0, about 70 forms |

## English in subtitles

`data/english_in_subtitles/standard_mixing.tsv` (config `english_in_subtitles`) is a different
kind of mixing: English words in the word lists of de, es, fr, it and nl, which come from
English dialogue and song lyrics left in the subtitles the lists were built from. Same columns;
`neighbour` here means an English form that is not a word of that language (`nl without`,
`fr have`), `standard` a word of that language that only looks English — a native homograph
(`nl want`, `fr place`, `de still`) or a loanword in real use (`sorry`, `okay`). A form is
labelled `neighbour` only when it is absent from that language's Wiktionary entries; about
1 300 forms, version 0.

## Scripts: one word, several alphabets

`data/scripts/script_pairs.tsv` (config `scripts`) holds the same word written in several
scripts, for testing whether a model can move a text between alphabets without inventing letters:

| column | meaning |
|---|---|
| `lang` | `isv` (Interslavic) or `sr` (Serbian) |
| `latin` | the word in Latin script |
| `cyrillic` | the same word in Cyrillic |
| `glagolitic` | Interslavic only: the same word in Glagolitic |

About 600 rows: the 300 most frequent words of each language in the Interslove keyboard's
lists, written with the keyboard's own conversion tables (`Script.kt` in the keyboard
repository, MIT), so the test writes exactly what the keyboard writes. Serbian uses the
standard one-to-one pairing of its two alphabets. The Glagolitic of Interslavic follows the
keyboard's table: `ja`, `ju`, `jo` as ligatures, every `dz` as dzelo `ⰷ`, `y` as `ⱏⰹ`.
This is the keyboard's convention and differs in places from other converters (for example
`@interslavic/utils` writes `y` as `ⱐⰹ` and `šč` as `ⱋ`); a `j` before a vowel is `ⰹ` even after
`l` or `n` (`poslědnji` → `ⱂⱁⱄⰾⱑⰴⱀⰹⰻ`). Cyrillic matches the standard Interslavic alphabet.

`tools/build_scripts.py <keyboard repo>` rebuilds the file; with `--check` it compares the file
with a fresh build, checks that every letter stays in its Unicode block, and must catch one
deliberately wrong letter.

## Where the data comes from

The forms are the reviewed overlay of the open-source Interslove keyboard
(`dictionary/verdicts.tsv` in https://github.com/radoslove/keyboard-interslavic), which
cleans frequency lists built from subtitles. A label enters only when a model reviewer and a
second, independent source agree — a normative dictionary (Hrvatski jezični portal, Fran,
Internetová jazyková příručka, goroh, rechnik.chitanka.info) or a regional label in
Wiktionary. Forms that are colloquial but native stay `standard`. Dictionary findings are
given as facts (form, usage label, link), never as quotations.

`tools/export_from_keyboard.py` rebuilds every `data/<family>/standard_mixing.tsv` from the
keyboard repository.

## Corrections

Corrections are welcome as issues or pull requests: the form, the proposed label and a
source. The keyboard takes its data back from here. Confirmations and corrections from
people who type with the Interslove keyboard are planned as a further source, always as a
conscious, voluntary report.

## License

CC BY-SA 4.0 — see `LICENSE`. Labels drawing on Wiktionary are facts derived from
Wiktionary (CC BY-SA 4.0 / GFDL).
