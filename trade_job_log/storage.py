"""Local-first JSON storage for trade jobs."""
from __future__ import annotations

import csv
import json
import os
import uuid
from datetime import date
from decimal import Decimal

from .money import add, format_money, multiply, tax, to_money


class StorageError(ValueError):
    """Raised when the job log file is missing, malformed, or references unknown jobs."""


def _display(value: str) -> str:
    """Trim needless trailing zeros for display (1.00 -> 1, 3.50 -> 3.5)."""
    return str(Decimal(value).normalize())
    return date.today().isoformat()


def _iso_today() -> str:
    return date.today().isoformat()


def _new_id() -> str:
    return uuid.uuid4().hex[:8]


def load_jobs(path: str) -> dict:
    """Load the job log from a JSON file. Missing file means an empty log."""
    if not os.path.exists(path):
        return {"jobs": []}
    with open(path, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict) or "jobs" not in data:
        raise StorageError("invalid job log file: missing 'jobs' key")
    data.setdefault("jobs", [])
    return data


def save_jobs(path: str, data: dict) -> None:
    """Persist the job log to a JSON file, creating directories as needed."""
    directory = os.path.dirname(os.path.abspath(path))
    if directory and not os.path.isdir(directory):
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")


def _find_job(data: dict, job_id: str) -> dict:
    for job in data["jobs"]:
        if job["id"] == job_id:
            return job
    raise StorageError(f"job not found: {job_id}")


def add_job(path: str, customer: str, description: str, date_str: str | None = None,
            hourly_rate: str = "0.00", tax_rate: str = "0.00") -> dict:
    """Create a job and return it. Money fields are stored as strings."""
    data = load_jobs(path)
    job = {
        "id": _new_id(),
        "customer": customer.strip(),
        "description": description.strip(),
        "date": date_str or _iso_today(),
        "hourly_rate": str(to_money(hourly_rate)),
        "tax_rate": str(to_money(tax_rate)),
        "materials": [],
        "hours": [],
    }
    data["jobs"].append(job)
    save_jobs(path, data)
    return job


def add_material(path: str, job_id: str, item: str, price: str, qty: str) -> dict:
    """Add a material line to a job and return the line."""
    data = load_jobs(path)
    job = _find_job(data, job_id)
    line = {
        "item": item.strip(),
        "price": str(to_money(price)),
        "qty": str(to_money(qty)),
        "line_total": str(multiply(price, qty)),
    }
    job["materials"].append(line)
    save_jobs(path, data)
    return line


def add_hours(path: str, job_id: str, work_date: str, hours: str,
              rate: str | None = None) -> dict:
    """Add a labor line to a job and return the line."""
    data = load_jobs(path)
    job = _find_job(data, job_id)
    line_rate = rate if rate is not None else job["hourly_rate"]
    line = {
        "date": work_date.strip(),
        "hours": str(to_money(hours)),
        "rate": str(to_money(line_rate)),
        "line_total": str(multiply(line_rate, hours)),
    }
    job["hours"].append(line)
    save_jobs(path, data)
    return line


def job_summary(path: str, job_id: str) -> dict:
    """Compute materials, labor, subtotal, tax, and total for a job."""
    data = load_jobs(path)
    job = _find_job(data, job_id)
    materials_total = add(*(m["line_total"] for m in job["materials"])) if job["materials"] else Decimal("0.00")
    labor_total = add(*(h["line_total"] for h in job["hours"])) if job["hours"] else Decimal("0.00")
    subtotal = add(materials_total, labor_total)
    tax_amount = tax(subtotal, job["tax_rate"])
    total = add(subtotal, tax_amount)
    return {
        "job": job,
        "materials_total": materials_total,
        "labor_total": labor_total,
        "subtotal": subtotal,
        "tax_amount": tax_amount,
        "total": total,
    }


def invoice_text(path: str, job_id: str) -> str:
    """Render a printable invoice for a job."""
    summary = job_summary(path, job_id)
    job = summary["job"]
    lines = [
        "INVOICE",
        f"Job: {job['id']}",
        f"Customer: {job['customer']}",
        f"Description: {job['description']}",
        f"Date: {job['date']}",
        "",
        "MATERIALS",
    ]
    if job["materials"]:
        for m in job["materials"]:
            lines.append(
                f"  {m['item']}  x{_display(m['qty'])}  {format_money(m['price'])}  {format_money(m['line_total'])}"
            )
        lines.append(f"  Materials total: {format_money(summary['materials_total'])}")
    else:
        lines.append("  (none)")
    lines.append("")
    lines.append("LABOR")
    if job["hours"]:
        for h in job["hours"]:
            lines.append(
                f"  {h['date']}  {_display(h['hours'])}h x {format_money(h['rate'])}  {format_money(h['line_total'])}"
            )
        lines.append(f"  Labor total: {format_money(summary['labor_total'])}")
    else:
        lines.append("  (none)")
    lines.append("")
    lines.append(f"Subtotal:        {format_money(summary['subtotal'])}")
    lines.append(f"Tax ({format_money(job['tax_rate'])}):  {format_money(summary['tax_amount'])}")
    lines.append(f"TOTAL:           {format_money(summary['total'])}")
    return "\n".join(lines)


def export_csv(path: str) -> str:
    """Export every job line (materials and labor) as a CSV string."""
    data = load_jobs(path)
    buffer = []
    buffer.append("job_id,customer,description,job_date,kind,item_or_date,qty,unit_price,line_total")
    for job in data["jobs"]:
        for m in job["materials"]:
            buffer.append(
                f"{job['id']},{job['customer']},{job['description']},{job['date']},"
                f"material,{m['item']},{m['qty']},{format_money(m['price'])},{format_money(m['line_total'])}"
            )
        for h in job["hours"]:
            buffer.append(
                f"{job['id']},{job['customer']},{job['description']},{job['date']},"
                f"labor,{h['date']},{h['hours']},{format_money(h['rate'])},{format_money(h['line_total'])}"
            )
    return "\n".join(buffer) + "\n"
