import json
import mimetypes
import os
import platform
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

import requests

from resources import ResourceMonitor
from scripts import ScriptManager
from tabs import SessionManager
from logs import LogRouter


APP_VERSION = "1.0.1"


class AppContext:
    def __init__(self, data_dir, engine_root, static_dir, store, scripts, manager, resources, router):
        self.data_dir = Path(data_dir)
        self.engine_root = Path(engine_root) if engine_root else None
        self.static_dir = Path(static_dir)
        self.store = store
        self.scripts = scripts
        self.manager = manager
        self.resources = resources
        self.router = router
        self.native = None

    def state(self):
        settings = self.store.public_settings()
        platform_name = "android" if "ANDROID_ARGUMENT" in os.environ or os.environ.get("AQW_ANDROID") == "1" else sys.platform
        permissions = None
        if self.native is not None:
            try:
                permissions = self.native.permissions()
            except Exception:
                permissions = None
        return {
            "app": {
                "version": APP_VERSION,
                "python": platform.python_version(),
                "engine": "AQW Python Engine",
                "platform": platform_name,
                "native": self.native is not None,
            },
            "nativePermissions": permissions,
            "settings": settings,
            "profiles": self.store.profiles(),
            "favorites": self.store.favorites(),
            "recentScripts": self.store.recent_scripts(),
            "recentProfiles": self.store.recent_profiles(),
            "resources": self.resources.snapshot(),
            "tabs": self.manager.summaries(),
            "slaveryGroups": self.store.slavery_groups(),
            "scriptsMeta": self.scripts.meta(),
            "updateStatus": self.scripts.status(),
        }


class ApiHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "AQWBotConsole/1.0"

    def log_message(self, fmt, *args):
        pass

    @property
    def ctx(self):
        return self.server.ctx

    def _send(self, status, body=b"", content_type="application/json; charset=utf-8", extra_headers=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        if extra_headers:
            for key, value in extra_headers.items():
                self.send_header(key, value)
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def _json(self, status=200, payload=None):
        self._send(status, payload if payload is not None else {})

    def _error(self, status, message):
        self._json(status, {"error": message})

    def _body_json(self):
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except Exception:
            length = 0
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        try:
            return json.loads(raw.decode("utf-8"))
        except Exception:
            return {}

    def _serve_static(self, path):
        static_dir = self.ctx.static_dir.resolve()
        if path in ("", "/"):
            path = "/index.html"
        rel = unquote(path).lstrip("/")
        target = (static_dir / rel).resolve()
        try:
            target.relative_to(static_dir)
        except Exception:
            return self._error(403, "Forbidden")
        if not target.is_file():
            if not rel.startswith("api/"):
                target = static_dir / "index.html"
            if not target.is_file():
                return self._error(404, "Not found")
        mime = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        if target.suffix == ".js":
            mime = "application/javascript; charset=utf-8"
        elif target.suffix == ".css":
            mime = "text/css; charset=utf-8"
        elif target.suffix == ".html":
            mime = "text/html; charset=utf-8"
        elif target.suffix == ".webmanifest":
            mime = "application/manifest+json; charset=utf-8"
        data = target.read_bytes()
        self._send(200, data, content_type=mime)

    def do_OPTIONS(self):
        self._send(204, b"", content_type="text/plain")

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        try:
            if path == "/api/state":
                return self._json(200, self.ctx.state())
            if path == "/api/logs":
                tab_id = (query.get("tab") or [""])[0]
                after = (query.get("after") or ["0"])[0]
                tab = self.ctx.manager.get_tab(tab_id)
                if not tab:
                    return self._error(404, "Tab not found")
                return self._json(200, tab.get_logs(after))
            if path == "/api/scripts":
                return self._json(200, {
                    "scripts": self.ctx.scripts.catalog(),
                    "categories": self.ctx.scripts.categories(),
                    "meta": self.ctx.scripts.meta(),
                    "updateStatus": self.ctx.scripts.status(),
                })
            if path.startswith("/api/tabs/") and path.endswith("/telemetry"):
                parts = path[len("/api/tabs/"):].split("/")
                tab_id = unquote(parts[0])
                tab = self.ctx.manager.get_tab(tab_id)
                if not tab:
                    return self._error(404, "Tab not found")
                kind = (query.get("kind") or ["inventory"])[0]
                if kind not in ("inventory", "bank", "temp", "auras"):
                    return self._error(400, "Unknown telemetry type")
                return self._json(200, tab.details(kind))
            if path == "/api/native/permissions":
                perms = self._native_permissions()
                return self._json(200, perms)
            if path == "/api/export":
                return self._json(200, self.ctx.store.export_public())
            if path.startswith("/api/scripts/"):
                script_id = unquote(path[len("/api/scripts/"):])
                entry = self.ctx.scripts.get_script(script_id)
                if not entry:
                    return self._error(404, "Script not found")
                return self._json(200, entry)
            if path.startswith("/api/"):
                return self._error(404, "Unknown API endpoint")
            return self._serve_static(path)
        except Exception as exc:
            return self._error(500, str(exc))

    def do_PUT(self):
        parsed = urlparse(self.path)
        path = parsed.path
        body = self._body_json()
        try:
            if path == "/api/settings":
                settings = self.ctx.store.update_settings(body)
                if "logLines" in body:
                    self.ctx.manager.set_log_lines(settings.get("logLines"))
                return self._json(200, {"settings": settings})
            if path.startswith("/api/profiles/"):
                profile_id = unquote(path[len("/api/profiles/"):])
                profile = self.ctx.store.update_profile(profile_id, body)
                if not profile:
                    return self._error(404, "Profile not found")
                for tab in self.ctx.manager.list_tabs():
                    if tab.profile_id == profile_id:
                        with tab._lock:
                            old = tab.profile
                            merged = dict(old)
                            merged.update(profile)
                            tab.profile = merged
                            tab.name = profile.get("name") or profile.get("username") or tab.name
                            tab.username = profile.get("username") or tab.username
                            tab.server = profile.get("server") or tab.server
                return self._json(200, {"profile": profile})
            if path.startswith("/api/tabs/") and path.endswith("/config"):
                tab_id = unquote(path[len("/api/tabs/"):-len("/config")])
                tab = self.ctx.manager.get_tab(tab_id)
                if not tab:
                    return self._error(404, "Tab not found")
                script_id = str(body.get("scriptId") or "").strip()
                entry = None
                if script_id:
                    entry = self.ctx.scripts.get_script(script_id)
                    if not entry:
                        return self._error(400, "Script not found")
                    if entry.get("slavery"):
                        return self._error(400, "Slavery Slave is launched from the Slavery workspace")
                profile_patch = body.get("profile") if isinstance(body.get("profile"), dict) else None
                tab.update_config(profile_patch, entry)
                return self._json(200, {"tab": tab.summary()})
            if path.startswith("/api/slavery/groups/"):
                group_id = unquote(path[len("/api/slavery/groups/"):])
                existing = self.ctx.store.get_slavery_group(group_id)
                if not existing:
                    return self._error(404, "Slavery group not found")
                group = self.ctx.store.update_slavery_group(group_id, body)
                new_ids = {s.get("id") for s in group.get("slaves") or []}
                for slave in existing.get("slaves") or []:
                    if slave.get("id") not in new_ids:
                        self.ctx.manager.close_tabs_for_slave(group_id, slave.get("id"))
                return self._json(200, {"group": group})
            return self._error(404, "Unknown API endpoint")
        except Exception as exc:
            return self._error(500, str(exc))

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        body = self._body_json()
        try:
            if path == "/api/profiles":
                profile = self.ctx.store.create_profile(body)
                return self._json(200, {"profile": profile})
            if path == "/api/servers":
                return self._fetch_servers(body)
            if path == "/api/tabs":
                return self._create_tab(body)
            if path == "/api/tabs/stop-all":
                self.ctx.manager.stop_all()
                return self._json(200, {"ok": True})
            if path.startswith("/api/tabs/"):
                parts = path[len("/api/tabs/"):].split("/")
                tab_id = unquote(parts[0])
                action = parts[1] if len(parts) > 1 else ""
                tab = self.ctx.manager.get_tab(tab_id)
                if not tab:
                    return self._error(404, "Tab not found")
                if action == "start":
                    tab.start()
                    return self._json(200, {"tab": tab.summary()})
                if action == "stop":
                    tab.stop()
                    return self._json(200, {"tab": tab.summary()})
                if action == "restart":
                    ok = tab.restart()
                    return self._json(200, {"ok": ok, "tab": tab.summary()})
                if action == "clear-log":
                    tab.clear_log()
                    return self._json(200, {"ok": True})
                if action == "pause":
                    if not tab.pause():
                        return self._error(400, "Tab cannot be paused right now")
                    return self._json(200, {"tab": tab.summary()})
                if action == "resume":
                    if not tab.resume():
                        return self._error(400, "Tab is not paused")
                    return self._json(200, {"tab": tab.summary()})
                return self._error(404, "Unknown tab action")
            if path == "/api/slavery/groups":
                return self._create_slavery_group(body)
            if path.startswith("/api/slavery/groups/") and path.endswith("/start"):
                group_id = unquote(path[len("/api/slavery/groups/"):-len("/start")])
                return self._start_slavery_group(group_id, body)
            if path == "/api/scripts/update":
                status = self.ctx.scripts.start_update(self.ctx.store.raw_settings())
                return self._json(200, {"status": status})
            if path == "/api/scripts/rollback":
                ok, message = self.ctx.scripts.rollback()
                if not ok:
                    return self._error(400, str(message))
                return self._json(200, {"ok": True, "commit": message, "meta": self.ctx.scripts.meta()})
            if path == "/api/scripts/clear":
                self.ctx.scripts.clear_scripts()
                return self._json(200, {"ok": True})
            if path == "/api/scripts/favorite":
                script_id = str(body.get("id") or "")
                if not script_id:
                    return self._error(400, "Missing script id")
                favorites = self.ctx.store.toggle_favorite(script_id)
                return self._json(200, {"favorites": favorites})
            if path == "/api/native/permission":
                return self._native_request_permission(body)
            if path == "/api/native/notify":
                return self._native_notify(body)
            if path == "/api/import":
                config = body.get("config")
                if isinstance(config, str):
                    config = json.loads(config)
                merge = bool(body.get("merge", True))
                count = self.ctx.store.import_config(config, merge=merge)
                return self._json(200, {"profiles": count})
            if path == "/api/reset":
                self.ctx.manager.close_all()
                self.ctx.store.reset()
                self.ctx.scripts.clear_scripts()
                self.ctx.manager.set_log_lines(2000)
                return self._json(200, {"ok": True})
            return self._error(404, "Unknown API endpoint")
        except ValueError as exc:
            return self._error(400, str(exc))
        except Exception as exc:
            return self._error(500, str(exc))

    def do_DELETE(self):
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if path.startswith("/api/tabs/"):
                tab_id = unquote(path[len("/api/tabs/"):])
                ok = self.ctx.manager.close_tab(tab_id)
                if not ok:
                    return self._error(404, "Tab not found")
                return self._json(200, {"ok": True})
            if path.startswith("/api/profiles/"):
                profile_id = unquote(path[len("/api/profiles/"):])
                for tab in self.ctx.manager.list_tabs():
                    if tab.profile_id == profile_id:
                        self.ctx.manager.close_tab(tab.id)
                ok = self.ctx.store.delete_profile(profile_id)
                if not ok:
                    return self._error(404, "Profile not found")
                return self._json(200, {"ok": True})
            if path.startswith("/api/tabs/") and path.endswith("/config"):
                tab_id = unquote(path[len("/api/tabs/"):-len("/config")])
                tab = self.ctx.manager.get_tab(tab_id)
                if not tab:
                    return self._error(404, "Tab not found")
                script_id = str(body.get("scriptId") or "").strip()
                entry = None
                if script_id:
                    entry = self.ctx.scripts.get_script(script_id)
                    if not entry:
                        return self._error(400, "Script not found")
                    if entry.get("slavery"):
                        return self._error(400, "Slavery Slave is launched from the Slavery workspace")
                profile_patch = body.get("profile") if isinstance(body.get("profile"), dict) else None
                tab.update_config(profile_patch, entry)
                return self._json(200, {"tab": tab.summary()})
            if path.startswith("/api/slavery/groups/"):
                group_id = unquote(path[len("/api/slavery/groups/"):])
                if not self.ctx.store.get_slavery_group(group_id):
                    return self._error(404, "Slavery group not found")
                self.ctx.manager.close_tabs_for_group(group_id)
                self.ctx.store.delete_slavery_group(group_id)
                return self._json(200, {"ok": True})
            return self._error(404, "Unknown API endpoint")
        except Exception as exc:
            return self._error(500, str(exc))

    def _native_permissions(self):
        if self.ctx.native is not None:
            try:
                return {"native": True, "permissions": self.ctx.native.permissions()}
            except Exception as exc:
                return {"native": True, "permissions": None, "error": str(exc)}
        return {"native": False, "permissions": None}

    def _native_notify(self, body):
        if self.ctx.native is None:
            return self._json(200, {"ok": False, "native": False})
        try:
            self.ctx.native.notify(str(body.get("title") or "AQW Bot Console"), str(body.get("text") or ""))
            return self._json(200, {"ok": True, "native": True})
        except Exception as exc:
            return self._error(500, str(exc))

    def _native_request_permission(self, body):
        if self.ctx.native is None:
            return self._json(200, {"ok": False, "native": False})
        kind = str(body.get("kind") or "")
        try:
            self.ctx.native.request_permission(kind)
            return self._json(200, {"ok": True, "native": True})
        except Exception as exc:
            return self._error(500, str(exc))

    def _fetch_servers(self, body):
        username = str(body.get("username") or "").strip()
        password = str(body.get("password") or "")
        if not username or not password:
            return self._error(400, "Username and password are required")
        try:
            response = requests.post(
                "https://game.aq.com/game/api/login/now?",
                json={"user": username, "option": 1, "pass": password},
                timeout=20,
            )
            data = response.json()
        except requests.exceptions.RequestException:
            return self._error(502, "Could not reach AQW login. Check your connection.")
        except Exception:
            return self._error(502, "Unexpected response from AQW login.")
        login = data.get("login")
        if not login:
            message = data.get("sMsg") or "Login failed"
            return self._error(400, str(message))
        names = []
        for item in data.get("servers") or []:
            name = item.get("sName")
            if name and name not in names:
                names.append(name)
        names.sort(key=lambda name: name.lower())
        return self._json(200, {"servers": names, "count": len(names)})

    def _create_slavery_group(self, body):
        if not str(body.get("name") or "").strip():
            return self._error(400, "Group name is required")
        group = self.ctx.store.create_slavery_group(body)
        return self._json(200, {"group": group})

    def _start_slavery_group(self, group_id, body):
        group = self.ctx.store.get_slavery_group(group_id)
        if not group:
            return self._error(404, "Slavery group not found")
        slave_ids = body.get("slaveIds")
        slaves = group.get("slaves") or []
        if slave_ids is None:
            selected = list(slaves)
        else:
            wanted = [str(x) for x in slave_ids]
            selected = [s for s in slaves if s.get("id") in wanted]
        if not selected:
            return self._error(400, "Select at least one slave to start")
        max_tabs = int(self.ctx.store.raw_settings().get("maxTabs") or 4)
        existing_tabs = self.ctx.manager.list_tabs()
        new_needed = 0
        for slave in selected:
            existing = self.ctx.manager.find_slavery_tab(group_id, slave.get("id"))
            if existing:
                continue
            if not str(slave.get("username") or "").strip() or not str(slave.get("password") or "").strip():
                name = slave.get("username") or "A slave"
                return self._error(400, f"{name}: username and password are required")
            new_needed += 1
        if len(existing_tabs) + new_needed > max_tabs:
            return self._error(400, f"Tab limit reached ({max_tabs}). Close a tab or raise the limit in Settings.")
        started = []
        try:
            for slave in selected:
                tab, existing = self.ctx.manager.create_slavery_tab(group, slave.get("id"), start=True)
                started.append({
                    "tabId": tab.id,
                    "slaveId": slave.get("id"),
                    "username": slave.get("username") or "",
                    "existing": existing,
                    "status": tab.status(),
                })
        except ValueError as exc:
            return self._error(400, str(exc))
        return self._json(200, {"started": started, "tabs": self.ctx.manager.summaries()})

    def _create_tab(self, body):
        profile_id = body.get("profileId")
        profile = self.ctx.store.get_profile(profile_id) if profile_id else None
        if not profile:
            return self._error(404, "Profile not found")
        overrides = body.get("overrides") or {}
        allowed = ("server", "room", "farmClass", "soloClass", "autoRelogin", "autoRestart", "autoRestartDelay", "autoRestartMax")
        for key in allowed:
            if key in overrides and overrides[key] not in (None, ""):
                profile[key] = overrides[key]
        script_id = str(body.get("scriptId") or overrides.get("script") or profile.get("script") or "")
        if not script_id:
            return self._error(400, "Choose a script first")
        profile["script"] = script_id
        start = bool(body.get("start", True))
        tab = self.ctx.manager.create_tab(profile, script_id, start=start)
        return self._json(200, {"tab": tab.summary()})


class AppServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, ctx):
        self.ctx = ctx
        super().__init__(address, ApiHandler)


