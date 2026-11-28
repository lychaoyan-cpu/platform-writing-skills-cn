from __future__ import annotations

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("repository_validator", ROOT / "scripts" / "validate_repository.py")
assert SPEC and SPEC.loader
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)

# Every "true positive" below is assembled by concatenation so that this
# file itself never contains a literal credential-shaped string. All
# samples are synthetic; none is a real credential.


class SecretScanTruePositiveTests(unittest.TestCase):
    def test_private_key_header(self) -> None:
        sample = "-----BEGIN " + "RSA PRIVATE " + "KEY-----"
        self.assertIn("possible private-key", VALIDATOR.scan_text(sample))

    def test_github_token(self) -> None:
        sample = "gh" + "p_" + ("Ab3" * 12)
        self.assertIn("possible github-token", VALIDATOR.scan_text(sample))

    def test_openai_key(self) -> None:
        sample = "sk" + "-" + ("Zx9Qw8" * 4)
        self.assertIn("possible openai-key", VALIDATOR.scan_text(sample))

    def test_aws_access_key(self) -> None:
        sample = "AK" + "IA" + ("Q7" * 8)
        self.assertIn("possible aws-access-key", VALIDATOR.scan_text(sample))

    def test_google_api_key(self) -> None:
        sample = "AI" + "za" + ("SyD4" * 9)
        self.assertIn("possible google-api-key", VALIDATOR.scan_text(sample))

    def test_slack_token(self) -> None:
        sample = "xo" + "xb-" + ("1234-abcd-" * 3)
        self.assertIn("possible slack-token", VALIDATOR.scan_text(sample))

    def test_assigned_secret_with_real_looking_value(self) -> None:
        sample = "api_" + "key = " + "Zx9Qw8Er5Ty2Ui7Op4"
        self.assertIn("possible assigned-secret", VALIDATOR.scan_text(sample))


class SecretScanBenignNearMissTests(unittest.TestCase):
    def test_short_token_lookalikes(self) -> None:
        for sample in ("ghp_" + "Ab3" * 3, "sk-" + "Ab3" * 2, "AKIA" + "Q7" * 3):
            self.assertEqual([], VALIDATOR.scan_text(sample), sample)

    def test_environment_reference_is_not_a_secret(self) -> None:
        self.assertEqual([], VALIDATOR.scan_text("api_key = ${MY_SERVICE_KEY}"))

    def test_angle_bracket_placeholder_is_not_a_secret(self) -> None:
        self.assertEqual([], VALIDATOR.scan_text("password: <your-password-here>"))

    def test_documented_placeholder_values_are_not_secrets(self) -> None:
        samples = (
            'api_key: "example-key-value-12345"',
            'password = "xxxxxxxxxxxxxxxxxxxx"',
            'client_secret: "changeme-before-use-0001"',
            'access_token = "your-token-goes-here-01"',
        )
        for sample in samples:
            self.assertEqual([], VALIDATOR.scan_text(sample), sample)

    def test_ordinary_prose_with_sk_dash(self) -> None:
        sample = "A risk-based, task-force style review of disk-usage notes."
        self.assertEqual([], VALIDATOR.scan_text(sample))

    def test_placeholder_exemption_does_not_cover_token_patterns(self) -> None:
        # A placeholder word elsewhere in the line must not exempt a
        # high-confidence token pattern.
        sample = "example token: " + "gh" + "p_" + ("Ab3" * 12)
        self.assertIn("possible github-token", VALIDATOR.scan_text(sample))


class PrivateDenylistTests(unittest.TestCase):
    def test_denylist_file_still_loads(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "denylist.txt"
            path.write_text("# comment\nSyntheticBlockedWord\n\n", encoding="utf-8")
            previous = os.environ.get("PUBLICATION_DENYLIST_FILE")
            os.environ["PUBLICATION_DENYLIST_FILE"] = str(path)
            try:
                self.assertEqual(["SyntheticBlockedWord"], VALIDATOR.load_private_denylist())
            finally:
                if previous is None:
                    del os.environ["PUBLICATION_DENYLIST_FILE"]
                else:
                    os.environ["PUBLICATION_DENYLIST_FILE"] = previous

    def test_missing_denylist_file_is_an_error(self) -> None:
        previous = os.environ.get("PUBLICATION_DENYLIST_FILE")
        os.environ["PUBLICATION_DENYLIST_FILE"] = "/nonexistent/denylist.txt"
        try:
            with self.assertRaises(ValueError):
                VALIDATOR.load_private_denylist()
        finally:
            if previous is None:
                del os.environ["PUBLICATION_DENYLIST_FILE"]
            else:
                os.environ["PUBLICATION_DENYLIST_FILE"] = previous


if __name__ == "__main__":
    unittest.main()
