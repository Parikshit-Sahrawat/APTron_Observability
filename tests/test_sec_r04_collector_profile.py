import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "ci"))
import sec_r04_collector_profile as profile


class CollectorProfileTests(unittest.TestCase):
    def test_exact_candidate_has_no_runtime_authority(self):
        result = profile.negotiate("isolated-candidate", profile.CANDIDATE_SHA256,
                                   "otelcol-contrib version 0.165.0\n")
        self.assertEqual(result["checkpoint_encoding"], "protobuf")
        for key in ("direct_legacy_rollback_supported", "generated_configuration_validated",
                    "runtime_authorized", "receipt_issuance_authorized", "release_eligible"):
            self.assertFalse(result[key])

    def test_unknown_scope_rejected(self):
        for scope in ("production", "staging", None):
            with self.subTest(scope=scope), self.assertRaises(ValueError):
                profile.negotiate(scope, profile.CANDIDATE_SHA256, "otelcol-contrib 0.165.0")

    def test_wrong_digest_rejected(self):
        with self.assertRaises(ValueError):
            profile.negotiate("isolated-candidate", "0" * 64, "otelcol-contrib 0.165.0")

    def test_wrong_or_ambiguous_version_rejected(self):
        for version in ("otelcol-contrib 0.123.0", "otelcol-contrib 0.165.0-dev",
                        "otelcol-contrib 0.165.0\nother version 0.123.0", None):
            with self.subTest(version=version), self.assertRaises(ValueError):
                profile.negotiate("isolated-candidate", profile.CANDIDATE_SHA256, version)
