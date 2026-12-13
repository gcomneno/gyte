"""Safe policy fixtures: no vulnerable packages or advisory service needed."""

import json
import subprocess
import unittest
from unittest.mock import patch

from scripts import audit_supported_dependencies as audit


class SupportedAuditTests(unittest.TestCase):
    def run_report(self, status, deps, expected, message):
        with patch.object(audit.subprocess, "run") as run:
            run.return_value = subprocess.CompletedProcess(
                [], status, stdout=json.dumps({"dependencies": deps})
            )
            with patch("builtins.print") as output:
                self.assertEqual(audit.main(), expected)
            self.assertIn(message, output.call_args.args[0])
            self.assertEqual(
                run.call_args.args[0][-2:], ["-r", ".github/requirements/yt-dlp-ci.txt"]
            )
            for flag in ("--strict", "--disable-pip", "--require-hashes"):
                self.assertIn(flag, run.call_args.args[0])

    def setUp(self):
        pin = next(
            line for line in audit.BASELINE.read_text().splitlines() if line.startswith("yt-dlp==")
        )
        version = pin.split()[0].split("==")[1]
        self.dep = {"name": "yt-dlp", "version": version, "vulns": []}

    def test_clean_baseline_succeeds(self):
        self.run_report(0, [self.dep], 0, "Supported audit clean")

    def test_synthetic_advisory_blocks(self):
        self.dep["vulns"] = [{"id": "TEST-ADVISORY-ONLY"}]
        self.run_report(1, [self.dep], 1, "TEST-ADVISORY-ONLY")

    def test_collection_failure_blocks_without_calling_it_an_advisory(self):
        self.run_report(1, [], 2, "Supported audit could not complete")

    def test_incomplete_success_cannot_silently_pass(self):
        self.dep["skip_reason"] = "synthetic missing audit coverage"
        self.run_report(0, [self.dep], 2, "Supported audit could not complete")

    def test_timeout_blocks_without_calling_it_an_advisory(self):
        with patch.object(audit.subprocess, "run", side_effect=subprocess.TimeoutExpired([], 90)):
            with patch("builtins.print") as output:
                self.assertEqual(audit.main(), 2)
        self.assertIn("Supported audit could not complete", output.call_args.args[0])
