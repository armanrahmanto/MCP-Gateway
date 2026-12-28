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

## Hydra pilot candidate
Ory's current API documentation explicitly supports RFC8707 resource at authorization and token endpoints, enabled via feature_flags.resource_indicators_enabled. Consent must grant exact requested resource URI. JWT strategy is configurable; self-hosted version/edition support and actual RFC9068 typ/client_id/scope shape remain unverified. Hydra requires a separate login/consent app when self-hosted; no automatic consent or privileged admin exposure. Select Hydra for isolated feasibility testing, not production. Prefer existing reference login/consent implementation; measure total footprint. If JWT profile differs, evaluate authenticated introspection rather than relaxing token validation.
References: https://www.ory.com/docs/network/hydra/reference/api/o-auth-2-authorize ; https://www.ory.com/docs/network/hydra/reference/api/oauth-2-token-exchange ; https://www.ory.com/docs/oauth2-oidc/custom-login-consent/flow ; https://www.ory.com/hydra
Pilot gate: confirm OSS release feature availability, pin image, isolate DB and admin API, register exact redirect and resource, run PKCE authorization/refresh and wrong-resource rejection, inspect token claims without publishing tokens. No deployment yet.

Hydra pilot HOLD: GitHub latest OSS release v26.2.0 (https://github.com/ory/hydra/releases/tag/v26.2.0); RFC8707 explicitly documented in OEL v26.4.7 (https://www.ory.com/docs/self-hosted/oel/oauth2/changelog). OSS support not established. Do not install or purchase. Next evaluate OSS alternatives with explicit RFC8707 support, including Keycloak and node-oidc-provider; prefer maintained ready-to-run provider over custom issuer. Existing gateway tests and deployments unchanged.

Keycloak feasibility: official https://www.keycloak.org/securing-apps/mcp-authz-server documents experimental RFC8707 via --features=resource-indicators, resource_url client attribute, audience mapper, invalid_target rejection and matching resource across authorization/token requests. Suitable fallback pilot only; pin release and verify token profile and RAM. Logto is an additional candidate listed at https://mcp-auth.dev/provider-list with resource indicator support; verify official OSS documentation before selection. No provider deployed. Next prioritize Logto verification and concrete isolated provider pilot rather than further synthetic gateway changes.
