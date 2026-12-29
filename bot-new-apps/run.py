import argparse
import os
import socket
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path


def find_port(preferred):
    if preferred:
        return preferred
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _default_data_dir(here):
    if getattr(sys, "frozen", False):
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "AQW Bot Console"
        return base / "data"
    return here / "data"


def _engine_root(here):
    if (here / "core").is_dir():
        return here
    return here.parent


def _browser_candidates():
    if sys.platform.startswith("win"):
        roots = [os.environ.get("PROGRAMFILES(X86)", ""), os.environ.get("PROGRAMFILES", ""), os.environ.get("LOCALAPPDATA", "")]
        rels = [
            ("Microsoft", "Edge", "Application", "msedge.exe"),
            ("Google", "Chrome", "Application", "chrome.exe"),
        ]
        for root in roots:
            if not root:
                continue
            for rel in rels:
                candidate = Path(root).joinpath(*rel)
                if candidate.exists():
                    yield str(candidate)
    elif sys.platform == "darwin":
        for path in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"):
            if Path(path).exists():
                yield path
    else:
        for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
            for folder in os.environ.get("PATH", "").split(os.pathsep):
                candidate = Path(folder) / name
                if candidate.exists():
                    yield str(candidate)


def _open_app_window(url, data_dir):
    profile = Path(data_dir) / "browser_profile"
    for exe in _browser_candidates():
        try:
            args = [exe, f"--app={url}", "--window-size=1320,900", f"--user-data-dir={profile}", "--disable-features=Translate"]
            return subprocess.Popen(args)
        except Exception:
            continue
    webbrowser.open(url)
    return None


def main():
    parser = argparse.ArgumentParser(description="AQW Bot Console")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--data", default="")
    parser.add_argument("--ui", default="")
    args = parser.parse_args()

    here = Path(__file__).resolve().parent
    server_dir = here / "server"
    ui_dir = Path(args.ui) if args.ui else here / "ui"
    data_dir = Path(args.data) if args.data else _default_data_dir(here)
    engine_root = Path(os.environ.get("AQW_ENGINE_ROOT")) if os.environ.get("AQW_ENGINE_ROOT") else _engine_root(here)
    sys.path.insert(0, str(server_dir))

    from api import start_server

    port = find_port(args.port)
    server = start_server(port=port, host=args.host, data_dir=data_dir, engine_root=engine_root, static_dir=ui_dir)
    url = f"http://{args.host}:{server.server_address[1]}/"
    print(f"AQW Bot Console running at {url}")

    def stop_server():
        try:
            server.shutdown()
        except Exception:
            pass

    serving = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.5}, daemon=True)
    serving.start()
    if not args.no_browser:
        def launch_browser():
            import time as _time
            _time.sleep(0.35)
            proc = _open_app_window(url, data_dir)
            if proc is not None:
                try:
                    proc.wait()
                except Exception:
                    pass
                stop_server()
        threading.Thread(target=launch_browser, daemon=True).start()
    try:
        while serving.is_alive():
            serving.join(0.5)
    except KeyboardInterrupt:
        stop_server()
    finally:
        try:
            server.ctx.manager.close_all()
        except Exception:
            pass
        server.server_close()


if __name__ == "__main__":
    main()
