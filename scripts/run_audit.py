import hashlib
import json
import math
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from src.data.loader import (
    ROOT,
    RAW_DATA,
    PROCESSED_DATA,
    load_processed_data,
)
from src.data.validation import validate_cleaned_data
from src.analytics.kpis import calculate_kpis
from src.config import NAVIGATION
from src.views.registry import PAGE_RENDERERS
from scripts.audit_integrity import (
    sha256,
    require,
    dataset_integrity,
    server_health_check,
)
STAMP = datetime.now(timezone.utc).strftime(
    "%Y%m%d-%H%M%S-%f"
)
OUTPUT = ROOT / "reports/testing" / f"audit-{STAMP}"
LATEST = ROOT / "reports/testing/final_audit.json"
OUTPUT.mkdir(parents=True, exist_ok=True)
CHECKS = []
def check(name, function):
    print(f"\n{'=' * 60}", flush=True)
    print(f"AUDIT: {name}", flush=True)
    print("=" * 60, flush=True)
    try:
        details = function() or {}
        status = details.pop("status", "PASS")
        require(status in ("PASS", "FAIL"), f"Unexpected audit status {status!r}")
        CHECKS.append({
            "check": name,
            "status": status,
            "details": details,
        })
        print(f"[{status}] {name}", flush=True)
    except (OSError, ValueError, RuntimeError, KeyError, AssertionError,
            subprocess.SubprocessError, ET.ParseError) as error:
        CHECKS.append({
            "check": name,
            "status": "FAIL",
            "error_type": type(error).__name__,
            "error": str(error),
        })
        print(
            f"[FAIL] {name}: {error}",
            flush=True,
        )
def run_command(arguments, log_name):
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONUNBUFFERED"] = "1"
    path = OUTPUT / log_name
    with path.open("w", encoding="utf-8") as log:
        with subprocess.Popen(
            arguments,
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            env=env,
        ) as process:
            for line in process.stdout:
                print(line, end="", flush=True)
                log.write(line)
                log.flush()
            code = process.wait()
    return code
def dependency_check():
    code = run_command(
        [sys.executable, "-m", "pip", "check"],
        "dependencies.log",
    )
    require(code == 0, "Dependency conflicts detected.")
    return {
        "python_version": sys.version.split()[0],
        "dependency_conflicts": 0,
    }
def financial_check():
    df = load_processed_data()
    validate_cleaned_data(df)
    metrics = calculate_kpis(df)
    expected = {
        "total_revenue": 141783.63,
        "total_cost": 48340.83,
        "gross_profit": 93442.80,
        "known_units": 38654,
        "records": 10194,
        "products": 15,
        "divisions": 3,
        "regions": 4,
        "factories": 5,
    }
    for key, value in expected.items():
        require(
            math.isclose(
                metrics[key],
                value,
                rel_tol=0,
                abs_tol=0.01,
            ),
            f"Financial baseline mismatch: {key}",
        )
    margin = (
        expected["gross_profit"]
        / expected["total_revenue"]
        * 100
    )
    require(
        math.isclose(
            metrics["gross_margin_percent"],
            margin,
            abs_tol=1e-6,
        ),
        "Gross margin reconciliation failed.",
    )
    require(
        abs(
            metrics["financial_reconciliation_difference"]
        ) < 0.005,
        "Revenue-cost-profit reconciliation failed.",
    )
    return {
        "baseline_checks": len(expected) + 2,
        "actual_metrics": metrics,
    }
def source_files():
    files = [ROOT / "app.py"]
    for folder in ["src", "scripts", "tests"]:
        files.extend(
            (ROOT / folder).rglob("*.py")
        )
    files.extend(
        (ROOT / "assets/styles").glob("*.css")
    )
    return sorted(set(files))
def source_check():
    files = source_files()
    counts = {}
    for path in files:
        count = len(
            path.read_text(
                encoding="utf-8-sig"
            ).splitlines()
        )
        relative = str(path.relative_to(ROOT))
        counts[relative] = count
        require(
            count <= 500,
            f"500-line limit exceeded: {relative}",
        )
    require(
        run_command(
            [
                sys.executable,
                "-m",
                "compileall",
                "-q",
                "app.py",
                "src",
                "scripts",
                "tests",
            ],
            "syntax.log",
        ) == 0,
        "Python syntax validation failed.",
    )
    return {
        "files_checked": len(files),
        "largest_file_lines": max(counts.values()),
        "source_line_counts": counts,
    }
def navigation_check():
    require(
        set(PAGE_RENDERERS) == set(NAVIGATION),
        "Dashboard navigation mismatch.",
    )
    require(
        len(PAGE_RENDERERS) == 8,
        "Expected eight dashboard pages.",
    )
    require(
        all(callable(x) for x in PAGE_RENDERERS.values()),
        "Invalid dashboard renderer.",
    )
    return {
        "registered_pages": list(PAGE_RENDERERS),
        "page_count": len(PAGE_RENDERERS),
    }
