# STATUS

## What was built

Trade Job Log CLI (`tjl`) — a local-first command line tool for electricians, plumbers, and HVAC technicians to log jobs, materials, hours, and invoices.

- `trade_job_log/money.py` — Decimal-based money math (add, subtract, multiply, tax, format) so invoice totals always add up.
- `trade_job_log/storage.py` — local JSON storage (`trade_jobs.json` by default): add jobs, materials, labor hours; job summaries; invoice rendering; CSV export.
- `trade_job_log/cli.py` — argparse CLI: `job add/list/total/invoice`, `material add`, `hours add`, `export --out`.
- `tests/test_money.py`, `tests/test_storage.py`, `tests/test_cli.py` — 19 tests, all passing.
- `pyproject.toml` — installs the `tjl` command via `pip install -e .`; verified build + install in a clean venv.
- `README.md` — warm, beginner-friendly Usage section with copy-paste commands, a full worked example, and `--data` usage note; credits Asdale Dynamics, LLC.
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC.
- `idea.md` — quality-gate step 0 verdict: BUILD.

## How to run

```bash
pip install -e .
tjl job add --customer "Acme Plumbing" --description "Water heater install" --hourly-rate 85.00 --tax-rate 0.07
tjl material add --job <JOB_ID> --item "Expansion tank" --price 85.00 --qty 1
tjl hours add --job <JOB_ID> --date 2026-11-20 --hours 3.5 --rate 85.00
tjl job invoice <JOB_ID>
tjl export --out jobs.csv
```

**Note:** put `--data` right after `tjl` when using a custom storage file:
`tjl --data my_jobs.json job add ...`

Or without installing: `python3 -m trade_job_log.cli ...`

## Verification results

- `pytest`: 19 passed.
- `pip install -e .` in a clean venv: builds and installs successfully; `tjl` entry point works.
- End-to-end smoke test via installed `tjl`: add job → materials → hours → invoice (TOTAL: 627.56) → CSV export, all verified working and matching unit-test expectations.
- Runs offline; standard library only; no API keys or secrets.

## Known gaps

- No editing or deleting of jobs or lines (append-only by design for simplicity).
- Single JSON file storage with no concurrent-write locking.
- No PDF invoice output (plain-text invoice and CSV export only).
- No config file; use `--data` to select the storage path.
- The companion "AI for Trade Workers" guide is referenced in the README but not part of this repo (out of scope).
