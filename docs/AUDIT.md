# Preliminary audit 2026-12-28
All four repositories accessible, public, main. Prior keyword searches returned no matches; absence not established.
- SSH ARCHITECTURE.md blob ec59a7c318865adb90623c1bc1864652c64bb59c: separated transport/router, genuine human elicitation consent.
- Memory PROJECT_STATE.md blob 479cb67ac23487bc429a077e31fc726452554e6a: historical Streamable HTTP tunnel initialization; HTTP/stdio tests and agent/project/role binding. Gmail OAuth is not MCP OAuth evidence.
- Backtest docs/OPERATIONS.md blob ed35a57dd95111e60d898fa9b26af67ff57b0c01: separate API, worker and tunnel. Wire protocol and OAuth unverified.
Exact source entrypoints, deployed revisions and sanitized tunnel metadata pending. No fresh runtime probe. Blob hashes are not commit SHAs.

## Source audit
Git tree IDs (not commit IDs): SSH 931d7d33631633b0090ae6c4542203647907a6e6; Backtest f2fd0f9d29f04816da2232cddc0d34e121daff6e; Memory 58559a53a0ef5475b7b903e794e6f3a899f2d166. SSH mcp_ssh/__main__.py blob 018b82a3065b2f228369d1db7a4f0604dccb43bf uses STDIO; service.py describes trusted single principal. Backtest src/mcp_backtest/server.py blob a3156901ec9bf35e94475fe4ed9ffd71160c71c5 uses FastMCP streamable-http. Memory remote_server.py blob 38bc8aa950667589d17cff352c2fc73a640f6564 wraps streamable_http_app with bearer middleware; extensions/auth.py blob ac1b97b8be28486e841033694c441e243205fb8c uses internal credentials, not demonstrated OAuth. Public tunnel OAuth and protocol negotiation remain unverified. Workspace catalog responded; Memory and Backtest registered, SSH and Gateway absent. Prior inspect calls returned CONTEXT_UNAVAILABLE. No provisioning or deployment changes.

## M0.8 correction and pinned revisions
Branch API confirms the three previously labelled tree IDs are actually commit IDs: SSH 931d7d33631633b0090ae6c4542203647907a6e6 (tree 48593bc1810170b65fe8e5c5eaddcc21b71e6920), Backtest f2fd0f9d29f04816da2232cddc0d34e121daff6e (tree 2ebaee19ddb4229394f427b2aaaf6649b0004e7d), Memory 58559a53a0ef5475b7b903e794e6f3a899f2d166 (tree 0ffa83bb73c37df95f9c4ee117992ff90b516652). These are repository heads, not verified deployed revisions. Runtime tunnel configuration is outside the available workspace inspection boundary; owner-side sanitized evidence required. Do not inspect secrets or restart services.
