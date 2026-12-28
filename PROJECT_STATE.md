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

M2.2: offline RS256 access-token verifier and synthetic negative tests added. Fixed trusted key only; issuer discovery, rotation, SDK HTTP integration and Gemini interoperability pending. CI pending. No deployment or upstream changes.

M2.2 PASS: CI 52247676552 at b8232c0feca69f90176d86dbb89c70a991b64bca. M2.3 adds separate loopback OAuth SDK entrypoint and ASGI HTTP boundary tests. CI pending; no external issuer, TLS, production routing or deployment. Next verify CI and metadata discovery.

M2.3 PASS: CI 52248049909 at daf30a084cc6d1a0ab9cebcee03fc43e1bdea574. M2.4 adds SDK protected-resource metadata and challenge assertions for canonical HTTPS resource, issuer and scope. CI pending. External issuer discovery, JWKS rotation and actual Gemini handshake remain pending; no deployment or upstream changes.

M2.4 PASS: CI 52248628406 at e70c263. M2.5a PASS: CI 52275637432 at f843864 (mock JWKS rotation). M2.5b adds explicitly configured HTTPS JWKS URL, 60s set cache, 5s fetch timeout and mutually exclusive key sources. CI pending. No automatic issuer discovery, real HTTPS test, redirect hardening, concurrency bound or external issuer selected. No deployment or upstream changes.

M2.5b PASS: CI 52287798737 at febf8b7. M2.5c restricts JWKS retrieval to the configured HTTPS endpoint (no redirects or implicit proxies), accepts HTTP 200 only, limits response to 256 KiB and 64 keys, and caches successful parsed sets using PyJWT. Synthetic fault/cache tests added; CI pending. Concurrency/rate controls, wall-clock timeout, external issuer discovery and real TLS/Gemini interoperability remain pending. No upstream changes or deployment.

M2.5c PASS: CI 52322757296 at caa883f. M2.5d adds per-instance serialized JWKS cache lookup/refresh, minimum 5-second interval between network attempts (including failures), and maximum 8 outstanding verifier JWKS jobs; overflow denied, cancellation retains job slot until completion. Synthetic rate/rotation/cancellation tests added; CI pending. Valid newly rotated keys may temporarily be denied during cooldown or overload. Wall-clock network deadline, external issuer, actual TLS/Gemini validation and live upstream audit remain pending. No deployment or upstream changes.

M2.5d PASS: CI 52333438036 at 7be5374. M2.6a adds real loopback HTTPS JWKS integration with ephemeral CA, untrusted/hostname mismatch denial, and wrong/correct audience checks through synthetic SDK MCP initialize/list/call. CI pending. Official Google documentation rechecked: manual registration supported in Developer Mode; proposed dedicated client, established issuer, no custom AS or open DCR. Provider selection, real authorization-code/refresh flow, public MCP TLS and wall-clock JWKS deadline remain pending. No deployment, credentials or upstream changes.

M2.6a PASS: CI 52334077188 at 2ff1647 (real loopback TLS JWKS). M2.6b selects hosted Auth0 as first candidate based on RFC 9068 and resource parameter support; candidate only, no tenant created. Adds mandatory exact owner subject and client ID pins in JWKS mode; tests include valid signed tokens for wrong owner/client and audience membership. CI pending. Provider account/configuration, real discovery, grant/refresh flow, external TLS and hard wall-clock deadline remain pending; see docs/M2_ISSUER_CANDIDATE.md. No deployment or upstream changes.

M2.6b PASS: CI 52406264076 at 9b8fea5. M2.6c isolates pilot on loopback port 8872 (configurable, reserves M1 8870/8871), exposes only gateway_status (no backend calls), requires canonical issuer and exact /mcp resource path, adds sample env and standalone systemd template, staging/rollback runbook, and actual loopback subprocess smoke test. CI pending. No host changes or installation; owner approval, live port/tunnel audit, actual provider, hard wall-clock deadline, public TLS and Gemini test remain pending.

M2.6c PASS: CI 52406711072 at d901770. M2.6d: MCP-SSH catalog succeeded, gateway workspace absent; inspection DENIED. Host checks remain pending owner-side; no unrelated workspace used. Added read-only preflight and sanitized tunnel/revision checklist, plus 8s verifier JWKS wait deadline (fail closed, retain worker slot until completion) and timeout test. CI pending. This is not a hard network thread deadline; public TLS remains blocked until transport, provider and runtime acceptance. No deployment, provisioning or upstream changes.