def build_context(data_dir=None, engine_root=None, static_dir=None):
    base_dir = Path(__file__).resolve().parent
    app_dir = base_dir.parent
    data_dir = Path(data_dir or os.environ.get("AQW_APP_DATA") or (app_dir / "data"))
    static_dir = Path(static_dir or os.environ.get("AQW_APP_UI") or (app_dir / "ui"))
    if engine_root:
        engine_path = Path(engine_root)
    elif os.environ.get("AQW_ENGINE_ROOT"):
        engine_path = Path(os.environ["AQW_ENGINE_ROOT"])
    else:
        candidate = base_dir.parents[1]
        engine_path = candidate if (candidate / "core").is_dir() else None
    data_dir.mkdir(parents=True, exist_ok=True)
    os.chdir(str(data_dir))
    from config_store import ConfigStore

    store = ConfigStore(data_dir)
    router = LogRouter()
    router.install()
    resources = ResourceMonitor()
    resources.start()
    scripts = ScriptManager(data_dir, engine_path)
    manager = SessionManager(data_dir, engine_path, store, scripts, router)
    manager.set_log_lines(store.raw_settings().get("logLines"))
    ctx = AppContext(data_dir, engine_path, static_dir, store, scripts, manager, resources, router)
    try:
        import native_bridge
        ctx.native = native_bridge.get_bridge()
    except Exception:
        ctx.native = None
    return ctx


def start_server(port=8765, host="127.0.0.1", data_dir=None, engine_root=None, static_dir=None):
    ctx = build_context(data_dir=data_dir, engine_root=engine_root, static_dir=static_dir)
    server = AppServer((host, int(port)), ctx)
    return server


def run_forever(port=8765, host="127.0.0.1", data_dir=None, engine_root=None, static_dir=None):
    server = start_server(port=port, host=host, data_dir=data_dir, engine_root=engine_root, static_dir=static_dir)
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            server.ctx.manager.close_all()
        except Exception:
            pass
        server.server_close()
