# Architecture
Existing SSH, Memory and Backtest remain authoritative. Inspect current transport and tunnel before choosing an isolated HTTPS Streamable HTTP adapter. Preserve backend principal and project/workspace authorization. Never blindly pass external tokens downstream. Keep Gemini pilot separate from current ChatGPT traffic. Language, OAuth product and topology remain undecided.

## Owner decision 2026-12-28
Build an independent intermediary first, without modifying existing MCP servers or deployments. Use a separate HTTPS endpoint for Gemini; retain existing ChatGPT tunnels. Gateway adapts SSH STDIO through an isolated authorized connection and proxies native Streamable HTTP for Memory/Backtest only after verifying backend access and identity mapping. Start with synthetic backends; no production credentials or routing until separately validated. OAuth terminates at gateway; backend credentials remain separately scoped. No shared privileged identity. Existing tunnel capabilities remain an open integration question, not a blocker to synthetic M1.

## Migration policy (owner decision, 2026-12-28)
Gemini-first isolated gateway. Existing ChatGPT tunnels and all upstream services remain unchanged. Only after demonstrated Gemini stability, security and regression acceptance may a separately owner-approved ChatGPT migration to the same gateway begin. Parallel operation and duplicated integration effort are acceptable; existing project safety takes precedence. Preserve direct routes for rollback. No automatic cutover.
