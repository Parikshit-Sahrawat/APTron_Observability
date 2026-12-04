"""Candidate-only negotiation contract. No active Agent or API caller."""
import re

# Exact binary from artifact 15750916207 application-compatibility.json.
CANDIDATE_SHA256 = "5c7be789d46878e8b58a5584af6cf517a1a64e5bf199a727ac75ea63acd965f3"
CANDIDATE_VERSION = "0.165.0"


def negotiate(scope, observed_sha256, version_stdout):
    if scope != "isolated-candidate":
        raise ValueError("Candidate negotiation is restricted to isolated qualification")
    if observed_sha256 != CANDIDATE_SHA256:
        raise ValueError("Collector candidate binary identity mismatch")
    if not isinstance(version_stdout, str) or not re.fullmatch(
        r"otelcol-contrib(?: version)? 0\.165\.0\s*", version_stdout
    ):
        raise ValueError("Collector candidate version mismatch")
    return {"schema": 1, "profile": "legacy-compat-candidate-0.165.0",
            "version": CANDIDATE_VERSION, "binary_sha256": CANDIDATE_SHA256,
            "checkpoint_encoding": "protobuf", "direct_legacy_rollback_supported": False,
            "generated_configuration_validated": False, "runtime_authorized": False,
            "receipt_issuance_authorized": False, "release_eligible": False}
