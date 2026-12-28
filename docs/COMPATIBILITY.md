# Compatibility baseline
Candidate target MCP 2025-11-25, HTTPS Streamable HTTP, JSON or SSE responses, optional GET stream or 405, initialization and negotiated protocol headers. OAuth discovery RFC9728 and RFC8414/OIDC, PKCE and resource audience. Manual client registration preferred if supported. Verify Google-specific requirements against official documentation and actual Gemini handshake before acceptance.

References: https://developers.google.com/connected-apps/mcp/server-optimization ; https://modelcontextprotocol.io/specification/2025-11-25/basic/transports ; https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization .

## Official verification 2026-12-28
Google integration standards directly retrieved: protocol ceiling 2025-11-25; Streamable HTTP from 2025-03-26; legacy SSE excluded; POST JSON/SSE and optional GET 405 supported. Stable schema snapshots, versioned endpoints, granular tools and safety annotations matter. Complex SSH action unions are a compatibility risk, not a demonstrated failure. MCP authorization spec directly retrieved: OAuth 2.1, RFC9728 resource metadata, RFC8414/OIDC discovery, preregistration supported, DCR optional, audience binding. Actual Gemini custom-app behavior and tunnel capability remain untested.
