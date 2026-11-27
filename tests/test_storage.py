"""Tests for local JSON storage, invoicing, and CSV export."""
from __future__ import annotations

import os

from decimal import Decimal

import pytest

from trade_job_log.storage import (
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


@pytest.fixture
def logfile(tmp_path):
    return str(tmp_path / "trade_jobs.json")


def test_add_job_persists_to_json(logfile):
    job = add_job(logfile, "Acme Plumbing", "Water heater install", "2026-11-20",
                  hourly_rate="85.00", tax_rate="0.07")
    assert job["id"]
    assert job["customer"] == "Acme Plumbing"
    assert job["hourly_rate"] == "85.00"
    data = load_jobs(logfile)
    assert len(data["jobs"]) == 1
    assert data["jobs"][0]["id"] == job["id"]


def test_add_material_and_hours_update_totals(logfile):
    job = add_job(logfile, "Acme Plumbing", "Water heater install", "2026-11-20",
                  hourly_rate="85.00", tax_rate="0.07")
    jid = job["id"]
    add_material(logfile, jid, "Expansion tank", "85.00", "1")
    add_material(logfile, jid, "Pipe dope", "12.00", "2")
    add_hours(logfile, jid, "2026-11-20", "3.5")
    add_hours(logfile, jid, "2026-11-21", "2.0", rate="90.00")

    summary = job_summary(logfile, jid)
    assert summary["materials_total"] == Decimal("109.00")
    assert summary["labor_total"] == Decimal("477.50")
    assert summary["subtotal"] == Decimal("586.50")
    assert summary["tax_amount"] == Decimal("41.06")
    assert summary["total"] == Decimal("627.56")


def test_missing_job_raises(logfile):
    with pytest.raises(StorageError):
        job_summary(logfile, "nope")


def test_invoice_text_contains_totals(logfile):
    job = add_job(logfile, "Acme Plumbing", "Water heater install", "2026-11-20",
                  hourly_rate="85.00", tax_rate="0.07")
    add_material(logfile, job["id"], "Tank", "85.00", "1")
    add_hours(logfile, job["id"], "2026-11-20", "3.5")
    text = invoice_text(logfile, job["id"])
    assert "INVOICE" in text
    assert "Acme Plumbing" in text
    assert "TOTAL:           409.28" in text


def test_export_csv_has_header_and_lines(logfile):
    job = add_job(logfile, "Acme Plumbing", "Water heater install", "2026-11-20")
    add_material(logfile, job["id"], "Tank", "85.00", "1")
    add_hours(logfile, job["id"], "2026-11-20", "3.5")
    text = export_csv(logfile)
    lines = text.strip().splitlines()
    assert lines[0] == "job_id,customer,description,job_date,kind,item_or_date,qty,unit_price,line_total"
    assert any("material" in line and "Tank" in line for line in lines[1:])
    assert any("labor" in line for line in lines[1:])


def test_empty_log_saves_and_loads(logfile):
    save_jobs(logfile, {"jobs": []})
    data = load_jobs(logfile)
    assert data == {"jobs": []}


def test_missing_file_loads_as_empty(tmp_path):
    missing = str(tmp_path / "does_not_exist.json")
    assert load_jobs(missing) == {"jobs": []}
