# M2.6c — Isolated Gemini pilot staging

Status: templates only, no installation authorized or executed.

## Boundary
Only the authenticated gateway binds 127.0.0.1:8872 by default (verify availability first); 8870 and 8871 are reserved for the M1 synthetic gateway and HTTP fixture. Only gateway_status is exposed by the authenticated pilot. It returns synthetic status without contacting existing servers. Never run the unauthenticated gateway or M1 fixtures on a public route. No existing service, tunnel, firewall, reverse proxy or workspace will be changed.

## Owner-approved local preparation (not executed)
- Inspect available ports using ss -ltn; choose another unprivileged port if 8872 is occupied, never stop or reconfigure the occupant. GATEWAY_PORT controls the port; bind remains loopback-only.
- In a separate directory /opt/mcp-gateway-pilot, pin the exact reviewed Git commit; create its own Python 3.12+ virtual environment and install requirements.txt, run unittest discovery. Do not reuse any existing venv. Verify interpreter compatibility before using another version. Code and venv should be read-only to a dedicated non-login user mcp-gateway.
- Copy deploy/pilot.env.example to /etc/mcp-gateway/pilot.env with restrictive permissions (root-owned, 0600); fill in actual issuer, JWKS URL, exact owner ID, exact Gemini client ID and exact new HTTPS MCP resource URL. Issuer must match canonical discovery spelling (including root trailing slash). Resource path must be /mcp, without query or fragment. Use no client secret in this file; Gemini alone holds the OAuth client credentials.
- Review deploy/mcp-gateway-pilot.service before copying into /etc/systemd/system. It is an independent unit with no install/enable-on-boot section; after explicit approval create isolated user/group and directory, verify the unit, daemon-reload and start only this service. Stop only this service for rollback. Do not modify any other systemd unit.
- Verify local process listens only on 127.0.0.1 at the selected port. GET /.well-known/oauth-protected-resource/mcp must return exact public resource, issuer and scope. POST /mcp with initialize and no Authorization must return 401; authorization is required for all tool calls. Actual authorized smoke test requires real provider access token; do not paste tokens into shell history, chat or Git.

## Public pilot: separately blocked pending approval
Before configuring any new HTTPS tunnel/reverse proxy, complete provider metadata + token checks, runtime port/tunnel inventory (M0 open), security review including hard wall-clock JWKS transport deadline, and choose a separate new HTTPS endpoint; preserve all existing routes and services. Test the proxy Host/Origin behavior against the SDK, protected resource metadata route, TLS and no-token challenge before Gemini registration. Never disable DNS rebinding protection merely to make proxying work. Confirm only gateway_status is listed and no production upstream can be reached. See docs/M2_ISSUER_CANDIDATE.md for registration/refresh acceptance. No automatic cutover.

## Local CI
The tests exercise the actual local process and socket using an ephemeral synthetic signing key, plus in-process tests for tool exposure and issuer/resource/port configuration. This is not a public HTTPS or Gemini handshake test.

## Runtime preflight (M2.6d)
Use deploy/preflight.sh on the host after reviewing it; instructions and remaining blockers in docs/M2_RUNTIME_READINESS.md. The eight-second auth wait limits requests but is not a hard network-thread deadline. Until runtime and transport acceptance is complete, do not create the public endpoint.
