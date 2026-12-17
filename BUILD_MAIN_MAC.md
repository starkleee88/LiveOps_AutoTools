# Build Main for macOS

PyInstaller does not cross-compile Windows builds into macOS applications. Run
these steps on a Mac; build on the architecture you intend to support (Apple
Silicon or Intel).

## Prepare the Mac

1. Copy or clone the project source to the Mac. Do not copy the Windows
   `.venv`, `build`, or `dist` folders.
2. Install Python 3 with Tcl/Tk support. Confirm `python3 -c "import tkinter"`
   succeeds.
3. From Terminal, open the project folder and run:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install --upgrade pip pyinstaller
   ```

## Build and distribute

Run the build script:

```bash
chmod +x build_main_mac.sh
./build_main_mac.sh
```

The script creates `dist/LiveOps_AutoTool.app` and packages it as
`dist/LiveOps_AutoTool-macOS.zip`. Send the ZIP to the Mac user. They should
unzip it, move the app to Applications, then launch it.

The app reads and writes CSV files in the folder the user selects in the UI;
those project data files are not bundled. Saved tool settings go in
`~/Library/Application Support/LiveOps AutoTool/liveops_config.json` on macOS.

Test the app on a Mac before distributing it. The build is for the architecture
of the Python interpreter used to create it. For distribution outside a trusted
internal team, sign and notarize the app with an Apple Developer ID to reduce
Gatekeeper warnings.
