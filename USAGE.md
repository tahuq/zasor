# Using zasor

This usage guide shows how to run zasor on locale identifiers, from a one-off unit count check to a step in a CI job.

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
