# Native Go authorization server
Owner-approved 2026-12-28. Separate from existing Python resource server. A0 is non-serving and fails closed. No production deployment.

Contract: exact HTTPS issuer and /mcp resource audience; RS256 RFC9068 access token with typ at+jwt, iss/aud/sub/client_id/exp/scope, gateway.read initially; S256 PKCE; exact redirect matching; one-time authorization code; refresh rotation and revocation; explicit operator consent; persistent bbolt storage; no token passthrough to backend servers. Use established Fosite and crypto libraries, pin versions when integrated. Manual client registration first, DCR only if required. No secrets or production data in CI.

Roadmap: A0 config/build, A1 storage, A2 keys/JWKS, A3 discovery, A4 client registry, A5 login/consent, A6 code/PKCE, A7 token/refresh, A8 revocation/rotation, A9 security and benchmark, A10 Python integration, A11 Gemini pilot. Target idle RSS under 100 MB, no Docker or extra PostgreSQL. All targets unmeasured.
