import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "ci"))
import sec_r04_sqlite_probe as probe


class SQLiteProbeTests(unittest.TestCase):
    def test_synthetic_probe_does_not_authorize_package_or_release(self):
        result = probe.probe()
        self.assertEqual(result["status"], "SYNTHETIC_SMOKE_ONLY")
        self.assertTrue(result["wal_full_smoke"])
        self.assertTrue(result["fts5_smoke"])
        self.assertTrue(result["commit_reopen_smoke"])
        for key in ("package_provenance_verified", "session_extension_qualified",
                    "four_cves_remediated", "release_eligible"):
            self.assertFalse(result[key])
        self.assertTrue(result["sqlite_source_id"])
