import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "ci"))
import sec_r04_generated_config_probe as probe


class GeneratedConfigProbeTests(unittest.TestCase):
    def test_rebuilt_identity_mismatch_blocks_before_execution(self):
        source = "a" * 40
        binding = {"source_sha": source, "qualification": "SAME_RUN_CANDIDATE_NOT_RELEASE",
                   "release_eligible": False, "collector_image_config_id": "sha256:" + "b" * 64,
                   "binary_sha256": probe.CANDIDATE_SHA256}
        with tempfile.TemporaryDirectory() as temp, patch.object(probe.subprocess, "run") as run:
            binary = Path(temp) / "fake"
            binary.write_bytes(b"not the reviewed candidate")
            with self.assertRaisesRegex(ValueError, "differs"):
                probe.check_binary(binary, binding, source)
            run.assert_not_called()

    def test_validate_preserves_fixed_filelog_gate_and_synthetic_secret(self):
        marker = "# fixed marker\n"
        with tempfile.TemporaryDirectory() as temp, patch.object(probe.subprocess, "run") as run:
            run.return_value = subprocess.CompletedProcess([], 0, "", "")
            result = probe.validate(Path("/fake"), marker + "token: ${env:EXAMPLE_TOKEN}",
                                    Path(temp), marker, True)
            self.assertTrue(result["passed"])
            self.assertIn("--feature-gates=stanza.synchronousLogEmitter", run.call_args.args[0])
            self.assertEqual(run.call_args.kwargs["env"]["EXAMPLE_TOKEN"], "qualification-only-not-a-credential")
            self.assertEqual((Path(temp) / "config.yaml").read_text(), marker + "token: ${env:EXAMPLE_TOKEN}")

    def test_rejected_positive_and_accepted_negative_fail(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(probe.subprocess, "run") as run:
            for expected, returncode in [(True, 1), (False, 0)]:
                run.return_value = subprocess.CompletedProcess([], returncode, "", "")
                self.assertFalse(probe.validate(Path("/fake"), "synthetic", Path(temp), "# marker", expected)["passed"])
