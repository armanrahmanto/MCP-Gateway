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


## M2.7b — Owner VPS test results
Owner supplied terminal evidence for exact source commit df19e82f44b65f7015e08c986c0acead85f3ad0e, Python 3.14.4, x86_64 Linux, isolated temporary venv. All requirements installed from wheels successfully; no package compilation shown.
- test_pilot_runtime.PilotRuntimeTest.test_loopback_startup: PASS (1 test, 1.812 s).
- test_tls_jwks.TLSJWKSTest.test_real_https_jwks_and_mcp_boundary: PASS (1 test, 1.233 s), with TLS fixture, slow stream, three rejected authorization requests (401), successful initialize/list/call (200), session manager shutdown.
- Nonfatal IncompleteFieldDefinitionWarning from pydantic-settings 2.16.4 concerning SDK lifespan annotation. No failure in these tests; root cause/impact on other settings or future versions not established. Do not suppress or patch upstream based on this evidence.
- Restored 3.12 GitHub CI also PASS: 52410969867 at f4dd24a.

Record installed package versions from owner pip output in deploy/constraints-vps-py314.txt for reproducible isolated target staging. Use wheel-only install with requirements plus constraints; no hashes or dependency security audit claimed. Verify future installation and test on the same host. Do not reuse this venv for an existing service.

Target runtime smoke acceptance PASS; not a full VPS test suite, public TLS or Gemini test. Next: owner obtains dedicated Auth0 root issuer URL, runs read-only issuer preflight in the existing temporary test venv, and selects a separate new tunnel endpoint. No production installation, external issuer setup, existing service/tunnel change or upstream access. M0 live tunnel and deployed revision evidence still open.
