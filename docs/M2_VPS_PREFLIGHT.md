# M2.7a — VPS preflight evidence and Python compatibility

Owner supplied read-only host results on 2026-12-29. Sanitized findings:
- Pilot TCP port 8872 was free at time of check; recheck immediately before use.
- Python 3.14.4 and venv module present; repository CI previously verified 3.12 only.
- Approximately 1.1 GiB available RAM at time of check, not a reserved allocation.
- Independent pilot directory, config, user and systemd unit not present.
- Tunnel runtime found on PATH; independent route capacity and deployed upstream revisions not confirmed.

M2.6f CI 52410318555 passed at df19e82. Use separate CI jobs for 3.12 and exact VPS 3.14.4, install only prebuilt wheels to avoid expensive source builds. CI does not establish availability of matching wheels on the target host architecture or memory under production load.

Next:
1. Verify both CI jobs. If 3.14.4 or wheel-only compatibility fails, do not modify host Python or existing virtual environments; inspect failure and choose a compatible isolated runtime.
2. Owner creates/selects a dedicated free Auth0 tenant, supplies only public root issuer URL (no client secret or token). Use issuer_preflight.py before API/client registration. Obtain new tunnel capacity/route evidence without changing existing tunnels; deployed revisions still unverified.
3. After explicit owner approval, stage reviewed gateway revision in separate directory and own venv, use wheel-only install, test locally. Do not start public service until owner-approved config and runtime review.
4. Public TLS route and Gemini OAuth user consent remain separate approval/acceptance gates. No existing backend calls or ChatGPT migration.

No host installation or mutation performed by assistant. No actual tenant configured. M0 runtime audit remains open.

Initial matrix workflow run 52410704253 failed with zero jobs returned; no Python test result inferred. Replaced matrix with explicit jobs.

Explicit-job CI 52410835419 also failed before jobs were reported. Restored original known-good 3.12 workflow; target-runtime compatibility must be demonstrated with a separate temporary VPS venv and wheel-only install, plus test_pilot_runtime and test_tls_jwks (ephemeral loopback listeners, not the fixed-port M1 fixtures). No existing service or interpreter change.
