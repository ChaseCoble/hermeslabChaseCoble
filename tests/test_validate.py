# INF601 - Advanced Programming in Python
# Chase Coble
# Hermes Lab

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "skill" / "sudo-rule-review" / "scripts" / "validate.py"
REQUEST = REPO / "tests" / "fixtures" / "REQ-001-request.txt"
RESPONSE = REPO / "tests" / "fixtures" / "REQ-001-response.txt"


class TestValidate(unittest.TestCase):
    def run_validator(self, response):
        command = [sys.executable, str(SCRIPT), str(REQUEST), str(response)]
        return subprocess.run(command, capture_output=True, text=True)

    def test_accepts_valid_approval(self):
        result = self.run_validator(RESPONSE)

        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rejects_unknown_verdict(self):
        original = RESPONSE.read_text()
        self.assertIn("Verdict: approve", original)
        changed = original.replace("Verdict: approve", "Verdict: denied")

        with tempfile.TemporaryDirectory() as folder:
            response = Path(folder) / "response.txt"
            response.write_text(changed)
            result = self.run_validator(response)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("verdict", result.stderr.lower())

    def test_rejects_fabricated_quote(self):
        original_response = RESPONSE.read_text()
        original_request = REQUEST.read_text()
        cases = [
            # (real quote, fake quote)
            ("Host: Server", "Host: Console"),
            ("User: admin", "User: guest"),
            ("Run as: root", "Run as: nobody"),
            (
                "A power interruption left the nginx service stopped.",
                "A disk failure left the nginx service stopped.",
            ),
        ]

        for real, fake in cases:
            with self.subTest(real=real):
                self.assertIn(real, original_response)
                self.assertIn(real, original_request)
                self.assertNotIn(fake, original_request)
                changed = original_response.replace(real, fake, 1)

                with tempfile.TemporaryDirectory() as folder:
                    response = Path(folder) / "response.txt"
                    response.write_text(changed)
                    result = self.run_validator(response)

                self.assertNotEqual(result.returncode, 0)
                self.assertIn("fabricated quote", result.stderr.lower())
    def assert_rejected(self, changed, expected_error):
        with tempfile.TemporaryDirectory() as folder:
            response = Path(folder) / "response.txt"
            response.write_text(changed)
            result = self.run_validator(response)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn(expected_error, result.stderr.lower())

    def test_rejects_fabricated_quote_in_rejection(self):
        original = RESPONSE.read_text()
        fake = "Host: Console"
        self.assertIn("Verdict: approve", original)
        self.assertIn("Host: Server", original)
        self.assertNotIn(fake, REQUEST.read_text())
        changed = original.replace("Verdict: approve", "Verdict: reject")
        changed = changed.replace("Host: Server", fake, 1)

        self.assert_rejected(changed, "fabricated quote")

    def test_rejects_missing_heading(self):
        lines = RESPONSE.read_text().splitlines(keepends=True)
        headings = [
            "Request ID:",
            "Verdict:",
            "Reasons:",
            "Missing information:",
            "Limitations:",
        ]

        for heading in headings:
            with self.subTest(heading=heading):
                kept = [line for line in lines if not line.startswith(heading)]
                self.assertEqual(len(kept), len(lines) - 1)

                self.assert_rejected("".join(kept), "heading")

    def test_rejects_empty_quote(self):
        original = RESPONSE.read_text()
        self.assertIn('"Run as: root"', original)
        changed = original.replace('"Run as: root"', '""', 1)

        self.assert_rejected(changed, "empty quote")

    def test_rejects_false_absent_claim(self):
        original = RESPONSE.read_text()
        self.assertIn('"Requester: CEO"', original)
        self.assertIn("Requester: CEO", REQUEST.read_text())
        changed = original.replace('"Requester: CEO"', "absent: Requester", 1)

        self.assert_rejected(changed, "absent")

if __name__ == "__main__":
    unittest.main()
