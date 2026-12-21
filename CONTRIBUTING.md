# Contributing

Contributions are welcome — especially typed OpenAPI `requestBody` schemas, newly verified response shapes, and bug fixes.

## Guidelines

1. **Never commit secrets or personal identifiers.** Use dummy placeholders (`5YJSA1E26HF000001`, `1234567890123456`, `user@example.com`, `My Tesla`).
2. **Sanitize examples.** Strip VINs, vehicle/user IDs, GPS coordinates, emails, display names, and tokens before adding anything under `examples/`.
3. **Verify before documenting.** When marking an endpoint or parameter as verified, include the HTTP status and date observed (without account identifiers).
4. **Keep the Python package zero-dependency.** `src/tesla_owner_api/` uses only the Python standard library so anyone can run it anywhere.

## Local checks

```bash
python -m py_compile src/tesla_owner_api/*.py
python -m unittest discover -s tests -v
```
