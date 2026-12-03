# SEC-R04-A — OpenSSL 3.5.10 Alpine qualification (candidate only)

Baseline PR #118: b16775b99f8dc2f9b9ec2964e1cfd4b176b8d6e2. Separate bounded candidate branch; PR #118 stays frozen. Official OpenSSL 3.5 release notes (2026-12-01): https://openssl-library.org/news/openssl-3.5-notes/ lists fixes for CVE-2026-107493, CVE-2026-107494, CVE-2026-124709, CVE-2026-121482 and CVE-2026-84786. Alpine v3.23 main x86_64 index lists libcrypto3 and libssl3 3.5.10-r0: https://pkgs.alpinelinux.org/packages?arch=x86_64&branch=v3.23&repo=main . The v3.24 package family exists, but direct current x86_64 subpackage pages could not be independently verified; hosted builds must resolve both packages from the original base's signed repository and fail closed otherwise. Do not import edge or unsigned APKs.

Archived final Grype distro metadata: backend runtime, migration, UAT Alpine 3.23.8; frontend, production frontend, gateway and PostgreSQL Alpine 3.24.4. The legacy Collector is unchanged. Six Dockerfiles cover seven image roles. Existing apk upgrade, base digests, repository trust, CA injection, build flags, user and runtime behavior are retained. The added build assertion requires both exact installed package versions; it is not an APK pin or permanent maximum, and a superseding version requires separate qualification. No scanner changes, exception renewal or gate modifications.

Local evidence: source-only insertion/reversal checks on each of six Dockerfiles. POSIX sh mock of apk info -v exercised exact pair, old crypto, old ssl, missing ssl, superseding package revision and apk failure (six cases passed). These are shell logic tests, not Alpine or Docker runtime tests. No local repository checkout (DNS unavailable), Docker or APK runtime. No local full regression results claimed.

Hosted acceptance required:
- build all exact roles using existing workflows; verify signed APK resolution, both installed versions, SBOM and exact config-ID/source binding, scanner database freshness and eight original ZIP hashes; confirm target five CVEs across both libraries absent in seven roles; compare ALL new/changed findings and do not infer zero severe from upgrade;
- check Python ssl runtime version and psycopg TLS linkage, valid and invalid certificates, all 15 PostgreSQL/TLS fixture tests, PostgreSQL migration and restart, Nginx TLS and browser tests; no unqualified binary adoption;
- preserve all 13 required contexts; run existing CI, no polling under AGENTS.md; retain all legal/physical HA and production security gates;
- existing staging policy expired 2026-11-30 23:59:59 IST. Staging and SH-02 must remain blocked unless valid separately owner-approved policy or separately approved zero-severe path satisfies the existing gate. Do not renew or add exceptions. No bypass or premature SH-03, no receipt issuance or reconciliation activation, no merge or production deployment.
- ARM64 remains separately qualified; this candidate targets existing hosted x86_64 verification.

Status: source candidate only. Actual package installation, rescans and compatibility remain pending hosted evidence.
