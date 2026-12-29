# M2.6f — Owner handoff for Gemini pilot

M2.6e CI 52407827966 PASS at 85e2dda: async JWKS and real slow loopback TLS tests. No production routes or provider accounts configured.

## Step 1 — Owner VPS preflight
Run reviewed deploy/preflight.sh on the host, not in a different project's sandbox. Share its sanitized output. Confirm independent tunnel capacity using the actual tunnel control panel; do not change current tunnels. The gateway workspace is not registered in MCP-SSH; do not bypass that boundary.

## Step 2 — Dedicated Auth0 tenant
With owner approval, create/select a separate Auth0 tenant on the free plan if the required features are available; do not purchase a plan. Before registering an app, copy the exact issuer URL from the tenant metadata (root including trailing slash).
Once dependencies are available in an isolated environment, run:

    python issuer_preflight.py https://YOUR-TENANT.auth0.com/

The command performs only public discovery and JWKS GET requests. It validates HTTPS same-origin endpoints, exact issuer, authorization code, PKCE S256, and usable RS256 public keys. It prints public issuer/JWKS URLs and capability flags locally; redact URLs if sharing a report. It does not request credentials or issue tokens. Auth0 root issuer only; separate provider/path handling would need review.

Google documents checking /.well-known/oauth-authorization-server first and stopping on an HTTP error. A 404/redirect is a blocker for this preflight even if the OIDC discovery document exists, not evidence to weaken the verifier. Inspect actual tenant discovery and Gemini behavior before selecting a fallback provider. Manual OAuth registration is supported in Developer Mode; a registration_endpoint is not required by this manual-profile check.

## Step 3 — After both checks
Choose a dedicated new HTTPS endpoint (exact /mcp resource), confirm feature availability and exact Gemini callback URI in the UI, register API/client and owner under the dedicated tenant as in M2_ISSUER_CANDIDATE.md. No client secret in Git or chat; enter directly in Gemini. Approve local-only pilot install separately, then new public route only after transport/tunnel review. Test only gateway_status first.

## Remaining gates
Real provider metadata/JWKS, actual token dialect and claims, grant/refresh/unlink, VPS/tunnel evidence and public Gemini handshake. The fetch deadline is cooperative async I/O; keep runtime health/rollback plan. Existing MCP services and ChatGPT routes unchanged.

Sources:
- https://developers.google.com/connected-apps/mcp/oauth
- https://developers.google.com/connected-apps/mcp/dev-mode/usage
- https://auth0.com/docs/secure/tokens/json-web-tokens/json-web-key-sets

## M2.7b update
Owner VPS port and Python preflight provided. Wheel-only install and both runtime/TLS smoke tests pass on target Python 3.14.4 at df19e82; see docs/M2_VPS_PREFLIGHT.md. Reuse the existing temporary venv for issuer_preflight.py; no need to reinstall for this check. Copy only the public root issuer URL or sanitized result to the chat, never secrets/tokens. Do not create a new public route until separate approval and tunnel inventory.

## M2.7c update — Actual issuer discovery
Owner provided successful live discovery/JWKS check from VPS: exact issuer, code/PKCE validation, two usable RS256 keys, refresh and both client-secret auth methods advertised. No token exchange, actual claims, consent, scope or Gemini tested. gateway:read not advertised (custom API still pending). Tenant compatibility toggle enabled and DCR off per owner screenshot. Do not publish tenant URL, user identity, credentials or private endpoints. Use the absolute venv interpreter path to avoid the observed nonfatal Python prefix warning. Next verify an independent public HTTPS route that Google can reach without OpenAI-specific transport authentication, including /mcp and /.well-known/oauth-protected-resource/mcp on the same host. Existing routes remain unchanged; do not assume the existing tunnel product allows external clients. Choose final resource URL first, then register Auth0 API and client with exact callback. No public route created or service installed.
