"""Build data/scripts/script_pairs.tsv: the same word written in several scripts.

The tables are read from the Interslove keyboard's Android source
(`android-app/.../Script.kt`, MIT), so the test writes exactly what the keyboard writes:

  isv  Latin -> Cyrillic (`CYRILLIC`) and Latin -> Glagolitic (`GLAG_LETTERS`,
       `J_LIGATURE`, the j and dz rules of `glagolitic()`)
  sr   Latin -> Cyrillic (`CYRILLIC_SR`)

Words: the most frequent entries of the keyboard's own lists
(`dictionary/main_isv.combined`, `dictionary/main_sr.combined`), only words in the
standard letters of each alphabet.

Usage:  python -X utf8 tools/build_scripts.py <keyboard-interslavic dir> [--check]
  --check  rebuild in memory and compare with the file (gate), with a negative control:
           a row with one letter changed must be caught.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "data" / "scripts" / "script_pairs.tsv"
N = 300
ISV_LETTERS = set("abcčdeěfghijklmnoprsštuvyzž")
SR_LETTERS = set("abcčćdđefghijklmnoprsštuvzž")


def kt_unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda m: chr(int(m.group(1), 16)), s)


def block(text, head):
    i = text.index(head)
    j = text.index("\n    )", i)
    return re.sub(r"//[^\n]*", "", text[i:j])


def tables(repo):
    s = (Path(repo) / "android-app/app/src/main/kotlin/com/radoslove/interslavic/Script.kt").read_text(encoding="utf-8")
    pairs = lambda b: {kt_unesc(a): kt_unesc(c) for a, c in re.findall(r'"([^"]+)" to "([^"]+)"', b)}
    chars = lambda b: {kt_unesc(a): kt_unesc(c) for a, c in re.findall(r"'((?:\\u[0-9A-Fa-f]{4})|.)' to \"([^\"]+)\"", b)}
    return {
        "cyr_isv": pairs(block(s, "private val CYRILLIC = linkedMapOf(")),
        "cyr_sr": pairs(block(s, "private val CYRILLIC_SR = linkedMapOf(")),
        "glag": chars(block(s, "private val GLAG_LETTERS = mapOf(")),
        "jlig": chars(re.search(r"private val J_LIGATURE = mapOf\(([^\n]*)\)", s).group(1)),
    }


def cyrillic(latin, table):
    out, i = [], 0
    while i < len(latin):
        two = latin[i:i + 2] if i + 1 < len(latin) else None
        if two and two in table:
            out.append(table[two]); i += 2; continue
        out.append(table.get(latin[i], latin[i])); i += 1
    return "".join(out)


def glagolitic(latin, t):
    vowels = set("aeěiouy")
    out, i = [], 0
    while i < len(latin):
        c = latin[i]
        if c == "j":
            nxt = latin[i + 1] if i + 1 < len(latin) else None
            prev = latin[i - 1] if i > 0 else None
            lig = t["jlig"].get(nxt) if nxt else None
            if lig:
                out.append(lig); i += 2; continue
            out.append("ⰹ" if (nxt and nxt in vowels) or prev not in ("l", "n") else "ⱐ")
            i += 1
            continue
        if c == "d" and latin[i + 1:i + 2] == "z":
            out.append(t["glag"]["ẑ"]); i += 2; continue
        out.append(t["glag"].get(c, c)); i += 1
    return "".join(out)


def words(repo, lang, letters):
    ws = []
    for line in open(Path(repo) / f"dictionary/main_{lang}.combined", encoding="utf-8"):
        m = re.match(r"\s*word=([^,]+),f=", line)
        if m and set(m.group(1)) <= letters and m.group(1) not in ws:
            ws.append(m.group(1))
        if len(ws) >= N:
            break
    return ws


def rows(repo):
    t = tables(repo)
    out = []
    for w in words(repo, "isv", ISV_LETTERS):
        out.append(["isv", w, cyrillic(w, t["cyr_isv"]), glagolitic(w, t)])
    for w in words(repo, "sr", SR_LETTERS):
        out.append(["sr", w, cyrillic(w, t["cyr_sr"]), ""])
    return out


HEADER = "lang\tlatin\tcyrillic\tglagolitic"


def check_rows(rs, ref):
    bad = []
    refd = {(r[0], r[1]): r for r in ref}
    for r in rs:
        want = refd.get((r[0], r[1]))
        if want != r:
            bad.append(r)
        if any("\u0400" > ch or ch > "\u04ff" for ch in r[2]):
            bad.append(r + ["non-Cyrillic letter"])
        if r[3] and any("\u2c00" > ch or ch > "\u2c5f" for ch in r[3]):
            bad.append(r + ["non-Glagolitic letter"])
    return bad


def main():
    repo = sys.argv[1]
    rs = rows(repo)
    if "--check" in sys.argv:
        have = [l.split("\t") for l in OUT.read_text(encoding="utf-8").splitlines()[1:]]
        bad = check_rows(have, rs) + ([["count", len(have), len(rs)]] if len(have) != len(rs) else [])
        neg = [list(have[0])]
        neg[0][2] = neg[0][2][:-1] + "ж"     # one wrong letter
        if not check_rows(neg, rs):
            bad.append(["negative control not caught"])
        if bad:
            print("scripts: FAIL", bad[:5]); sys.exit(1)
        print(f"scripts: {len(have)} rows rebuilt identically, letters in their blocks, negative control caught")
        return
    OUT.write_text(HEADER + "\n" + "".join("\t".join(r) + "\n" for r in rs), encoding="utf-8", newline="\n")
    print(f"{OUT}: {len(rs)} rows")


if __name__ == "__main__":
    main()
