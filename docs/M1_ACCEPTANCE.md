# M1 acceptance — synthetic only

Baseline: 9ec94f2fc81b078deb9a21668bb8b48bb7c2ae9c; CI 52218113965 success.

Accepted: SDK Streamable HTTP initialization, discovery, structured tool results, unknown tool rejection, explicit synthetic routing, HTTP and STDIO client roundtrips, integrated forwarding to separate fixture processes.

Review: gateway binds loopback; exposed tools accept no arbitrary endpoint, command or workspace; response validation rejects unexpected synthetic results. No production authorization is implemented. HTTP adapter accepts loopback addresses generally and SDK redirect/proxy behavior is not yet hardened. STDIO env={} is not proof of zero inherited environment; subprocess lifecycle under cancellation and concurrent load not established. Fixed ports and per-call sessions are test choices, not production architecture. Memory and Backtest share one HTTP fixture. No Gemini handshake, OAuth, TLS, production routing or runtime tunnel acceptance.

Decision: accept synthetic M1 only. Keep branch isolated until review/merge; no deployment. M2 starts with OAuth resource-server validation using established SDK/library and external authorization server, not a custom credential issuer. Verify discovery, issuer, audience, expiry, scope, missing/invalid token rejection, and Gemini client registration before public exposure. Preserve existing ChatGPT routes.
