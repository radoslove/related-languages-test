"""Export the test set from the Interslove keyboard's reviewed overlay.

Source: keyboard-interslavic/dictionary/verdicts.tsv (CC BY-SA 4.0). Only verdicts that
name a normative or lexicographic source are taken; frequency decisions (`demote`)
and verdicts without a source stay out.

    python -X utf8 tools/export_from_keyboard.py C:/Projects/keyboard-interslavic

Writes data/slavic/standard_mixing.tsv (the Slavic family; other families get their own folder):
    lang      ISO 639-1 code of the standard the form was found in
    form      the word form, in the script of that standard
    label     standard  - belongs to that standard
              neighbour - a form of a neighbouring standard, not normative here
    norm      for `neighbour`: the normative form, when the source names it
    source    URL of the source the verdict rests on
    reviewer  who decided (model reviewer + source, or the owner)
    date      RRMMDD
"""
import re
import sys
from pathlib import Path

SOURCED = re.compile(r"hjp|fran\.si|ujc|goroh|chitanka|juls|wiktionary|kaikki", re.I)


def main():
    kb = Path(sys.argv[1])
    sys.path.insert(0, str(kb / "tools"))
    from cross_leak import TO_CYR          # internal Latin -> Cyrillic, per language
    out = Path(__file__).resolve().parent.parent / "data" / "slavic" / "standard_mixing.tsv"
    rows, head = [], None
    for line in (kb / "dictionary" / "verdicts.tsv").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        c = line.split("\t")
        if head is None:
            head = c
            continue
        r = dict(zip(head, c))
        if r["verdict"] not in ("keep", "remove", "fix") or not SOURCED.search(r["source"]):
            continue
        lang = r["lang"]
        dec = (lambda s: "".join(TO_CYR[lang].get(ch, ch) for ch in s)) if lang in TO_CYR else (lambda s: s)
        label = "standard" if r["verdict"] == "keep" else "neighbour"
        norm = ""
        if r["verdict"] == "fix":
            norm = dec(r["target"])
        else:
            m = re.search(r"w normie: ([^|;,()]+)", r["reason"])
            norm = m.group(1).strip() if m and label == "neighbour" else ""
        rows.append([lang, dec(r["form"]), label, norm, (r["source"].split()[0] if r["source"].startswith("http") else r["source"]), r["who"], r["date"]])
    rows.sort()
    with out.open("w", encoding="utf-8", newline="\n") as f:
        f.write("lang\tform\tlabel\tnorm\tsource\treviewer\tdate\n")
        for x in rows:
            f.write("\t".join(x) + "\n")
    from collections import Counter
    print(len(rows), dict(Counter((x[0], x[2]) for x in rows)))


if __name__ == "__main__":
    main()
