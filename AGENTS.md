# Agent rules
Use Instant unless owner authorizes otherwise. Work incrementally; preserve upstream code, deployment, tunnels, schemas and authorization. M0 is read-only upstream. Publish only sanitized evidence. Record exact revisions, decisions, limitations and next action in PROJECT_STATE.md. Prefer reuse; no overengineering, live trading, privilege expansion or production cutover. Runtime changes require review and tests; deployment requires owner approval.

## Migration policy (owner decision, 2026-12-28)
Gemini-first isolated gateway. Existing ChatGPT tunnels and all upstream services remain unchanged. Only after demonstrated Gemini stability, security and regression acceptance may a separately owner-approved ChatGPT migration to the same gateway begin. Parallel operation and duplicated integration effort are acceptable; existing project safety takes precedence. Preserve direct routes for rollback. No automatic cutover.
