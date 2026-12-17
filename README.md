# JSON Diff

A dependency-free CLI for reviewing changes between JSON configuration files.
Python 3.12+, Windows / Linux / macOS.

```console
python json_diff.py before.json after.json
python json_diff.py before.json after.json --json
python -m unittest -v
```

Example: changing `{"scan":{"enabled":true}}` to `{"scan":{"enabled":false}}`
reports `changed /scan/enabled` with both values.

- Compares parsed structures, not indentation or object-key order.
- Reports added, removed and changed values with JSON Pointer paths.
- Keeps array order significant and compares arrays by index.
- Treats different JSON/Python numeric representations strictly: `1` and `1.0` differ.
- Rejects duplicate object keys and nonstandard NaN / Infinity constants.
- Reads UTF-8 files, including files with a BOM. Never modifies input files.

Exit codes: `0` equal, `1` different, `2` read/parse error.
The JSON output is a change report, not an executable RFC 6902 patch.
Both documents are loaded into memory; intended for configuration files.
