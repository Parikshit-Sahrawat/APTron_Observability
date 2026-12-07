"""Fail-closed target SQLite evidence; never certifies release."""
import datetime
import hashlib
import json
import os
import pathlib
import re
import sys

TARGETS = {"CVE-2026-119373", "CVE-2026-119374", "CVE-2026-119379", "CVE-2026-119586"}
VERSION = "3.46.1-7.el10_3"

def assess(root):
    def load(name):
        return json.loads((root / name).read_text())
    image = (root / "image.id").read_text().strip()
    source = (root / "source.sha").read_text().strip()
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", image) or not re.fullmatch(r"[0-9a-f]{40}", source) or source != os.environ.get("GITHUB_SHA"):
        raise ValueError("Missing or mismatched image/source identity")
    sbom, cdx, scan, db = (load(p) for p in ("sbom.syft.json", "sbom.cdx.json", "grype.json", "grype-db.json"))
    if sbom.get("source", {}).get("metadata", {}).get("imageID") != image or scan.get("source", {}).get("target", {}).get("imageID") != image:
        raise ValueError("SBOM/scan image mismatch")
    if cdx.get("bomFormat") != "CycloneDX" or not cdx.get("components") or not isinstance(scan.get("matches"), list):
        raise ValueError("Missing evidence")
    stamp = datetime.datetime.fromisoformat(db["built"].replace("Z", "+00:00"))
    now = datetime.datetime.now(datetime.timezone.utc)
    if not db.get("valid") or not now - datetime.timedelta(days=7) <= stamp <= now + datetime.timedelta(minutes=5):
        raise ValueError("Invalid or stale vulnerability database")
    packages = [a for a in sbom["artifacts"] if a["name"] in {"sqlite", "sqlite-libs"}]
    if {a["name"] for a in packages} != {"sqlite", "sqlite-libs"} or any(a["type"] != "rpm" or a["version"].removeprefix("0:") != VERSION for a in packages):
        raise ValueError("Expected SQLite RPMs absent or wrong version")
    hits, severe = [], []
    for m in scan["matches"]:
        v = m["vulnerability"]
        ids = {v["id"]} | {x["id"] for x in m.get("relatedVulnerabilities", [])}
        if ids & TARGETS:
            hits.append(m)
        if v.get("severity", "Unknown").lower() in {"high", "critical", "unknown"}:
            severe.append(m)
    sqlite_severe = [m for m in severe if "sqlite" in m["artifact"]["name"].lower()]
    files = ("sbom.syft.json", "sbom.cdx.json", "grype.json", "grype-db.json", "image-inspect.json")
    result = {"source_sha": source, "image_id": image, "target_matches": len(hits),
              "sqlite_severe_matches": len(sqlite_severe), "all_severe_matches": len(severe),
              "target_cves": sorted(TARGETS), "release_eligible": False,
              "license_status": "PENDING_ACCOUNTABLE_REVIEW",
              "sha256": {p: hashlib.sha256((root / p).read_bytes()).hexdigest() for p in files}}
    (root / "sqlite-scan-qualification.json").write_text(json.dumps(result, indent=2) + "\n")
    if hits or sqlite_severe:
        raise ValueError("SQLite security findings remain")
    return result

if __name__ == "__main__":
    print(json.dumps(assess(pathlib.Path(sys.argv[1])), indent=2))
