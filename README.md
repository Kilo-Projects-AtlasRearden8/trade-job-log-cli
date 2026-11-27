# Trade Job Log CLI

A local-first command line tool for electricians, plumbers, and HVAC technicians to log jobs, materials, hours, and invoices. All data stays in a local JSON file on your machine, and you can export everything to CSV for your bookkeeper or accountant. No account, no API keys, no subscription, and it works fully offline.

Built and published by **Asdale Dynamics, LLC** — Dylan Asdale, registered nurse turned AI author, Indiana. Plain, practical tools for trade workers.

## Usage

Install from this folder:

```bash
pip install -e .
```

That installs the `tjl` command. All commands store data in `trade_jobs.json` in the current folder unless you pass `--data <path>`.

Add a job:

```bash
tjl job add --customer "Acme Plumbing" --description "Water heater install" --hourly-rate 85.00 --tax-rate 0.07
```

Log materials for a job (use the job id printed above):

```bash
tjl material add --job <JOB_ID> --item "Expansion tank" --price 85.00 --qty 1
```

Log labor hours:

```bash
tjl hours add --job <JOB_ID> --date 2026-11-20 --hours 3.5 --rate 85.00
```

List your jobs:

```bash
tjl job list
```

See a job's totals:

```bash
tjl job total <JOB_ID>
```

Print an invoice:

```bash
tjl job invoice <JOB_ID>
```

Export all jobs and line items to CSV:

```bash
tjl export --out jobs.csv
```

Run without installing:

```bash
python3 -m trade_job_log.cli job add --customer "Acme Plumbing" --description "Fix leak" --hourly-rate 85.00
```

## Tests

```bash
pytest
```

Money math uses Python's `Decimal` type so invoice totals always add up, and it is covered by tests in `tests/`.

## Storage

Data lives in a single local JSON file (`trade_jobs.json` by default). Nothing is sent over the network. There are no API keys, no accounts, and no tracking.

## License

MIT. Copyright (c) 2026 Asdale Dynamics, LLC.

## Credit

Built by Asdale Dynamics, LLC — Dylan Asdale, registered nurse turned AI author and founder of Asdale Dynamics, LLC (Indiana, formed October 2026).
