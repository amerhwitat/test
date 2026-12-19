# Cross-Platform Production Acceptance Test Matrix
Date: 2026-12-12
Purpose: reusable test plans and evidence rules for ChimeraIIOS, OctavianOS, LinuxKoronos and VoiceConnect-P2P.

## Evidence record required for every test
- Repository, branch, commit SHA, build workflow/run ID, toolchain and dependency versions.
- Target hardware/VM, firmware, OS version, configuration and network topology.
- Exact test command/procedure, expected result, observed result, exit code and timestamps.
- Artifact SHA-256, sanitized logs, screenshots/video where useful, failure/rollback evidence.
- Explicit classification: unit, integration, hosted-runtime, VM smoke, physical-device, external-network, or production acceptance.

## Required suites
1. Native boot: six declared BIOS/UEFI targets; native boot chain and init; no hosted runtime substitution.
2. Kernel/runtime: scheduler, process lifecycle, VFS, file descriptors, storage persistence and fault recovery.
3. Graphics: software fallback, hardware acceleration, display mode changes, input, window lifecycle and desktop profiles.
4. Devices: NIC, display, audio, storage, USB/input, interrupts and DMA safety on declared hardware.
5. Localization: Arabic shaping, BiDi, mixed scripts, cursor/selection and font fallback across apps.
6. Commands/toolchains: executable provider tests, binary provenance, C/C++/Java/Perl/Python/.NET compile-link-run tests.
7. Installer/recovery: disposable media, preservation, destructive confirmation, interrupted transaction, rollback and recovery.
8. Mobile: physical-device install, upgrade, backup, restore and recovery under authorized OEM/developer procedures.
9. VoiceConnect: two external devices, authenticated discovery, approval, direct ICE, TURN-only, bidirectional media/data, reconnect.
10. Website: deployed URL, runtime health, real native-session snapshots and no placeholder/no-session claims.

## W2K-ASM corpus handling
Treat DIB dithering, VGA bank switching, VDM emulation and 32-to-16-bit thunking as separate compatibility targets. Do not conflate historical references with a buildable kernel tree. Each target requires its own ABI, threat model, fixtures and isolated prototype.

## Linux v7.2.2 provenance
The requested upstream tag remains unverified. Do not silently substitute another tag. Record the exact upstream repository, queried refs, lookup timestamp and resolution before pinning a dependency.

## Release gate
A passing source test, browser preview, artifact upload, hosted adapter or single VM boot cannot be promoted to physical/native production acceptance. Mark skipped tests as skipped, not passed.