def security_check():
    credential_pattern = re.compile(
        r"""^\s*(?:api[_-]?key|password|secret|access[_-]?token|client[_-]?secret)\s*=\s*["'][^"'\r\n]{8,}["']""",
        re.IGNORECASE | re.MULTILINE,
    )
    findings = []
    paths = source_files()
    config = ROOT / ".streamlit/config.toml"
    if config.is_file():
        paths.append(config)
    for path in paths:
        content = path.read_text(
            encoding="utf-8-sig"
        )
        for match in credential_pattern.finditer(content):
            findings.append({
                "file": str(path.relative_to(ROOT)),
                "line": content.count(
                    "\n", 0, match.start()
                ) + 1,
            })
    if findings:
        (OUTPUT / "credential_review.json").write_text(
            json.dumps(findings, indent=2),
            encoding="utf-8",
        )
        raise RuntimeError(
            "Potential hardcoded credentials detected. "
            "Review credential_review.json. "
            "Credential values are not included."
        )
    git_status = "Git tracking check unavailable."
    local_sensitive = [
        str(path.relative_to(ROOT))
        for path in [
            ROOT / ".env",
            ROOT / ".streamlit/secrets.toml",
        ]
        if path.exists()
    ]
    if shutil.which("git") and (ROOT / ".git").exists():
        result = subprocess.run(
            ["git", "ls-files"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        suspicious = []
        for name in result.stdout.splitlines():
            filename = Path(name).name.lower()
            if (
                filename.startswith(".env")
                and filename not in {
                    ".env.example",
                    ".env.sample",
                    ".env.template",
                }
            ) or filename in {
                "secrets.toml",
                "id_rsa",
                "id_ed25519",
            } or filename.endswith((".pem", ".key")):
                suspicious.append(name)
        require(
            not suspicious,
            "Potential sensitive tracked files: "
            + ", ".join(suspicious),
        )
        git_status = "Tracked sensitive filenames checked."
    return {
        "potential_literal_credentials": 0,
        "local_sensitive_files": local_sensitive,
        "git_status": git_status,
        "scope": "Basic static screening only.",
        "public_data_permission": "Requires confirmation.",
        "git_history_secret_scan": "Not performed.",
    }
def regression_tests():
    xml_path = OUTPUT / "regression_tests.xml"
    code = run_command(
        [
            sys.executable,
            "-m",
            "pytest",
            "tests",
            "-v",
            "--tb=short",
            f"--junitxml={xml_path}",
        ],
        "regression_tests.log",
    )
    require(
        xml_path.is_file(),
        "Regression test report unavailable.",
    )
    root = ET.parse(xml_path).getroot()
    cases = root.findall(".//testcase")
    failed = sum(
        c.find("failure") is not None
        for c in cases
    )
    errors = sum(
        c.find("error") is not None
        for c in cases
    )
    skipped = sum(
        c.find("skipped") is not None
        for c in cases
    )
    total = len(cases)
    require(
        code == 0
        and total > 0
        and failed == 0
        and errors == 0
        and skipped == 0,
        (
            f"Regression tests incomplete: "
            f"{total} total, {failed} failures, "
            f"{errors} errors, {skipped} skipped."
        ),
    )
    return {
        "total_tests": total,
        "passed_tests": total,
        "failed_tests": failed,
        "errors": errors,
        "skipped": skipped,
    }
def main():
    CHECKS.clear()
    before = {
        "raw": sha256(RAW_DATA),
        "processed": sha256(PROCESSED_DATA),
    }
    check("Dependency compatibility", dependency_check)
    check("Financial accuracy", financial_check)
    check("Source structure and syntax", source_check)
    check("Dashboard navigation", navigation_check)
    check("Basic security screening", security_check)
    check("Complete regression suite", regression_tests)
    check("Streamlit server health", lambda: server_health_check(OUTPUT))
    check(
        "Dataset integrity",
        lambda: dataset_integrity(before),
    )
    passed = sum(
        item["status"] == "PASS"
        for item in CHECKS
    )
    failed = sum(
        item["status"] == "FAIL"
        for item in CHECKS
    )
    report = {
        "project": "Nassau Intelligence",
        "source_sha256": {
            path.relative_to(ROOT).as_posix(): sha256(path)
            for path in source_files()
        },
        "institution": "Unified Mentor",
        "audit_id": STAMP,
        "generated_at_utc":
            datetime.now(timezone.utc).isoformat(),
        "automated_status":
            "PASS" if failed == 0 else "FAIL",
        "manual_browser_status": "PENDING",
        "passed_checks": passed,
        "failed_checks": failed,
        "total_checks": len(CHECKS),
        "checks": CHECKS,
        "report_directory": str(
            OUTPUT.relative_to(ROOT)
        ),
    }
    content = json.dumps(
        report,
        indent=2,
        allow_nan=False,
    )
    (OUTPUT / "audit_report.json").write_text(
        content,
        encoding="utf-8",
    )
    LATEST.write_text(content, encoding="utf-8")
    print("\n" + "=" * 60)
    print(" COMPLETE TECHNICAL AUDIT")
    print("=" * 60)
    for item in CHECKS:
        print(
            f"{item['status']:<6} {item['check']}"
        )
    print(f"\nPassed checks: {passed}/{len(CHECKS)}")
    print(f"Failed checks: {failed}")
    print("Manual browser verification: PENDING")
    print(f"Report: {LATEST}")
    if failed:
        return 1
    return 0
if __name__ == "__main__":
    sys.exit(main())