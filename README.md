# Trade Job Log CLI

A friendly, local-first command line tool for electricians, plumbers, and HVAC technicians to log jobs, materials, hours, and invoices. All your data stays in a single JSON file on your own computer, and you can export it to CSV for your bookkeeper or tax prep. No account, no API keys, no subscription, and it works fully offline.

Built by **Asdale Dynamics, LLC** — Dylan Asdale, a registered nurse turned AI author in Indiana. Plain, practical tools for trade workers, written in plain English.

This tool pairs with the **AI for Trade Workers** guide from Asdale Dynamics, LLC, which explains AI tools step by step for people in the trades.

## Who this is for

Solo electricians, plumbers, and HVAC techs running their own small service business. If you currently keep job notes in a paper notebook or on your phone and add up totals by hand, this tool is for you. It keeps one job per record with its materials, labor hours, tax, and total, so nothing gets forgotten on the invoice.

## Usage

Install from this folder:

```bash
pip install -e .
```

That installs the `tjl` command. All data is stored in `trade_jobs.json` in your current folder unless you use `--data` to pick a different file.

**Important:** put `--data` right after `tjl`, before the subcommand:

```bash
tjl --data my_jobs.json job add --customer "Acme Plumbing" ...
```

### Add a job

```bash
tjl job add --customer "Acme Plumbing" --description "Water heater install" --hourly-rate 85.00 --tax-rate 0.07
```

This prints a short job id (like `8eb6a479`). You will use that id for the rest of the steps below.

### Add materials

```bash
tjl material add --job 8eb6a479 --item "Expansion tank" --price 85.00 --qty 1
tjl material add --job 8eb6a479 --item "Pipe dope" --price 12.00 --qty 2
```

### Add labor hours

```bash
tjl hours add --job 8eb6a479 --date 2026-11-20 --hours 3.5 --rate 85.00
tjl hours add --job 8eb6a479 --date 2026-11-21 --hours 2.0 --rate 90.00
```

Omitting `--rate` uses the job's default hourly rate.

### List your jobs

```bash
tjl job list
```

### See a job's totals

```bash
tjl job total 8eb6a479
```

### Print an invoice

```bash
tjl job invoice 8eb6a479
```

### Export everything to CSV

```bash
tjl export --out jobs.csv
```

The CSV opens in Excel, Google Sheets, or any spreadsheet app and works well with bookkeeping software.

### Run without installing

```bash
python3 -m trade_job_log.cli job add --customer "Acme Plumbing" --description "Fix leak" --hourly-rate 85.00
```

## A complete worked example

A plumber installs a water heater:

```bash
# 1. Create the job
tjl job add --customer "Ms. Rivera" --description "Water heater install" \
  --hourly-rate 85.00 --tax-rate 0.07
# -> Added job 8eb6a479: Water heater install for Ms. Rivera

# 2. Add materials
tjl material add --job 8eb6a479 --item "Expansion tank" --price 85.00 --qty 1
tjl material add --job 8eb6a479 --item "Pipe dope" --price 12.00 --qty 2

# 3. Log labor
tjl hours add --job 8eb6a479 --date 2026-11-20 --hours 3.5 --rate 85.00
tjl hours add --job 8eb6a479 --date 2026-11-21 --hours 2.0 --rate 90.00

# 4. Print the invoice
tjl job invoice 8eb6a479

# 5. Export for the bookkeeper
tjl export --out jobs.csv
```

The invoice adds up automatically using exact decimal math, so the total is always right down to the cent.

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
