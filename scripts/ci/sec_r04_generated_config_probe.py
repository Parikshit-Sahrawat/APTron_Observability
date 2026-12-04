"""Isolated, digest-bound generated-config validation; never authorizes deployment."""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path
from types import SimpleNamespace
from uuid import UUID

from sec_r04_collector_profile import CANDIDATE_SHA256, negotiate


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check_scan(root, role, source, image, zero_required):
    report = json.loads((root / "qualification.json").read_text())
    if (report.get("role"), report.get("source_sha"), report.get("image_config_id"),
            report.get("release_eligible")) != (role, source, image, False):
        raise ValueError("Candidate scan binding mismatch")
    expected = {"sbom.syft.json", "sbom.cdx.json", "grype.json", "grype-db.json", "licenses.json"}
    hashes = report["evidence_sha256"]
    if set(hashes) != expected or any(digest(root / name) != hashes[name] for name in expected):
        raise ValueError("Candidate evidence checksum mismatch")
    scan = json.loads((root / "grype.json").read_text())
    sbom = json.loads((root / "sbom.syft.json").read_text())
    if (scan["source"]["target"]["imageID"] != image or
            sbom["source"]["metadata"]["imageID"] != image):
        raise ValueError("Candidate scan image identity mismatch")
    severe = sum(m["vulnerability"].get("severity", "Unknown").lower()
                 in {"critical", "high", "unknown"} for m in scan["matches"])
    if severe != report["severe_matches"] or (zero_required and severe):
        raise ValueError("Candidate scan severe-match requirement failed")
    return severe


def check_binary(binary, binding, source):
    if (binding.get("source_sha") != source or
            binding.get("qualification") != "SAME_RUN_CANDIDATE_NOT_RELEASE" or
            binding.get("release_eligible") is not False or
            not re.fullmatch(r"sha256:[0-9a-f]{64}", binding.get("collector_image_config_id", ""))):
        raise ValueError("Rebuilt Collector source binding mismatch")
    observed = digest(binary)
    if observed != binding.get("binary_sha256") or observed != CANDIDATE_SHA256:
        raise ValueError("Rebuilt Collector differs from reviewed candidate bytes")
    result = subprocess.run([str(binary), "--version"], check=True,
                            capture_output=True, text=True, timeout=15,
                            env={"PATH": "/usr/bin:/bin"})
    return negotiate("isolated-candidate", observed, result.stdout)


def validate(binary, text, directory, marker, expected_valid):
    config = directory / "config.yaml"
    config.write_text(text)
    config.chmod(0o600)
    env = {"PATH": "/usr/bin:/bin", "HOME": str(directory)}
    for name in re.findall(r"\$\{env:([A-Z][A-Z0-9_]*)\}", text):
        env[name] = str(directory) if name == "OPSCONTROL_AGENT_STATE_DIR" else "qualification-only-not-a-credential"
    command = [str(binary), "validate", "--config", str(config)]
    if text.startswith(marker):
        command.append("--feature-gates=stanza.synchronousLogEmitter")
    result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=30)
    return {"passed": (result.returncode == 0) == expected_valid,
            "expected_valid": expected_valid, "exit_code": result.returncode,
            "config_sha256": digest(config), "diagnostics": result.stderr[-2000:]}


def generated_cases(binary):
    from app.telemetry.configuration import FILELOG_HANDOFF_MARKER, MethodInput, generate
    cases = []
    with tempfile.TemporaryDirectory(prefix="sec-r04-config-") as temp:
        root = Path(temp)
        log = root / "synthetic.log"
        log.write_text("synthetic-only marker\n")
        source = SimpleNamespace(connection_config={"opscontrol": {"os_type": "Linux"}},
                                 organization_id=UUID(int=1))
        collector = SimpleNamespace(configuration={}, id=UUID(int=2))
        methods = [("HOST_METRICS", {}), ("SERVICES", {"services": ["synthetic.service"]}),
                   ("FILE_LOG", {"paths": [str(log)], "start_at": "beginning"}),
                   ("METRIC_SCRAPE", {"targets": ["127.0.0.1:9090"]}),
                   ("SYSLOG_RECEIVER", {}), ("OTLP_RECEIVER", {"signals": ["Logs", "Metrics", "Traces"]})]
        entries = [SimpleNamespace(id=UUID(int=i + 10), **MethodInput(
            name=kind, method_type=kind, configuration=config).model_dump())
                   for i, (kind, config) in enumerate(methods)]
        for label, selected in [(m.method_type, [m]) for m in entries] + [("combined", entries)]:
            text = generate(collector, source, selected, "https://ingest.example.test")
            cases.append({"case": label, **validate(binary, text, root, FILELOG_HANDOFF_MARKER, True)})
        cases.append({"case": "invalid-config", **validate(binary, "receivers: [\n", root,
                                                               FILELOG_HANDOFF_MARKER, False)})
    return cases


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--source", required=True)
    p.add_argument("--image", required=True)
    args = p.parse_args()
    outcome = {"schema": 1, "source_sha": args.source, "image_config_id": args.image,
               "status": "BLOCKED", "runtime_authorized": False, "release_eligible": False,
               "receipt_issuance_authorized": False}
    try:
        binding = json.loads(Path("/binding.json").read_text())
        collector_id = binding["collector_image_config_id"]
        outcome["collector_severe"] = check_scan(Path("/collector-scan"), "otel-contrib-r03-rebuilt",
                                                  args.source, collector_id, True)
        outcome["uat_severe"] = check_scan(Path("/uat-scan"), "backend-alpine-uat-patched-r03",
                                            args.source, args.image, False)
        binary = Path("/usr/local/bin/otelcol-contrib")
        outcome["profile"] = check_binary(binary, binding, args.source)
        outcome["cases"] = generated_cases(binary)
        if all(case["passed"] for case in outcome["cases"]):
            outcome["status"] = "GENERATED_CONFIG_VALIDATION_ONLY"
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as error:
        outcome["error"] = str(error)
    print(json.dumps(outcome, indent=2))
    if outcome["status"] != "GENERATED_CONFIG_VALIDATION_ONLY":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
