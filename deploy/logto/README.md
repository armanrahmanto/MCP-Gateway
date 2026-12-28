# Local-only Logto pilot
Adapted from https://github.com/logto-io/logto/blob/v1.47.0/docker-compose.yml (upstream demonstration configuration). Not production-ready. Requires owner deployment approval.

Preflight: check Docker Compose, free RAM/disk, ports 18801/18802, registry tag and digest. Do not install Docker or alter host firewall automatically. Copy .env.example to .env with mode 600; generate a fresh hexadecimal password locally. Never commit .env. Run docker compose config --quiet, docker compose pull, docker compose up -d. Check logs privately, discovery at http://127.0.0.1:18801/oidc/.well-known/openid-configuration and docker stats --no-stream. Admin only via local access or authorized SSH forwarding. Do not publish endpoints yet.

Rollback: docker compose down (preserve pilot volume). Never use global prune or modify other containers. No existing database, tunnel, or MCP service changes. Local HTTP is for provider smoke test only; gateway dynamic JWKS requires HTTPS. Actual OAuth integration needs separate TLS hostnames and exact redirect URI. Image tag, compose runtime, memory footprint and JWT profile not yet verified.
