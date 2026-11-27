"""Command line interface for the trade job log."""
from __future__ import annotations

import argparse
import sys

from .money import format_money
from .storage import (
    StorageError,
    add_hours,
    add_job,
    add_material,
    export_csv,
    invoice_text,
    job_summary,
    load_jobs,
    save_jobs,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tjl",
        description="Trade job log for electricians, plumbers, and HVAC techs. Local JSON storage, CSV export.",
    )
    parser.add_argument("--data", default="trade_jobs.json", help="JSON storage file (default: trade_jobs.json)")

    sub = parser.add_subparsers(dest="command", required=True)

    p_job = sub.add_parser("job", help="manage jobs")
    job_sub = p_job.add_subparsers(dest="action", required=True)

    p_add = job_sub.add_parser("add", help="add a new job")
    p_add.add_argument("--customer", required=True, help="customer name")
    p_add.add_argument("--description", required=True, help="job description")
    p_add.add_argument("--date", help="job date (YYYY-MM-DD), defaults to today")
    p_add.add_argument("--hourly-rate", default="0.00", help="default hourly labor rate")
    p_add.add_argument("--tax-rate", default="0.00", help="tax rate, e.g. 0.07 for 7 percent")

    p_list = job_sub.add_parser("list", help="list all jobs")

    p_total = job_sub.add_parser("total", help="show job totals")
    p_total.add_argument("job_id")

    p_invoice = job_sub.add_parser("invoice", help="print an invoice for a job")
    p_invoice.add_argument("job_id")

    p_mat = sub.add_parser("material", help="manage materials")
    mat_sub = p_mat.add_subparsers(dest="action", required=True)
    p_mat_add = mat_sub.add_parser("add", help="add a material line to a job")
    p_mat_add.add_argument("--job", required=True, help="job id")
    p_mat_add.add_argument("--item", required=True, help="material name")
    p_mat_add.add_argument("--price", required=True, help="unit price")
    p_mat_add.add_argument("--qty", required=True, help="quantity")

    p_hrs = sub.add_parser("hours", help="manage labor hours")
    hrs_sub = p_hrs.add_subparsers(dest="action", required=True)
    p_hrs_add = hrs_sub.add_parser("add", help="add a labor line to a job")
    p_hrs_add.add_argument("--job", required=True, help="job id")
    p_hrs_add.add_argument("--date", required=True, help="work date (YYYY-MM-DD)")
    p_hrs_add.add_argument("--hours", required=True, help="hours worked")
    p_hrs_add.add_argument("--rate", help="hourly rate, defaults to the job rate")

    p_exp = sub.add_parser("export", help="export all job lines to CSV")
    p_exp.add_argument("--out", required=True, help="output CSV file path")

    return parser


def cmd_job_add(args, data_path: str) -> int:
    job = add_job(data_path, args.customer, args.description, args.date,
                  args.hourly_rate, args.tax_rate)
    print(f"Added job {job['id']}: {job['description']} for {job['customer']}")
    return 0


def cmd_job_list(args, data_path: str) -> int:
    data = load_jobs(data_path)
    if not data["jobs"]:
        print("No jobs yet.")
        return 0
    print(f"{'ID':<10} {'DATE':<12} {'CUSTOMER':<24} DESCRIPTION")
    print("-" * 70)
    for job in data["jobs"]:
        print(f"{job['id']:<10} {job['date']:<12} {job['customer']:<24} {job['description']}")
    return 0


def cmd_job_total(args, data_path: str) -> int:
    summary = job_summary(data_path, args.job_id)
    job = summary["job"]
    print(f"Job {job['id']} - {job['description']} ({job['customer']})")
    print(f"Materials: {format_money(summary['materials_total'])}")
    print(f"Labor:     {format_money(summary['labor_total'])}")
    print(f"Subtotal:  {format_money(summary['subtotal'])}")
    print(f"Tax:       {format_money(summary['tax_amount'])}")
    print(f"Total:     {format_money(summary['total'])}")
    return 0


def cmd_job_invoice(args, data_path: str) -> int:
    print(invoice_text(data_path, args.job_id))
    return 0


def cmd_material_add(args, data_path: str) -> int:
    line = add_material(data_path, args.job, args.item, args.price, args.qty)
    print(f"Added {line['item']} x{line['qty']} = {format_money(line['line_total'])} to job {args.job}")
    return 0


def cmd_hours_add(args, data_path: str) -> int:
    line = add_hours(data_path, args.job, args.date, args.hours, args.rate)
    print(f"Logged {line['hours']}h on {line['date']} = {format_money(line['line_total'])} for job {args.job}")
    return 0


def cmd_export(args, data_path: str) -> int:
    csv_text = export_csv(data_path)
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(csv_text)
    print(f"Exported to {args.out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    data_path = getattr(args, "data", "trade_jobs.json")

    commands = {
        ("job", "add"): cmd_job_add,
        ("job", "list"): cmd_job_list,
        ("job", "total"): cmd_job_total,
        ("job", "invoice"): cmd_job_invoice,
        ("material", "add"): cmd_material_add,
        ("hours", "add"): cmd_hours_add,
        ("export",): cmd_export,
    }
    key = (args.command, args.action) if hasattr(args, "action") else (args.command,)
    handler = commands[key]
    try:
        return handler(args, data_path)
    except StorageError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
