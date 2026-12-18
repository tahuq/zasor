"""zasor: unit count.

Reads locale identifiers, one per line, splits each into subtags (language,
script, region, variants) and counts them. OK: canonical BCP 47 (``en-US``,
``zh-Hant-TW``). FIXABLE: valid but written as POSIX or in the wrong case
(``en_us``, ``de_DE.UTF-8``, ``sr_RS@latin`` loses its modifier); --apply
writes the canonical tag. WARN: not a locale (``C``, empty, a bad subtag) or
more than 4 subtags.

>>> canonical("en_us")
('en-US', 2)
>>> canonical("de_DE.UTF-8")
('de-DE', 2)
>>> canonical("zh-hant-tw")
('zh-Hant-TW', 3)
>>> canonical("es-419")
('es-419', 2)
>>> canonical("ca-ES-valencia")
('ca-ES-valencia', 3)
>>> canonical("C") is None, canonical("english") is None, canonical("en-US-a-b-c") is None
(True, True, True)
>>> check("en-US")
('OK', 'en-US', 2)
>>> check("pt_BR")
('FIXABLE', 'pt-BR', 2)
>>> check("xx9")[0]
'WARN'
>>> import tempfile, os
>>> p = os.path.join(tempfile.mkdtemp(), "l.txt")
>>> _ = open(p, "w").write("# locales\\nen-US\\nfr_ca\\nPOSIX\\n")
>>> run([p])
[OK] zasor locale=1 en-US (2 units)
[FIXABLE] zasor locale=2 fr_ca (2 units)
[WARN] zasor locale=3 POSIX
1
>>> run(["--json", "--first", "2", p])
[{"locale": 1, "status": "OK", "text": "en-US", "units": 2}, {"locale": 2, "status": "FIXABLE", "text": "fr_ca", "units": 2}]
1
>>> run(["--apply", "--no-output", p])
1
>>> open(p + ".fixed").read().splitlines()
['en-US', 'fr-CA', 'POSIX']
>>> run([])
2
"""
import json
import re
import sys

VERSION = "0.3.6"
USAGE = "usage: zasor [--json] [--from-stdin] [--no-output] [--first N] [--apply] FILE"
MAX_UNITS = 4


def canonical(tag):
    """Return (canonical_tag, unit_count), or None if tag is not a locale identifier."""
    base = re.split(r"[.@]", tag.strip(), maxsplit=1)[0]
    parts = [p for p in re.split(r"[-_]", base) if p] if base else []
    if not parts or len(parts) > MAX_UNITS or not re.fullmatch(r"[A-Za-z]{2,3}", parts[0]):
        return None
    out = [parts[0].lower()]
    rest = parts[1:]
    if rest and re.fullmatch(r"[A-Za-z]{4}", rest[0]):
        out.append(rest.pop(0).title())
    if rest and re.fullmatch(r"[A-Za-z]{2}|\d{3}", rest[0]):
        out.append(rest.pop(0).upper())
    for v in rest:
        if not re.fullmatch(r"[A-Za-z0-9]{5,8}|\d[A-Za-z0-9]{3}", v):
            return None
        out.append(v.lower())
    return "-".join(out), len(out)


def check(tag):
    """Return (status, canonical_or_original, units)."""
    got = canonical(tag)
    if got is None:
        return "WARN", tag.strip(), 0
    return ("OK" if got[0] == tag.strip() else "FIXABLE"), got[0], got[1]


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    opts = dict.fromkeys(("--json", "--from-stdin", "--no-output", "--apply"), False)
    first, paths = None, []
    args = list(argv)
    while args:
        a = args.pop(0)
        if a in opts:
            opts[a] = True
        elif a == "--first":
            try:
                first = int(args.pop(0))
                assert first > 0
            except (IndexError, ValueError, AssertionError):
                print("zasor: --first needs a positive integer", file=sys.stderr)
                return 2
        elif a.startswith("--"):
            print("zasor: unknown option " + a, file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if not opts["--from-stdin"] and len(paths) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        text = sys.stdin.read() if opts["--from-stdin"] else open(paths[0], encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as exc:
        print("zasor: cannot read input: %s" % exc, file=sys.stderr)
        return 2
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    findings, fixed, failed = [], [], 0
    for n, line in enumerate(lines[:first], 1):
        status, new, units = check(line)
        fixed.append(new)
        failed += status != "OK"
        findings.append({"locale": n, "status": status, "text": line[:70], "units": units})
        if not opts["--json"] and not opts["--no-output"]:
            print("[%s] zasor locale=%d %s%s" % (status, n, line[:70], " (%d units)" % units if units else ""))
    if opts["--json"] and not opts["--no-output"]:
        print(json.dumps(findings))
    if opts["--apply"] and not opts["--from-stdin"]:
        with open(paths[0] + ".fixed", "w", encoding="utf-8") as fh:
            fh.write("".join(l + "\n" for l in fixed))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
