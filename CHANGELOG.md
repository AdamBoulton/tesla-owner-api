# Changelog

## 1.0.0 — 2026-12-21

- Initial clean open-source release prepared with zero personal or sensitive identifiers.
- OpenAPI 3.0.3 spec (`openapi.yaml`): 173 paths, 188 operations, `Product`, `VehicleDataResponse`, and `CommandResult` schemas, `?endpoints=` query parameter for API v96+ GPS, and typed `requestBody` schemas for the top 15 vehicle commands.
- Zero-dependency Python package & CLI (`tesla-api`): `login`, `products`, `status` (with `--location` and `--wake`), `wake`, `precondition`, `get`, `post`, and `command`.
- Security hardening: atomic mode-`0600` token persistence, thread-locked refresh handling, `HTTP 401` single auto-refresh, and `HTTP 408` wake-and-wait retries.
- Custom SVG logo (`assets/logo.svg`), hero banner (`assets/banner.jpg`), pinned Swagger UI (`swagger-ui-dist@5.36.0`), unit tests, and CI workflow (including automated secret/PII leak checks).
