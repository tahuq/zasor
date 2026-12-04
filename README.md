# zasor

A tiny Python checker: unit count for locale identifiers, readable in one sitting.

Unit count checks for locale identifiers (python, single file, no dependencies)


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
- [FAQ](./FAQ.md): common questions about unit count
- [Changelog](./CHANGELOG.md): what changed in each release
- [Examples](./EXAMPLES.md): sample inputs and the reports they produce
- [Releases](https://github.com/tahuq/zasor/releases) and [wiki](https://github.com/tahuq/zasor/wiki)

## The problem

BCP 47 tags use hyphens while POSIX locales use underscores. That alone justifies a check. Add the fact that fallback chains decide what a user sees when a translation is missing.

## Setup

```sh
pip install git+https://github.com/tahuq/zasor
```

Zero dependencies; requires Python 3.10 or newer.

## Quick start

```sh
python -m zasor sample.locale
```

From code:

```python
from main import run

code = run(["--apply", "sample.locale"])
raise SystemExit(code)
```

Returns 0 if nothing was found, 1 if any check failed, 2 if the input could not be read.

## Command-line options

| Option | Effect |
|---|---|
| `--json` | emit a JSON array of findings |
| `--from-stdin` | take input on standard input |
| `--no-output` | only the exit status matters |
| `--first N` | check only the first N locales |
| `--apply` | write fixes to a new file |

## Checks

- Script subtags like zh-Hant matter more than region for Chinese.
- Plural rules vary: some languages have six plural forms.
- Sorting order depends on locale, not on code point order.

## Common questions

**Large inputs?**
It reads locales incrementally, so memory use stays low.

**Same input, same output?**
Yes, byte for byte.


## Not supported

Regional variants are recognised but not normalised.

## Reporting issues

Pull requests should add a test that fails before the fix.

## Reference

BCP 47 tags use hyphens while POSIX locales use underscores. Fallback chains decide what a user sees when a translation is missing. Script subtags like zh-Hant matter more than region for Chinese. Plural rules vary: some languages have six plural forms. Sorting order depends on locale, not on code point order. Number formatting swaps comma and period between locales.

## Example run

```
[OK] zasor locale=1 BCP 47 tags use hyphens while POSIX locales use underscores
[OK] zasor locale=2 fallback chains decide what a user sees when a translation i
[OK] zasor locale=3 script subtags like zh-Hant matter more than region for Chin
[FIXABLE] zasor locale=4 plural rules vary: some languages have six plural forms
[FIXABLE] zasor locale=5 sorting order depends on locale, not on code point order
[FIXABLE] zasor locale=6 number formatting swaps comma and period between locales
[FIXABLE] zasor locale=7 BCP 47 tags use hyphens while POSIX locales use underscores
[WARN] zasor locale=8 fallback chains decide what a user sees when a translation i
[OK] zasor locale=9 script subtags like zh-Hant matter more than region for Chin
```

## How it is tested

Tests run every check against small inputs and compare the result with a golden file. Regressions get a new golden file.

## Principles

Everything is a command-line option. Results on stdout, errors on stderr. Fails closed; options open it up.

## Releases

- 0.1.0 published as a GitHub release.
