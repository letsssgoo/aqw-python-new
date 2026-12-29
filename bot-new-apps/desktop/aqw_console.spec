from pathlib import Path

repo = Path(SPECPATH).parents[1]
app_dir = repo / "bot-new-apps"
datas = [
    (str(app_dir / "ui"), "ui"),
    (str(app_dir / "server"), "server"),
]
for folder in ["core", "model", "bot", "commands", "abstracts", "handlers", "templates"]:
    path = repo / folder
    if path.is_dir():
        datas.append((str(path), folder))
for filename in ["basic_enhancement.jsonl", "forge_enhancement.jsonl"]:
    path = repo / filename
    if path.exists():
        datas.append((str(path), "."))

a = Analysis(
    [str(app_dir / "run.py")],
    pathex=[str(app_dir / "server"), str(app_dir)],
    binaries=[],
    datas=datas,
    hiddenimports=["api", "config_store", "scripts", "logs", "resources", "tabs", "requests", "colorama"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["PIL", "bottle", "tkinter", "matplotlib", "numpy", "PyQt5", "PySide6"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="AQW-Bot-Console",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(repo / "app.ico") if (repo / "app.ico").exists() else None,
)
