# Project state
2026-12-28: M0 IN PROGRESS. Repository verified; preliminary documentation audit recorded. README updated after existing-file conflict. No upstream source/deployment changes. Acceptance pending exact source revisions, transport entrypoints, OAuth, official requirement revalidation and live tunnel inventory. Next: bounded read-only source/tunnel inspection, then decide whether adapter is needed. No language or license selected; no runtime tests claimed.

M0.7: source entrypoints identified for all three servers; see audit. Preserve native HTTP for Memory/Backtest and existing SSH STDIO. Adapter only if tunnel capability insufficient. Next: official documentation revalidation, exact commit pinning and sanitized tunnel capability inspection. No live tests or upstream mutations. M0 remains open.

M0.8: official Google and MCP authorization references revalidated; branch heads pinned and earlier tree-ID label corrected in audit. Runtime tunnel inventory remains blocked by workspace-only access. Next obtain sanitized owner-side service/tunnel capability evidence and verify exact deployed revisions, then decide minimal gateway topology. No runtime or upstream changes.

Owner decision 2026-12-28: independent intermediary approved for initial development; no upstream modification. Proceed to M1 isolated synthetic transport prototype while runtime tunnel audit remains open. Production routing, credential provisioning and deployment are not approved by this decision. Keep M0 runtime acceptance pending.

## Migration policy (owner decision, 2026-12-28)
Gemini-first isolated gateway. Existing ChatGPT tunnels and all upstream services remain unchanged. Only after demonstrated Gemini stability, security and regression acceptance may a separately owner-approved ChatGPT migration to the same gateway begin. Parallel operation and duplicated integration effort are acceptable; existing project safety takes precedence. Preserve direct routes for rollback. No automatic cutover.

Owner priority: Gemini pilot supports WANUSADA first. Since native GitHub connector is currently unavailable to this Gemini account, evaluate existing MCP-SSH Git workflow in the wanusada workspace for repository synchronization. Begin with status, inspection and approved pull-only operations; write/push/merge require existing authorization and review gates, never bypass them. Preserve ChatGPT GitHub workflow and existing deployments. Verify actual Gemini tool schema and consent compatibility before enabling mutations.

M1.1 PASS: CI run 52216605701 at 99df5518c29bd35f517390eda10c5bbed0b8a9fc. M1.2 adds explicit synthetic backend status routing with invalid backend rejection; CI pending. No real forwarding, OAuth, deployment or upstream changes. Next: validate M1.2 then design isolated upstream adapters.

M1.2 PASS: CI 52216895540 at c710099c5e7013cbc6918b9b47425cdab8989702. M1.3 initial internal HTTP adapter uses SDK sessions and bounded timeouts; tests against local synthetic server only. External endpoints rejected. No public forwarding tool, credentials or real backend access. CI pending; next validate then add isolated STDIO adapter for WANUSADA priority.

M1.3 PASS: CI 52217649755 at 0b08a72747e3498c730e78bbbd7b3acbb9e97a18. M1.4 adds SDK STDIO adapter with fixed synthetic WANUSADA fixture, no configurable command or production access yet. CI pending. Next integrate adapters behind explicit routes; verify identity and authorization before any real backend.

M1.4 PASS: CI 52217760038 at a1b68a1b75e4bde1762f2985ac6beffa73e8e49f. M1.5 connects explicit backend_status route to fixed STDIO fixture or separate loopback HTTP fixture; validates structured responses. CI pending. No real upstream access or OAuth. Next verify end-to-end CI and review M1 before M2.

M1 synthetic acceptance PASS at 9ec94f2fc81b078deb9a21668bb8b48bb7c2ae9c (CI 52218113965). Review and remaining security limitations recorded in docs/M1_ACCEPTANCE.md. Next M2 resource-server OAuth design and negative tests; external authorization server selection pending. No deployment or upstream changes.

M2.1: separate OAuth resource prototype on loopback 8872; SDK protected resource metadata and deny-all verifier, placeholder invalid issuer, no token accepted. Tests check metadata and 401 challenge for missing/invalid tokens. CI pending. M1 remains unchanged; next implement verified token validation with synthetic issuer tests.

M2.1 PASS: CI 52218512806 at a800f09c1e7f36a29d37497235f1169cde8fcc5d. M2.2-3 adds isolated RS256 JWT verifier and negative tests for issuer, audience, expiry, nbf, required claims, scope, signature, algorithm and token type. Fixed test public key; no production issuer/JWKS, no principal mapping yet. OAuth endpoint remains deny-all until integration tests. CI pending.

M2.2-3 PASS: CI 52218703370 at 79e00be01132a45b37ca8c831739e1344c0ea9da. M2.4a integrates verifier into loopback resource prototype with optional synthetic public key file, default deny-all. Tests exercise authenticated initialize/list/call and reject wrong issuer/audience/scope/expiry. CI pending. External authorization server, discovery/JWKS rotation, real OAuth flow and Gemini registration remain pending; no upstream or deployment changes.

M2.4a PASS: CI 52218940068 at a144b61b8af0ed73be5e6b0cfcb785736f0f5b5b. M2.4b provider acceptance documented in docs/OAUTH_PROVIDER.md. ZITADEL candidate only; resource URL audience and resource consumption unverified. Next evaluate lightweight RFC8707 providers and trusted JWKS integration. No provider installed, no deployment changes.

M2.4c adds isolated PyJWKClient verifier with configured HTTPS URL, 300s JWKS cache, 3s network timeout, RS256/kid checks and synthetic rotation/failure tests. CI pending. Not wired into resource endpoint. Redirect restrictions, unknown-kid refresh rate limiting, provider discovery and real network tests remain required before production.

