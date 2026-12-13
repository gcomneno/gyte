#!/usr/bin/env python3
"""Fail the required CI job when its supported yt-dlp audit is not clean."""

import json
import re
import subprocess
import sys
from pathlib import Path

BASELINE = Path(".github/requirements/yt-dlp-ci.txt")
PIN = re.compile(r"yt-dlp==([0-9.]+) --hash=sha256:[a-f0-9]{64}")


def main():
    try:
        lines = [
            line.strip()
            for line in BASELINE.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
        match = PIN.fullmatch(lines[0]) if len(lines) == 1 else None
        if not match:
            raise ValueError("expected one exact hashed yt-dlp requirement")
        version = match[1]
        scan = subprocess.run(
            [
                sys.executable, "-m", "pip_audit", "--strict", "--disable-pip",
                "--require-hashes", "--format", "json", "--progress-spinner", "off",
                "--vulnerability-service", "pypi", "-r", str(BASELINE),
            ],
            stdout=subprocess.PIPE,
            text=True,
            timeout=90,
            check=False,
        )
        if scan.returncode not in (0, 1):
            raise ValueError(f"scanner exited {scan.returncode}")
        report = json.loads(scan.stdout)
        deps = report.get("dependencies") if isinstance(report, dict) else None
        if not isinstance(deps, list) or len(deps) != 1 or not isinstance(deps[0], dict):
            raise ValueError("scanner did not report the complete baseline")
        dep = deps[0]
        if (
            dep.get("name") != "yt-dlp"
            or dep.get("version") != version
            or "skip_reason" in dep
            or not isinstance(dep.get("vulns"), list)
        ):
            raise ValueError("scanner did not audit the exact supported package and version")
        ids = [row.get("id") if isinstance(row, dict) else None for row in dep["vulns"]]
        if any(not isinstance(i, str) or not re.fullmatch(r"[A-Za-z0-9._:-]+", i) for i in ids):
            raise ValueError("malformed advisory result")
        if scan.returncode != int(bool(ids)):
            raise ValueError(f"scanner exit {scan.returncode} did not match its report")
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"Supported audit could not complete: {exc}", file=sys.stderr)
        return 2

    if ids:
        for advisory in sorted(set(ids)):
            print(f"Supported audit finding: yt-dlp {version} — {advisory}", file=sys.stderr)
        return 1
    print(f"Supported audit clean: yt-dlp {version} (no reported advisories)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
