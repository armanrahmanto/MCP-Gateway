# Go OAuth candidate audit

Reviewed xnyzer/mcp-oauth-gateway tag v0.6.1, tree endpoint SHA 246c2d3377cc7029b32239101cb40123ca0e5e09. Sources: README.md, pkg/idp/token.go, pkg/proxy/proxy.go, docs/MCP-CONFORMANCE.md, .github/workflows/ci.yml.

Positive: embedded bbolt, optional SQLite, explicit forwarding of validated Authorization, path allowlist, issuer/audience and expiry validation, token activity check with fail-closed storage errors when configured. Token endpoint delegates to Fosite and validates resource.

BLOCKED for direct integration: proxy pins issuer and audience to base EXTERNAL_URL (no path); protected resource metadata advertises base URL and empty scopes. Conformance explicitly says scope-less by design. Python requires exact /mcp audience and gateway.read. Actual JWT typ and client_id profile still unverified. Do not relax verifier or enable production forwarding. Need assess narrow upstream patch versus alternative provider (Signet/ToolHive), preserving owner-approved Go/Python architecture. No benchmark or runtime test performed. No upstream modifications.
