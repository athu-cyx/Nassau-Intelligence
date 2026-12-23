import hashlib
import json
import re
import socket
import subprocess
import sys
import time
import urllib.request
from src.data.loader import ROOT, RAW_DATA, PROCESSED_DATA
def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(
            lambda: file.read(1024 * 1024), b""
        ):
            digest.update(chunk)
    return digest.hexdigest()
def require(condition, message):
    if not condition:
        raise RuntimeError(message)
def server_health_check(output):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    address = f"http://127.0.0.1:{port}"
    with (output / "server_health.log").open(
        "w",
        encoding="utf-8",
    ) as log:
        process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                "app.py",
                "--server.headless=true",
                "--server.address=127.0.0.1",
                f"--server.port={port}",
            ],
            cwd=ROOT,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        try:
            deadline = time.monotonic() + 60
            healthy = False
            last_error = "No successful response"
            retries = 0
            while time.monotonic() < deadline:
                require(
                    process.poll() is None,
                    "Streamlit server exited unexpectedly.",
                )
                try:
                    with urllib.request.urlopen(
                        address + "/_stcore/health",
                        timeout=2,
                    ) as response:
                        healthy = (
                            response.status == 200
                        )
                    if healthy:
                        break
                    last_error = f"HTTP {response.status}"
                except OSError as error:
                    last_error = f"{type(error).__name__} {error}"
                retries += 1
                print(f"Health retry {retries} - {last_error}", file=log, flush=True)
                time.sleep(1)
            require(
                healthy,
                f"Server health endpoint unavailable after {retries} retries. {last_error}",
            )
            with urllib.request.urlopen(
                address,
                timeout=5,
            ) as response:
                require(
                    response.status == 200,
                    "Dashboard HTTP response failed.",
                )
            return {
                "startup_retries": retries,
                "health_endpoint": "HTTP 200",
                "dashboard_endpoint": "HTTP 200",
                "browser_visual_testing":
                    "Manual confirmation required.",
            }
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=10)
def original_baseline_hash():
    path = ROOT / "reports/testing/data_quality.json"
    if not path.is_file():
        return None
    report = json.loads(
        path.read_text(encoding="utf-8-sig")
    )
    recognized = {
        "raw_sha256",
        "raw_file_sha256",
        "source_sha256",
        "source_file_sha256",
        "source_hash_before",
        "original_sha256",
    }
    def search(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if (
                    key.lower() in recognized
                    and isinstance(item, str)
                    and re.fullmatch(
                        r"[a-fA-F0-9]{64}", item
                    )
                ):
                    yield item.lower()
                yield from search(item)
        elif isinstance(value, list):
            for item in value:
                yield from search(item)
    candidates = set(search(report))
    if len(candidates) == 1:
        return candidates.pop()
    return None
def dataset_integrity(before):
    after = {
        "raw": sha256(RAW_DATA),
        "processed": sha256(PROCESSED_DATA),
    }
    require(
        after == before,
        "Dataset changed during audit.",
    )
    original = original_baseline_hash()
    if original is not None:
        require(
            original == after["raw"],
            "Original dataset hash mismatch.",
        )
    return {
        "unchanged_during_audit": True,
        "raw_sha256": after["raw"],
        "processed_sha256": after["processed"],
        "original_baseline": (
            "Matched"
            if original is not None
            else "Recognized original hash unavailable"
        ),
    }
