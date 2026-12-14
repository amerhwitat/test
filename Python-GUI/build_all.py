"""Build, test, optionally train, and package Chimera Python-GUI on a native OS."""
from pathlib import Path
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
ACTIVE_MODULES = (
    "main.py", "gui.py", "core.py", "bulk_audit.py", "imported_tools.py",
    "training.py", "smart_model.py", "train_smart_model.py", "io_workbench.py",
    "learning_hub.py", "wallet_explorer.py", "wallet_dataset.py",
    "wallet_recovery.py", "ui_enhancements.py", "build_all.py",
    "tools/generate_assets.py",
)


def run(args):
    print("+", " ".join(map(str, args)), flush=True)
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", action="store_true")
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--samples-per-class", type=int, default=1024)
    parser.add_argument("--no-exe", action="store_true")
    parser.add_argument("--skip-tests", action="store_true")
    parser.add_argument("--platform", choices=("auto", "windows", "linux", "macos"), default="auto")
    args = parser.parse_args()

    target = args.platform if args.platform != "auto" else (
        "windows" if os.name == "nt" else "macos" if sys.platform == "darwin" else "linux"
    )
    if target == "windows" and os.name != "nt":
        parser.error("Build Windows executables on a native Windows runner.")
    if target == "macos" and sys.platform != "darwin":
        parser.error("Build macOS apps on a native macOS runner.")

    missing = [name for name in ACTIVE_MODULES if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit("Required application modules are missing: " + ", ".join(missing))

    run([sys.executable, "tools/generate_assets.py"])
    run([sys.executable, "-m", "py_compile", *ACTIVE_MODULES])
    if not args.skip_tests:
        run([sys.executable, "-m", "pytest", "-q", "tests"])
    if args.train:
        run([
            sys.executable, "train_smart_model.py", "--epochs", str(args.epochs),
            "--samples-per-class", str(args.samples_per_class),
        ])
    if args.no_exe:
        print("Checks/training complete; executable build skipped.")
        return 0

    icon_name = "chimera.ico" if target == "windows" else "chimera.icns" if target == "macos" else "chimera.png"
    icon = ROOT / "assets" / "icons" / icon_name
    if not icon.is_file():
        raise SystemExit(f"Application icon was not generated: {icon}")

    separator = ";" if os.name == "nt" else ":"
    command = [
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
        "--onefile", "--windowed", "--name", "ChimeraPythonGUI",
        "--icon", str(icon),
    ]

    # Bundle the runtime data consumed through gui.RESOURCE and the learning hub.
    for source in ("assets", "data", "models", "knowledge", "knowledge_base", "legacy_sources"):
        if (ROOT / source).exists():
            command += ["--add-data", f"{ROOT / source}{separator}{source}"]
    for source in ("sources.json", "crypto_wallet_sources.json"):
        if (ROOT / source).is_file():
            command += ["--add-data", f"{ROOT / source}{separator}."]

    # Keep lazily imported feature modules discoverable in frozen one-file builds.
    for module in (
        "gui", "core", "bulk_audit", "imported_tools", "training", "smart_model",
        "train_smart_model", "io_workbench", "learning_hub", "wallet_explorer",
        "wallet_dataset", "wallet_recovery", "ui_enhancements",
    ):
        command += ["--hidden-import", module]
    command += [
        "--collect-all", "torch", "--collect-all", "coincurve",
        "--collect-all", "PIL", "--collect-all", "sklearn", "main.py",
    ]
    run(command)

    executable = ROOT / "dist" / ("ChimeraPythonGUI.exe" if target == "windows" else "ChimeraPythonGUI")
    if not executable.is_file() or executable.stat().st_size == 0:
        raise SystemExit("PyInstaller did not produce a non-empty expected executable.")

    release = ROOT / "dist" / "release"
    if release.exists():
        shutil.rmtree(release)
    release.mkdir(parents=True)
    shutil.copy2(executable, release / executable.name)
    for name in ("README.md", "TRAINING_UPDATE_REPORT.md", "BUILD_STATUS.txt"):
        if (ROOT / name).is_file():
            shutil.copy2(ROOT / name, release / name)
    for folder in ("knowledge", "knowledge_base", "models", "legacy_sources"):
        if (ROOT / folder).is_dir():
            shutil.copytree(
                ROOT / folder, release / folder, dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"),
            )

    checksum_lines = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(release).as_posix()}"
        for path in sorted(release.rglob("*")) if path.is_file()
    ]
    (release / "SHA256SUMS.txt").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")
    archive = ROOT / "dist" / f"ChimeraPythonGUI-{target.title()}-Release.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as bundle:
        for path in sorted(release.rglob("*")):
            if path.is_file():
                bundle.write(path, path.relative_to(release).as_posix())

    print("EXECUTABLE", executable)
    print("RELEASE", archive)
    print("SHA256", hashlib.sha256(archive.read_bytes()).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
