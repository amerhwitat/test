# Agile backlog — VoiceConnect browser/Electron implementation

This repository owns the browser/Electron camera and microphone client, UI integration and signaling deployment automation. The native C++ implementation remains in `amerhwitat/VoiceConnect-P2P`.

## Sprint 0 — reproducible client build (P0)
- Pin Electron/Node dependencies and lockfiles.
- Build browser and desktop targets independently.
- Add permission-denial, device-disconnect and no-camera tests.
- Record package checksums and exact source SHA.

## Sprint 1 — authenticated signaling (P0)
- HTTPS/WSS signaling with authenticated user sessions, short-lived peer tokens, replay protection and rate limits.
- Explicit pairing/acceptance and revocation; no implicit trust from directory lookup.
- Candidate and SDP exchange must be bounded, validated and credential-redacted.

## Sprint 2 — real WebRTC media and ICE (P0)
- Distinguish gathering completion from connected state.
- Validate direct host, server-reflexive and authenticated TURN-relay paths.
- Add relay-only and UDP-blocked tests; test independent NATs and network changes.
- Ensure camera/microphone tracks stop on hangup, permission revocation and application shutdown.

## Sprint 3 — shared peer directory (P1)
- Consent-based, authenticated peer records; no public-IP-range scanning or open-proxy harvesting.
- Node map reports configured/consented peers separately from online/reachable peers.
- Peer data export/import is versioned and revocable.

## Sprint 4 — cross-platform packaging (P0)
- Windows, Linux and macOS builds; Android/iOS wrappers only when native packaging and device tests pass.
- Smoke-test install, permissions, device selection, call setup, disconnect and clean uninstall.
- External two-device tests and TURN-only tests are release gates.

## Cross-repository contract
- Native C++ core: `amerhwitat/VoiceConnect-P2P`.
- OS launchers: ChimeraIIOS, OctavianOS and LinuxKoronos.
- WorkflowStudio identity/replication protocol: `amerhwitat/general`; its current signature check is metadata-only until a crypto adapter verifies signatures.
