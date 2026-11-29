"""Build TimeFlow: TimeFlow.exe on Windows, TimeFlow.app + .pkg on macOS.

    python packaging/build.py

Сборка делается на той же ОС, для которой нужен результат: PyInstaller
не умеет собирать кросс-платформенно.

Переменные окружения (необязательно, для подписи на macOS):
    MACOS_CODESIGN_IDENTITY   "Developer ID Application: ..." - подпись .app
    MACOS_INSTALLER_IDENTITY  "Developer ID Installer: ..."   - подпись .pkg
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.version import APP_ID, APP_NAME, APP_VERSION  # noqa: E402

DIST = ROOT / "dist"
BUILD = ROOT / "build"
SPEC = ROOT / "packaging" / "TimeFlow.spec"
ICONS = ROOT / "resources" / "icons"
UI_SOURCE = ROOT / "ui" / "windows" / "main_window.ui"
UI_GENERATED = ROOT / "ui" / "windows" / "ui_main_window.py"


def run(command: list[str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def ensure_generated_files() -> None:
    if not UI_GENERATED.exists():
        run(["pyside6-uic", str(UI_SOURCE), "-o", str(UI_GENERATED)])
    if not (ICONS / "app.png").exists():
        run([sys.executable, str(ROOT / "packaging" / "make_icons.py")])


def build_pyinstaller() -> None:
    shutil.rmtree(DIST, ignore_errors=True)
    shutil.rmtree(BUILD, ignore_errors=True)
    run([
        sys.executable, "-m", "PyInstaller", str(SPEC),
        "--noconfirm", "--clean",
        "--distpath", str(DIST), "--workpath", str(BUILD),
    ])


def build_pkg() -> Path:
    app = DIST / f"{APP_NAME}.app"
    pkg = DIST / f"{APP_NAME}-{APP_VERSION}.pkg"

    command = [
        "pkgbuild",
        "--component", str(app),
        "--install-location", "/Applications",
        "--identifier", APP_ID,
        "--version", APP_VERSION,
    ]
    installer_identity = os.environ.get("MACOS_INSTALLER_IDENTITY")
    if installer_identity:
        command += ["--sign", installer_identity]
    run([*command, str(pkg)])
    return pkg


def main() -> int:
    if sys.platform not in ("win32", "darwin"):
        print("exe/pkg собираются только на Windows и macOS.", file=sys.stderr)
        return 1

    ensure_generated_files()
    build_pyinstaller()

    if sys.platform == "darwin":
        result = build_pkg()
    else:
        result = DIST / f"{APP_NAME}.exe"

    print(f"\nГотово: {result}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
