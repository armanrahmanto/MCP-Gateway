# M2.6d — Runtime readiness

Date: 2026-12-29. CI M2.6c 52406711072 passed at d901770.

## Verified and blocked
MCP-SSH catalog succeeded (registered TradingSystem, Forex EA Lab, Memory, Backtest, WANUSADA; no MCP-Gateway). Inspecting mcp-gateway returned DENIED. No command execution in a different workspace, no provisioning or authorization change. Actual VPS listener availability, installed Python, available capacity, existing tunnels and deployed revisions are unverified. M0 remains open.

## Owner-side read-only check
Use the reviewed deploy/preflight.sh from this branch on the VPS host terminal (not inside a workspace sandbox). Run `sh preflight.sh` or `sh preflight.sh 18872` for an alternative port. It reports only port availability, Python/venv, available memory, existence of the pilot's files/account/unit and tunnel runtime presence. It does not install, clone, create files, inspect secret contents, restart services or contact the network. Presence of the tunnel runtime alone does NOT establish capacity or compatibility. A FREE result is a point-in-time observation, not a port reservation. Recheck before any later start.

Separately verify from the owner tunnel control plane: possibility of a new independent tunnel route, support for HTTPS Streamable HTTP POST/GET/DELETE as applicable and metadata GET, no changes to existing routes, and rollback by removing the new route only. Identify deployed revisions of SSH/Memory/Backtest via their approved deployment records or local Git HEADs. Provide only sanitized facts, not tokens, API keys, full URLs of existing tunnels, PID command lines, database data or secret config. Do not publish private output to GitHub.

## Authentication deadline
Gateway now limits waiting for a JWKS worker to 8 seconds per verification request; timeout rejects the token and retains the worker slot until the actual job ends. This bounds request waiting, not the lifetime of the network thread: the configured five-second socket timeout is not a hard end-to-end transport deadline (DNS and slow progressive reads may linger). All 8 workers can become occupied until they finish. The gateway remains fail-closed, potentially unavailable in that case. Hard transport deadline and recovery must be addressed before public exposure. No public deployment or upstream changes.

## M2.6e — Async transport deadline
The blocking HTTPS thread has been replaced by HTTPX async streaming with an absolute five-second coroutine deadline covering connect/header/body; cancellation closes the response and releases the lookup lock. Retain 8s outer request deadline, 8 lookup slots, 60s cache and 5s refresh interval. Cache only successfully parsed usable RSA signing keys; expired keys never serve after a failed refresh. CI exercises real slow loopback TLS plus synthetic progressive streaming and recovery. This is a cooperative async I/O bound, not a guarantee against OS DNS resolver internals or a stalled event loop. Verify the actual issuer and operational behavior before exposure. Prior thread-lifetime limitation above describes M2.6d only.
