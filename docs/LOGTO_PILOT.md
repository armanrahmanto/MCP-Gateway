# Logto isolated pilot

Selected for feasibility testing, not production. Latest GitHub release observed: v1.47.0. Verify image tag and digest before installation.

Official references:
- https://docs.logto.io/use-cases/ai/mcp-server-add-auth
- https://docs.logto.io/use-cases/ai/mcp-server-enable-third-party-ai-agent-access
- https://docs.logto.io/authorization/role-based-access-control
- https://docs.logto.io/authorization/validate-access-tokens

## Setup and acceptance
1. Isolated Logto instance and dedicated database/role; no existing PostgreSQL or tunnel configuration changes. Keep admin interface private. Measure resource usage.
2. Register exact HTTPS gateway resource URL /mcp, permission gateway.read, dedicated pilot user and role. Do not enable default resource fallback. Register Gemini client with exact provider-supplied redirect URI and appropriate client authentication. No broad permissions.
3. Configure GATEWAY_ISSUER from discovery, GATEWAY_RESOURCE as exact registered URI, GATEWAY_JWKS_URL from trusted discovery. No secrets in GitHub.
4. Exercise authorization code with PKCE S256, consent, token exchange and refresh; verify actual JWT header typ, alg, kid and claims iss/aud/sub/client_id/scope/exp. Do not weaken verifier to accommodate unknown token profiles. Test wrong audience, ID token, missing scope, expired token, revoked refresh token.
5. Test Gemini discovery and gateway_status only. Check exact resource trailing slash behavior: current gateway accepts /mcp only, Logto guide warns some MCP SDK clients append slash. Resolve by explicit consistent URI if observed, never wildcard audience.
6. Record redacted results, CPU/RSS, and rollback. No backend access until identity mapping and authorization gates pass.

Deployment requires owner approval and actual hostname/TLS and redirect information. No live provider test yet.
