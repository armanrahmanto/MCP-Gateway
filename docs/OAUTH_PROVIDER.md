# OAuth provider acceptance

M2.4a passed CI 52218940068 at a144b61b8af0ed73be5e6b0cfcb785736f0f5b5b.

Keep gateway provider-neutral. Do not implement a custom authorization server. Candidate ZITADEL supports PKCE, JWT access tokens and PostgreSQL; its project audience convention requires verification against MCP resource URL requirements. No provider selected or installed.

References:
- https://developers.google.com/connected-apps/mcp/oauth
- https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization
- https://zitadel.com/docs/guides/integrate/login/oidc/oauth-recommended-flows
- https://zitadel.com/docs/guides/integrate/zitadel-apis/access-zitadel-apis

Acceptance: HTTPS discovery; exact issuer; authorization code S256 PKCE; exact redirect registration; refresh and revocation; resource-bound access token; verified signature or authenticated introspection; scope and subject/client identity; key rotation; no ID-token acceptance. Test actual Gemini registration and authorization flow. Measure idle RSS and CPU before selecting deployment. Isolate credentials and database from existing services. No public exposure before negative tests and owner approval.

Next: evaluate lightweight provider candidates with RFC 8707 resource indicators; implement bounded trusted JWKS verification without caller-selected URLs. Preserve default deny-all.
