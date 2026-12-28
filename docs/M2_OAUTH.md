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
