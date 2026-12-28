# M2 OAuth resource server

Baseline: M1 synthetic acceptance, commit 942548caefd97e187f8df4c7e19c1793d24839c8, CI 52218388487 success. M2 branch includes M1; neither is deployed.

## Boundary
Gateway is an OAuth resource server, not an authorization server. Use an established external issuer; selection and Gemini registration remain pending. Separate public HTTPS resource identifier from loopback bind address. Never forward Gemini bearer tokens to upstream MCP servers. Backend identity mapping remains disabled. No production secrets or endpoints in tests.

## Validation contract
Use MCP SDK AuthSettings and TokenVerifier with a maintained JWT verification library or issuer introspection as appropriate. For JWT access tokens, require trusted issuer, exact configured audience membership, expiry, subject, allowed asymmetric algorithm, signature and required scope; reject malformed tokens, unknown keys, missing claims and ID tokens where distinguishable. Trust only configured issuer/JWKS, never token-provided key URLs. Fail closed on verification errors. Scope gateway:read permits synthetic tools only. Publish protected resource metadata and verify WWW-Authenticate discovery. No unauthenticated tool calls.

## Acceptance tests
Synthetic signed access token and local test keys; reject missing token, wrong signature, expired token, wrong issuer, wrong audience, missing scope, malformed token and unsupported algorithm. Verify metadata, authenticated initialize/list/call and no upstream access. External issuer interoperability, TLS, Gemini OAuth handshake and refresh remain separate acceptance gates. Do not expose the existing unauthenticated M1 entrypoint publicly.

## Next
Implement isolated verifier and negative tests; then wire SDK resource server and run CI. Preserve all existing MCP servers and ChatGPT tunnels.


## M2.6 pilot plan (2026-12-28)
Google Developer Mode supports an HTTPS custom MCP URL and either manual pre-registered client credentials or DCR. For a single-owner pilot, prefer manual registration with a dedicated OAuth client; do not build a custom authorization service or enable open DCR. This is a proposed pilot configuration, not proof of interoperability.

Issuer selection gates:
- Established provider, HTTPS discovery returning HTTP 200 at a location accepted by Gemini, exact issuer identity, authorization code + PKCE S256 and refresh support.
- Dedicated client with exact Gemini redirect URI(s) obtained from the actual UI/official guide, no wildcard callbacks. Keep credentials outside Git.
- Resource-specific access tokens (not Google ID tokens), RS256/RFC 9068 compatible claims or separately reviewed verifier/introspection adaptation. Confirm actual resource/audience parameter handling; do not disable checks for interoperability.
- Consent restricted to the owner/test account; scope gateway:read only. Verify token refresh, expiry, wrong audience and disconnect/revocation behavior.
- Public TLS gateway endpoint and authorization service are separate from existing MCP deployments. No public exposure before owner approval and runtime security review.

M2.6a adds a local HTTPS JWKS fixture with ephemeral CA, real TLS trust/hostname verification and SDK MCP boundary calls. It does not implement an authorization-code exchange or test Gemini. The MCP endpoint in this fixture is in-process ASGI; only JWKS transport uses real TLS. Remaining: hard wall-clock JWKS fetch deadline, select provider and test actual metadata/token compatibility, approve isolated endpoint deployment, then Gemini Developer Mode validation.

References:
- https://developers.google.com/connected-apps/mcp/oauth
- https://developers.google.com/connected-apps/mcp/dev-mode/usage
- https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization
