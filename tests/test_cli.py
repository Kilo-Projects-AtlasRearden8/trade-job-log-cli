"""Tests for the command line interface."""
from __future__ import annotations

import os
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO

import pytest

from trade_job_log.cli import main


def _run(args):
    stdout = StringIO()
    stderr = StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        code = main(args)
    return code, stdout.getvalue(), stderr.getvalue()


def test_job_add_prints_id(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    code, out, err = _run(["job", "add", "--customer", "Acme", "--description", "Fix leak",
                           "--hourly-rate", "85.00"])
    assert code == 0
    assert "Added job" in out
    job_id = out.split("Added job ")[1].split(":")[0].strip()
    assert len(job_id) == 8


def test_job_list_shows_jobs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _run(["job", "add", "--customer", "Acme", "--description", "Fix leak"])
    code, out, err = _run(["job", "list"])
    assert code == 0
    assert "Acme" in out
    assert "Fix leak" in out


def test_job_invoice_prints_total(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    code, out, err = _run(["job", "add", "--customer", "Acme", "--description", "Fix leak",
                           "--hourly-rate", "85.00", "--tax-rate", "0.07"])
    job_id = out.split("Added job ")[1].split(":")[0].strip()
    _run(["material", "add", "--job", job_id, "--item", "Tank", "--price", "85.00", "--qty", "1"])
    _run(["hours", "add", "--job", job_id, "--date", "2026-11-20", "--hours", "3.5", "--rate", "85.00"])
    code, out, err = _run(["job", "invoice", job_id])
    assert code == 0
    assert "INVOICE" in out
    assert "TOTAL:" in out
    assert "409.28" in out


def test_export_writes_csv(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _run(["job", "add", "--customer", "Acme", "--description", "Fix leak"])
    code, out, err = _run(["export", "--out", "jobs.csv"])
    assert code == 0
    assert os.path.exists(tmp_path / "jobs.csv")


def test_unknown_job_errors(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    code, out, err = _run(["job", "invoice", "nonexistent"])
    assert code == 1
    assert "job not found" in err
