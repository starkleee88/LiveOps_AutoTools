#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")"

if [[ "$(uname -s)" != "Darwin" ]]; then
    echo "[ERROR] Run this build script on macOS."
    exit 1
fi

PYTHON="${PYTHON:-python3}"

if ! command -v "$PYTHON" >/dev/null 2>&1; then
    echo "[ERROR] Python 3 was not found. Set PYTHON to its executable path."
    exit 1
fi

if ! "$PYTHON" -c "import tkinter" >/dev/null 2>&1; then
    echo "[ERROR] This Python installation does not include Tkinter."
    echo "Install Python with Tcl/Tk support, then run this script again."
    exit 1
fi

if ! "$PYTHON" -m PyInstaller --version >/dev/null 2>&1; then
    echo "[ERROR] PyInstaller is not installed for $PYTHON."
    echo "Install it with: $PYTHON -m pip install pyinstaller"
    exit 1
fi

"$PYTHON" -m PyInstaller \
    --clean \
    --noconfirm \
    --windowed \
    --name "LiveOps_AutoTool" \
    main.py

ditto -c -k --sequesterRsrc --keepParent \
    "dist/LiveOps_AutoTool.app" \
    "dist/LiveOps_AutoTool-macOS.zip"

echo "[OK] App: dist/LiveOps_AutoTool.app"
echo "[OK] Shareable archive: dist/LiveOps_AutoTool-macOS.zip"
