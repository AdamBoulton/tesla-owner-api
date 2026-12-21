# Security Policy

## Reporting a Vulnerability

If you discover a security issue (for example, accidental exposure of sensitive identifiers, unsafe file permissions, or an auth flaw in the CLI), please report it privately using GitHub Security Advisories rather than opening a public issue.

## Token Handling Principles

- OAuth2 token files are always written atomically with mode `0600` inside a mode-`0700` directory.
- `tesla_owner_api.pkce` never prompts for, logs, or stores your Tesla password.
- Never commit `*tokens*.json` or paste bearer/refresh tokens into issues or pull requests.
