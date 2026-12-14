# Repository GUI and artifact audit

Inventory date: 2026-12-14. This is a first-pass source-tree audit of the 17 repositories in the connected account. "GUI found" means a GUI entry point exists in the repository tree; it does not certify that every button works or that the app is packaged and tested on every OS.

| Repository | GUI surfaces found | Python inventory | Packaging/build status in this pass | Remaining GUI/artifact work |
| --- | --- | ---: | --- | --- |
| VoiceConnect-P2P | Native GLFW desktop; Electron/WebRTC desktop; native Android and iOS shells | 0 | Native desktop, Electron, Android APK and unsigned iOS IPA workflows triggered; queued at last check | Electron media controls and screen sharing being extended; mobile native camera/video/screen-share/filter parity remains incomplete; signing and physical-device tests required |
| test | Python-GUI source catalog and crypto wallet source GUI; new Program Workbench | 43 | New PyInstaller matrix for Windows/macOS/Linux triggered; queued | Build outputs and collected source archive await CI; per-app dependency-complete executables remain a separate task |
| general | SEO Tool GUI; email extractor UI; email-list/crawler tools | 71 | No new package run in this pass | Audit every GUI entry point, fix stale controls, add per-app installers |
| PDFreaderPY | PDF Reader GUI | 7 | No new package run in this pass | Build and test platform executables; inspect OCR/PDF native dependencies |
| keygen | No Python files detected | 0 | No new build run | Audit non-Python entry points and decide whether a GUI is appropriate; do not expose unsafe key-recovery operations |
| bruteforce | Crypto research GUI plus CLI candidates | 4 | Sources catalogued in Python-GUI | Educational GUI may be reviewed; brute-force/private-key recovery entry points are blocked from the launcher |
| eth-key-check | Crypto GUI and related utilities | 20 | Sources catalogued in Python-GUI | Security review required; key-check/recovery execution is blocked from the launcher |
| BizX | Python desktop GUI and game launcher | 50 | No new package run in this pass | Build platform-native executables and verify all controls |
| BizXtreme | Python desktop GUI and game launcher | 36 | No new package run in this pass | Build platform-native executables and verify all controls |
| ChimeraIIOS | Aurora desktop, ISO Tool and installer/utility GUIs | 405 | Existing target-specific Live/Installer/Recovery ISO smoke candidates previously verified; new workflow state separate | Full installer, recovery, compositor and production acceptance gates remain |
| OctavianOS | Aurora desktop and vendored ISO Tool GUI | 417 | Existing native ISO candidate previously built and QEMU kernel-ready smoke-tested | Native PID1, installer/recovery and graphical-session acceptance remain |
| LinuxKoronos | Hosted runtime and command-catalog tools; no dedicated standalone GUI app found in this scan | 5 | Existing hosted runtime package and ISO candidate previously built | A runtime control GUI may be added after service-control APIs and safe host operations are defined |
| nlp | Search GUI, Thamudic desktop, crypto/BTC GUIs and ISO Tool | 232 | Cross-language CI repairs are tracked separately | Package GUI apps individually; resolve each app's dependency/runtime matrix |
| CPU4096 | No Python files detected; native C++ project | 0 | No new build run in this pass | Audit native C++ desktop/simulator UI and create platform artifact matrix |
| CPU4096Simulator | No Python files detected; native simulator project | 0 | No new build run in this pass | Audit native simulator UI, interaction controls and packaging |
| VanG | Private repository; no Python files detected in the account inventory | 0 | Excluded from anonymous CI source collection | Local authenticated collection is supported; audit private GUI/build surfaces separately |
| amerhwitat.github.io | Web application and Python app hub | 29 | No new package run in this pass | Web UI deployment and standalone Python packaging are separate from the desktop hub |

## Python source scan totals

- 17 repositories scanned.
- 1,319 Python source files.
- 43 dependency/build metadata files.
- These are file counts, not executable counts. The AST scanner produces a separate candidate entry-point manifest and records parse errors.
- The private VanG repository has zero Python files in the account inventory and is excluded from anonymous CI collection.
- Python-GUI packages a unified desktop workbench and source archive. It does not claim that every discovered script has already been ported, dependency-bundled, and released as an independent executable.

## Existing OS build candidates from earlier work

- ChimeraIIOS: target-specific Live/Installer/Recovery ISO smoke artifacts.
- OctavianOS: native ISO candidate with QEMU kernel-ready evidence.
- LinuxKoronos: hosted runtime package and Debian Live candidate.
- These are prior verified candidates, not newly rebuilt production releases from the current Python-GUI/VoiceConnect changes.

## Current workflow links

- [VoiceConnect native mobile builds](https://github.com/amerhwitat/VoiceConnect-P2P/actions/runs/49382002290)
- [VoiceConnect native core build](https://github.com/amerhwitat/VoiceConnect-P2P/actions/runs/49382002286)
- [VoiceConnect signed mobile release workflow](https://github.com/amerhwitat/VoiceConnect-P2P/actions/runs/49382002249)
- [Python-GUI PyInstaller matrix](https://github.com/amerhwitat/test/actions/runs/49381651411)
