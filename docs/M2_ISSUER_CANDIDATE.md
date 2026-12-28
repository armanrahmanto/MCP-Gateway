# M2.6b — Authorization provider candidate

Date: 2026-12-29. Status: documentation review and synthetic tests only.

## Decision

First candidate: hosted Auth0, dedicated tenant and manually registered OAuth client, not the Auth0 MCP management server. Its configurable RFC 9068 dialect matches the current gateway verifier (at+jwt, RS256, client_id, sub, scope, aud, iss and expiry); RFC 8707 resource compatibility is documented but must be enabled on the tenant. Hosted identity avoids an extra service or DB on the existing VPS. WorkOS AuthKit is a fallback: documented resource indicators are suitable but its manual-registration default resource behavior and exact token header/claim compatibility need separate testing. Do not adapt or weaken verifier claims based on assumptions. Auth0 has a free plan; verify feature availability and terms in the actual tenant before any commitment. No account, tenant, secrets or paid subscription created.

## Dedicated pilot configuration (after owner approval)
1. Select a separate tenant, not an existing application tenant. Restrict owner access; disable public signups where applicable. Use the provider's user ID as the exact subject (not email).
2. Register a custom API whose identifier is the exact new public gateway MCP URL, including the path; select RS256 and RFC 9068 access token profile; define gateway:read. Use a short access-token lifetime and allow offline access only for controlled refresh tests. Keep issuer/JWKS from real provider metadata, not guessed URLs.
3. Enable Resource Parameter Compatibility Profile per official provider guide. Verify the advertised issuer and exact resource audience. If Gemini omits resource, inspect its actual request first; a dedicated tenant default audience may be evaluated separately, never applied to a shared tenant. Reject wrong/missing audience.
4. Manually register a confidential OAuth client solely for Gemini, authorization code + PKCE S256, refresh grant if needed. No client_credentials grant, no open DCR, no wildcard callbacks. Exact redirect URI and client authentication method from Gemini configuration; don't invent them.
5. Configure gateway via GATEWAY_ISSUER, GATEWAY_RESOURCE, GATEWAY_JWKS_URL, GATEWAY_ALLOWED_SUBJECT, GATEWAY_ALLOWED_CLIENT_ID. The last two are mandatory for JWKS mode. A fixed public key is for offline fixtures; never use the unauthenticated M1 entrypoint. Client secret goes only into Gemini's auth configuration; neither Git nor the gateway.
6. Before external exposure, confirm local startup and separate HTTPS deployment review (including request timeout and tunnel isolation). Capture sanitized issuer discovery and signed-token validation; then Gemini initialize, tools/list, gateway_status, wrong audience/user/client denial, refresh and unlink/revocation behavior. No backend routing until separate authorization and acceptance.

## Known gaps
Provider features not exercised in real tenant; manual registration, grant exchange, actual Gemini resource parameter, provider access-token expiry/refresh/unlink semantics and external TLS not verified. JWT verification alone does not provide instant revocation before token expiry. Hard wall-clock JWKS deadline remains open.

## Official references
- https://auth0.com/docs/secure/tokens/access-tokens/access-token-profiles
- https://auth0.com/docs/get-started/apis/configure-access-token-profile
- https://support.auth0.com/center/s/article/mcp-audience-error-with-auth0
- https://auth0.com/docs/secure/tokens/refresh-tokens
- https://auth0.com/faq
- https://workos.com/docs/authkit/mcp
- https://developers.google.com/connected-apps/mcp/dev-mode/usage
- https://developers.google.com/connected-apps/mcp/oauth
