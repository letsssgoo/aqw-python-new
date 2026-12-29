import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP_DIR = HERE.parent
REPO = APP_DIR.parent


def copy_tree_clean(src, dst):
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".aqw_meta.json"))


def stage():
    python_dir = HERE / "app" / "src" / "main" / "python"
    assets_dir = HERE / "app" / "src" / "main" / "assets"
    python_dir.mkdir(parents=True, exist_ok=True)
    for entry in python_dir.iterdir():
        if entry.is_file() and entry.suffix == ".py" and entry.name not in ("android_bridge.py", "native_bridge.py"):
            entry.unlink()
    for name in ["api.py", "config_store.py", "logs.py", "resources.py", "scripts.py", "tabs.py"]:
        shutil.copy2(APP_DIR / "server" / name, python_dir / name)
    for folder in ["core", "model", "bot", "commands", "abstracts", "handlers", "templates"]:
        src = REPO / folder
        if src.is_dir():
            copy_tree_clean(src, python_dir / folder)
    for filename in ["basic_enhancement.jsonl", "forge_enhancement.jsonl"]:
        src = REPO / filename
        if src.exists():
            shutil.copy2(src, python_dir / filename)
    copy_tree_clean(APP_DIR / "ui", assets_dir / "ui")
    copy_tree_clean(REPO / "bot", assets_dir / "scripts" / "bot")
    print("Android Python, scripts, and UI assets staged.")


if __name__ == "__main__":
    stage()
