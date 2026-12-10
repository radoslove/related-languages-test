---
license: cc-by-sa-4.0
language:
- bg
- bs
- cs
- hr
- mk
- sk
- sl
- sr
- uk
pretty_name: Related languages test
size_categories:
- n<1K
task_categories:
- text-classification
configs:
- config_name: slavic
  data_files: data/slavic/standard_mixing.tsv
  default: true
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
| Slavic | `data/slavic/` | bg, bs, cs, hr, mk, sk, sl, sr, uk | version 0, about 300 forms |
| Scandinavian | `data/scandinavian/` | nb, da, sv | planned |

A test of writing one language in several scripts (Interslavic in Latin, Cyrillic and
Glagolitic, Serbian in both of its alphabets) is planned as well.

## Where the data comes from

The forms are the reviewed overlay of the open-source Interslove keyboard
(`dictionary/verdicts.tsv` in https://github.com/radoslove/keyboard-interslavic), which
cleans frequency lists built from subtitles. A label enters only when a model reviewer and a
second, independent source agree — a normative dictionary (Hrvatski jezični portal, Fran,
Internetová jazyková příručka, goroh, rechnik.chitanka.info) or a regional label in
Wiktionary. Forms that are colloquial but native stay `standard`. Dictionary findings are
given as facts (form, usage label, link), never as quotations.

`tools/export_from_keyboard.py` rebuilds `data/slavic/standard_mixing.tsv` from the keyboard
repository.

## Corrections

Corrections are welcome as issues or pull requests: the form, the proposed label and a
source. The keyboard takes its data back from here. Confirmations and corrections from
people who type with the Interslove keyboard are planned as a further source, always as a
conscious, voluntary report.

## License

CC BY-SA 4.0 — see `LICENSE`. Labels drawing on Wiktionary are facts derived from
Wiktionary (CC BY-SA 4.0 / GFDL).