M2.4c PASS: CI 52219245252 at ca4ec043b54ac3e54edafd4494fd62fcb1ace90b. M2.4d bounded JWKS fetch uses HTTPX without redirects or environment proxies, 64 KiB/64-key limit and 5s minimum refresh interval per verifier. Mock HTTP tests pending CI. Real network, concurrent load, provider selection and endpoint integration remain pending. No deployment changes.

M2.4d PASS: CI 52219675096 at 81e5eec5e7ce962e59f8cf3903127782bb9fffe0; empty JWKS rejected and valid RSA fixture corrected. M2.4e wires configured HTTPS issuer/resource/JWKS to loopback OAuth prototype, rejects partial/mixed modes, default deny-all retained. CI pending. Real provider and public HTTPS deployment not selected; no upstream changes.

M2.4e PASS: CI 52219890005 at 543d8745f02568bf9cb72867e68d1aed1c2bf6dd. M2.4b Hydra selected for feasibility pilot based on documented RFC8707 support; self-hosted edition, login/consent footprint and token profile unverified. Next confirm pinned OSS release and prepare isolated pilot. No production selection or deployment.

Hydra pilot HOLD: GitHub latest OSS release v26.2.0 (https://github.com/ory/hydra/releases/tag/v26.2.0); RFC8707 explicitly documented in OEL v26.4.7 (https://www.ory.com/docs/self-hosted/oel/oauth2/changelog). OSS support not established. Do not install or purchase. Next evaluate OSS alternatives with explicit RFC8707 support, including Keycloak and node-oidc-provider; prefer maintained ready-to-run provider over custom issuer. Existing gateway tests and deployments unchanged.

Keycloak feasibility: official https://www.keycloak.org/securing-apps/mcp-authz-server documents experimental RFC8707 via --features=resource-indicators, resource_url client attribute, audience mapper, invalid_target rejection and matching resource across authorization/token requests. Suitable fallback pilot only; pin release and verify token profile and RAM. Logto is an additional candidate listed at https://mcp-auth.dev/provider-list with resource indicator support; verify official OSS documentation before selection. No provider deployed. Next prioritize Logto verification and concrete isolated provider pilot rather than further synthetic gateway changes.

Logto selected for isolated feasibility pilot based on official self-hosted MCP and RFC8707 guides. Latest release observed v1.47.0. docs/LOGTO_PILOT.md records setup, real token tests, trailing slash risk and owner deployment gate. No installation or upstream changes. Next prepare isolated deployment with verified image and hostname/TLS.

## Owner-approved lightweight pilot architecture (2026-12-28)
Use separate Go OAuth authorization layer (candidate xnyzer/mcp-oauth-gateway v0.6.1) and existing Python gateway for token validation, identity mapping, authorization and backend routing. Candidate selection is conditional on source/security audit, independent resource-server integration, exact audience and token profile, consent and refresh tests, and measured resource usage. Target idle RSS below 100 MB for OAuth component; no Docker or additional PostgreSQL required. VPS preflight: 1 vCPU, 1.6 GiB RAM, 1.1 GiB available, 14 GB disk available, Docker absent. Logto deployment deferred. Build/test in GitHub Actions before VPS pilot. No upstream changes, production credentials, or ChatGPT migration; Gemini-first WANUSADA priority. Architecture approval is not production deployment approval. Next audit pinned candidate source and establish isolated CI benchmark.

M2.5a source audit: xnyzer v0.6.1 direct integration BLOCKED by base-URL audience and deliberately scope-less issuance. See docs/GO_OAUTH_AUDIT.md. Keep Python verifier unchanged; compare Signet/ToolHive or bounded patch before benchmark. No deployment.

Owner approved native Go authorization application on 2026-12-28, superseding external provider pilot selection (Logto and xnyzer deferred). Preserve Python resource server. auth-server/ uses established Fosite/crypto libraries when integrated, bbolt planned; exact HTTPS /mcp audience, gateway.read and RFC9068 token contract. A0 config and deliberately non-serving executable plus Go CI added. CI pending verification; no Fosite or bbolt dependency yet. Next A1 storage contract and implementation after A0 CI. No deployment or upstream changes.

A0 PASS: Go CI 52227182984, Python CI 52227200045. A1 implemented bbolt v1.4.3 generic transactional Create/Get/Consume, private file mode, persistence and concurrent consume tests. CI pending. go mod tidy temporarily runs in CI; commit resolved go.sum before acceptance and enforce readonly modules. Generic storage is not yet Fosite storage; token hashing, expiry, grant-wide atomic rotation, directory ownership/symlink checks remain before production. No listener/deployment/upstream changes.

A1.1 CI 52227480463 PASS; captured verified go.sum and indirect x/sys, switched CI to readonly modules. A2 initial RSA2048 persistent key and public JWK implemented, tests persistence/signature/tamper/corrupt key. CI pending for new commits. Private key stored unencrypted in mode-0600 bbolt; directory hardening and rotation pending, no HTTP JWKS endpoint yet. No deployment.

A2 RSA and readonly dependency CI PASS 52232698923; Python PASS 52232710109. A3 adds isolated HTTP handler fixture for RFC8414 discovery and JWKS, tests metadata, S256, scope, public key and unsupported methods. Metadata advertises planned endpoints only in tests; main remains non-serving until endpoints implemented. CI pending. Next A4 manual client registry; no deployment.

A3 PASS Go 52233079016 Python 52233086363. A4 initial confidential client registry uses random 256-bit ID and secret, SHA256 digest of generated high-entropy secret, constant-time comparison, exact HTTPS redirect, gateway.read only. Unit tests pending CI. No admin CLI or public registration, no Fosite integration yet. Discovery fixture currently advertises none as planned but public clients not implemented; reconcile metadata before serving. Actual Gemini callback must be verified before registration. No deployment.
