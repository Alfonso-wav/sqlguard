# sqlguard (Python)

Offline SQL migration danger linter. Catches `DROP TABLE/DATABASE/SCHEMA`, `TRUNCATE`, `DELETE`/`UPDATE` without `WHERE`, `ADD COLUMN NOT NULL` without `DEFAULT`, `ALTER TYPE`, and `DROP COLUMN` — ignoring `--` and `/* ... */` comments as well as string literals.

![sqlguard live demo](docs/demo.png)

## Tutorial

### 1. Scan SQL files or a migrations directory
```bash
python sqlguard.py migrations/*.sql
python sqlguard.py migrations/
```

### 2. Fail on warnings too (`--strict`) or emit JSON
```bash
python sqlguard.py migrations/ --strict --json
cat migration.sql | python sqlguard.py --stdin
```

### Exit Codes
- `0`: No critical findings (and no warnings when `--strict` is set)
- `1`: One or more critical findings (or warnings with `--strict`)
- `2`: File/path not found or invalid arguments

## Tests
```bash
python -m unittest test_sqlguard.py -v
```

License: MIT (2026).
