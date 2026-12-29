# Session handoff — 2026-12-29
Goal: Gemini-first isolated gateway, WANUSADA first, target zero additional recurring cost. Preserve all existing ChatGPT tunnels and upstream services. No deployment or cutover authorized here.

## Verified repository checkpoint
M1 synthetic transport accepted at 942548caefd97e187f8df4c7e19c1793d24839c8. Active M2 branch m2/oauth-resource-server at 814312b5046763a25cd47ea9cac7f912bdef42bf; CI 52413886943 success. Main 574faf8c2a7769c2661670dd6878f82ef8cb81fc; other OAuth branch m2/oauth-resource at fe3e60d10a06605ebc229d0017d238d7bdc0f665. No open PR at review. Compare ancestry and diffs before reconciliation; do not delete or merge blindly.
VPS preflight: port 8872 free, Python 3.14.4 wheel install and two runtime/TLS smoke tests passed, ~1128 MiB available at measurement. Auth0 discovery/JWKS passed, actual OAuth grant and Gemini handshake not tested. No pilot deployment. M0 runtime inventory remains open.
Keep Python SDK, verifier, async JWKS and tests. Authenticated pilot exposes only gateway_status. JWT verifier expects RS256, at+jwt, issuer/audience/expiry/subject/client_id/scope and owner/client pins in JWKS mode. Alternative issuer must prove compatibility. HTTP redirect/proxy and STDIO inherited environment/cancellation/concurrency need hardening before real routing.

## HTTPS alternatives — documentation screening only
- Tailscale Funnel: first candidate, stable ts.net hostname, automatic TLS, free tier, beta and bandwidth limits; inspect network coexistence with existing VPNs first. https://tailscale.com/docs/features/tailscale-funnel
- Zrok: second candidate, reserved share and hosted free tier; verify current quota, account verification/interstitial and streaming support. https://zrok.io/pricing/
- Direct public IP HTTPS: third candidate; Let's Encrypt short-lived IP certificates, automated renewal required; literal IP acceptance by Gemini unverified. https://letsencrypt.org/
- ngrok Free: fallback, stable assigned domain but request/transfer quotas and browser interstitial. https://ngrok.com/docs/pricing-limits/free-plan-limits
- Cloudflare Named Tunnel: fallback if suitable domain available. Quick Tunnel: temporary URL and no SSE, not permanent. https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/
- Pangolin: unnecessary extra complexity for current VPS. localhost.run and Pinggy free: unstable URL/session limitations. OpenAI tunnel: preserve existing, not assumed usable by Gemini.
All pricing/features are provisional documentation findings, not measured or guaranteed. No tunnel installed or tested. Tunnel solves HTTPS, not OAuth.

## Next session
1. Reconcile branches read-only first, preserve tested baseline and CI.
2. Recheck current official terms and requirements for Tailscale Funnel; inspect VPS network/ports/resources without changing existing VPN or tunnel. Test only isolated authenticated synthetic pilot, with owner approval before installation/public exposure. If unsuitable, evaluate Zrok, then direct IP TLS, one at a time.
3. Prove stable HTTPS, protected resource metadata, Authorization forwarding, unauthenticated rejection, OAuth code/PKCE/refresh and Gemini initialize/list/call. Use existing Auth0 free candidate if required features are free; evaluate self-hosted Authelia separately for token compatibility and resource use. No custom OAuth implementation, paid subscription or purchased domain without owner decision.
4. Only after end-to-end synthetic acceptance proceed to scoped backend authorization and WANUSADA read-only SSH pilot; then Memory/Backtest. No production mutations or ChatGPT migration without separate approval.
Proposed M2.8–M2.11 sequence: reconciliation, HTTPS, issuer evaluation, Gemini end-to-end. Keep existing roadmap milestone identifiers until formally reconciled. Avoid further premature hardening before connectivity proof.
