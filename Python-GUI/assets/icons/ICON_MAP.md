# Chimera Python-GUI icon map

The application identity uses the stored `app.png` artwork. `main.py` explicitly selects the generated `chimera.png` as the desktop/window/taskbar icon; `tools/generate_assets.py` derives `chimera.png`, `chimera.ico`, and `chimera.icns` from the stored artwork. It also generates a consistent, transparent-background icon family for UI actions.

| Icon | Intended use |
|---|---|
| `brain.png` | Smart Model / CNN-GRU training |
| `wallet.png` | Wallet Explorer and payment request |
| `search.png` | Public address and knowledge search |
| `database.png` | Knowledge Base / saved research |
| `folder.png` | Import corpus / browse files |
| `save.png` | Save or copy/export actions |
| `send.png` | External wallet handoff |
| `network.png` | Repository and network actions |
| `code.png` | Source and developer utilities |
| `science.png` | Research and model tools |
| `security.png` | CSV audit / security checks |
| `terminal.png` | Source collection |
| `chart.png` | Metrics and reporting |
| `refresh.png` | Refresh / retrain |
| `address.png` | Address-related tools |
| `settings.png` | Configuration |

The ChatGPT Library search surfaced the **Dual OS Application Launcher Icon Sheet** and **VoiceConnect P2P App Showcase**. The launcher sheet contains distinct rounded-square app glyphs; seven relevant glyphs are stored in `library_icon_atlas.b64` and expanded by `tools/generate_assets.py` into `library-*.png` assets. The VoiceConnect showcase is a composite mockup and is not used as an icon source.

## Contextual button assignment

`gui.py` applies generated icons to unbranded buttons by action label after the full interface is built. Collection, audit, browser/search, import/browse, repository/network, monitoring/reporting, and settings actions use matching icons extracted from the Library sheet. Smart Model, wallet, save/export, database, refresh/retrain, address/location and send actions use the dedicated generated glyphs. The `main.py` launcher explicitly binds the app window/taskbar identity to the Chimera application icon. Existing buttons with explicitly assigned images keep their original artwork.

The ChatGPT Library search also located the **Dual OS Application Launcher Icon Sheet** and **VoiceConnect P2P App Showcase**. Those are composite reference boards, not clean individual icon assets, so the Python GUI uses its dedicated transparent icon family instead of cropping unrelated UI artwork.
