# APTron technology radar — initial assessment, 7 December 2026

This is a research and qualification queue, not an assertion of implementation or a change to release policy. Each trial requires current repository inspection, supported release notes, compatibility/security/license assessment, a measured improvement, exact tests and rollback. Research should support the current staging work rather than distract from it.

| Area | Candidate practice | Disposition | Qualification evidence |
| --- | --- | --- | --- |
| Frontend | Consistent dashboard hierarchy, time filters, status and drill-down | Trial | Operator journeys, browser screenshots, accessibility and existing regressions |
| Frontend | Core Web Vitals instrumentation, stable browser APIs | Assess | LCP/INP/CLS baseline using synthetic sessions; privacy and browser compatibility |
| Collector | OpenTelemetry semantic conventions and secure configuration | Trial | Exact version compatibility, negative identity tests, bounded telemetry and rollback |
| Backend | Instrument service health; control metric cardinality | Trial | Resource budget, tenant isolation, predictable metric labels |
| Supply chain | SLSA v1.2 provenance concepts | Assess | Build/source digest binding and verification, no certification claim |
| Community | README, contribution guidance and community health files | Trial | Validated links, tested quickstart, independent legal and release review |

Official references checked on 7 December 2026:

- [Grafana dashboard best practices](https://grafana.com/docs/grafana/latest/visualizations/dashboards/build-dashboards/best-practices/)
- [OpenTelemetry semantic conventions](https://opentelemetry.io/docs/specs/semconv/) and [Collector security](https://opentelemetry.io/docs/security/config-best-practices/)
- [Prometheus instrumentation practices](https://prometheus.io/docs/practices/instrumentation/)
- [Web Vitals and browser baseline](https://web.dev/)
- [SLSA v1.2](https://slsa.dev/spec/v1.2/)
- [GitHub community profile](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/about-community-profiles-for-public-repositories)

Refresh official release notes, advisory feeds and documentation for React, Vite, Python, FastAPI, PostgreSQL, Go and Collector before proposing upgrades. Use broader industry sources to compare approaches, but verify authoritative claims and avoid adopting experimental features without evidence. Keep license decisions, production gates, current supported topology and approved scope intact.
