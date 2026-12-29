import ast
import importlib
import json
import os
import shutil
import sys
import tarfile
import threading
import time
from pathlib import Path

import requests


CATEGORY_MAP = {
    "daily": "Daily",
    "darkon_mats": "Darkon",
    "enhancements": "Enhancements",
    "farm": "Farm",
    "follower": "Follower",
    "LR": "Legion Revenant",
    "nation": "Nation",
    "nulgath": "Nation",
    "potion": "Potions",
    "rep": "Reputation",
    "slavery": "Slavery",
    "story": "Story",
    "templeshrine": "Temple",
    "ultra": "Ultra",
    "dragon_of_time": "Dragon of Time",
    "scion_flame": "Scion",
}

OVERRIDES = {
    "bot.ultra.ultra_warden": {
        "name": "Ultra Warden",
        "description": "Ultra boss routine with automated taunt timing and 4-slot party coordination.",
        "party": "Party x4",
        "category": "Ultra",
    },
    "bot.other.classes.kathool_adept": {
        "name": "Kathool Adept",
        "description": "Unlocks and farms Kathool Adept class quests and boss drops automatically.",
        "party": "Solo",
        "category": "Classes",
    },
    "bot.void_aura": {
        "name": "Void Aura",
        "description": "Farms Void Aura essences using the Commanding Shadow Essences quest loop.",
        "party": "Solo",
        "category": "Other",
    },
    "bot.templeshrine.temple.bot_temple": {
        "name": "Temple Shrine",
        "description": "Multi-slot party runner for Temple Shrine bosses; run one tab per slot.",
        "party": "Launcher",
        "category": "Temple",
        "launcher": True,
        "needsConfig": True,
    },
    "bot.templeshrine.eclipse.bot_temple": {
        "name": "Temple Shrine Eclipse",
        "description": "Eclipse Temple multi-slot party runner; manage its own party slots.",
        "party": "Launcher",
        "category": "Temple",
        "launcher": True,
        "needsConfig": True,
    },
    "bot.ultra.daily": {
        "name": "Ultra Daily Launcher",
        "description": "Launches the full four-slot Ultra daily rotation.",
        "party": "Launcher",
        "category": "Ultra",
        "launcher": True,
        "needsConfig": True,
    },
    "bot.ultra.grammiel": {
        "name": "Ultra Gramiel Launcher",
        "description": "Launches the multi-slot Ultra Gramiel routine.",
        "party": "Launcher",
        "category": "Ultra",
        "launcher": True,
        "needsConfig": True,
    },
    "bot.slavery.bot_slave": {
        "name": "Slavery Slave",
        "description": "Managed slave runner for multi-account party coordination; launched and configured from Slavery.",
        "party": "Slavery",
        "category": "Slavery",
        "launcher": False,
        "needsConfig": False,
        "slavery": True,
    },
}

LAUNCHER_PATHS = {
    "bot.templeshrine.temple.bot_temple",
    "bot.templeshrine.eclipse.bot_temple",
    "bot.ultra.daily",
    "bot.ultra.grammiel",
    "bot.slavery.bot_slave",
}


def short_commit(value):
    value = str(value or "")
    return value[:7] if len(value) > 7 else value


class ScriptManager:
    def __init__(self, data_dir, engine_root):
        self.data_dir = Path(data_dir)
        self.engine_root = Path(engine_root) if engine_root else None
        self.scripts_dir = self.data_dir / "scripts"
        self.prev_dir = self.data_dir / "scripts_prev"
        self.staging_dir = self.data_dir / "scripts_staging"
        self.meta_file = self.scripts_dir / ".aqw_meta.json"
        self.tmp_dir = self.data_dir / "tmp"
        self.tmp_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._status = {"state": "idle", "message": "", "progress": 0, "commit": "", "error": ""}
        self._catalog = None
        self._catalog_key = None
        self._update_thread = None
        self.ensure_seed()

    def _bundled_scripts_dir(self):
        candidates = []
        env = os.environ.get("AQW_BUNDLED_SCRIPTS")
        if env:
            candidates.append(Path(env))
        if self.engine_root:
            candidates.append(self.engine_root)
        for candidate in candidates:
            if (candidate / "bot").is_dir():
                return candidate
        return None

    def ensure_seed(self):
        with self._lock:
            if (self.scripts_dir / "bot").is_dir():
                if not self.meta_file.exists():
                    self._write_meta(self.scripts_dir, {
                        "commit": "bundled",
                        "updated_at": int(time.time() * 1000),
                        "source": "Bundled scripts",
                        "repo": "",
                        "ref": "",
                        "bundled": True,
                    })
                return
            bundled = self._bundled_scripts_dir()
            if bundled and (bundled / "bot").is_dir():
                self.staging_dir.mkdir(parents=True, exist_ok=True)
                shutil.copytree(
                    bundled / "bot",
                    self.staging_dir / "bot",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"),
                    dirs_exist_ok=True,
                )
                if self.scripts_dir.exists():
                    shutil.rmtree(self.scripts_dir, ignore_errors=True)
                os.replace(self.staging_dir, self.scripts_dir)
                self._write_meta(self.scripts_dir, {
                    "commit": "bundled",
                    "updated_at": int(time.time() * 1000),
                    "source": "Bundled scripts",
                    "repo": "",
                    "ref": "",
                    "bundled": True,
                })
            self._invalidate_catalog()

    def _write_meta(self, directory, meta):
        try:
            directory.mkdir(parents=True, exist_ok=True)
            (directory / ".aqw_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        except Exception:
            pass

    def _read_meta(self, directory=None):
        directory = Path(directory) if directory else self.scripts_dir
        path = directory / ".aqw_meta.json"
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {}

    def meta(self):
        data = self._read_meta()
        count = len(self.catalog())
        data["count"] = count
        data["installed"] = bool((self.scripts_dir / "bot").is_dir() and count)
        data["commitShort"] = short_commit(data.get("commit"))
        data["hasPrevious"] = (self.prev_dir / "bot").is_dir()
        return data

    def status(self):
        with self._lock:
            return dict(self._status)

    def _set_status(self, **kwargs):
        with self._lock:
            self._status.update(kwargs)

    def _invalidate_catalog(self):
        self._catalog = None
        self._catalog_key = None

    def catalog_key(self):
        bot_dir = self.scripts_dir / "bot"
        meta_mtime = self.meta_file.stat().st_mtime_ns if self.meta_file.exists() else 0
        bot_mtime = bot_dir.stat().st_mtime_ns if bot_dir.exists() else 0
        return (str(self.scripts_dir), meta_mtime, bot_mtime)

    def _scan_scripts(self):
        bot_dir = self.scripts_dir / "bot"
        entries = []
        if not bot_dir.is_dir():
            return entries
        for path in sorted(bot_dir.rglob("*.py")):
            if "__pycache__" in path.parts:
                continue
            rel = path.relative_to(self.scripts_dir)
            module = ".".join(rel.with_suffix("").parts)
            if module.endswith(".__init__"):
                module = module[:-9]
            try:
                source = path.read_text(encoding="utf-8", errors="ignore")
                tree = ast.parse(source)
            except Exception:
                continue
            has_main = any(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "main" for node in tree.body)
            if not has_main:
                continue
            doc = ast.get_docstring(tree) or ""
            parts = rel.parts
            top = parts[1] if len(parts) > 2 else "root"
            category = CATEGORY_MAP.get(top, "Other")
            if len(parts) > 3 and parts[1] == "other" and parts[2] == "classes":
                category = "Classes"
            if len(parts) > 3 and parts[1] == "farm" and parts[2] == "rep":
                category = "Reputation"
            stem = path.stem
            if stem == "0_all" or stem.startswith("0_all_"):
                suffix = stem[6:].strip("_")
                name = "All " + suffix.replace("_", " ").title() if suffix else "All Daily"
            elif stem == "0_do_all" or stem == "00_doall" or stem == "00_do_all":
                name = "Do All"
            elif stem == "bot_temple":
                name = "Temple Shrine"
            else:
                name = stem.replace("_", " ").strip().title()
            first_line = ""
            for line in doc.splitlines():
                line = line.strip()
                if line:
                    first_line = line
                    break
            description = first_line[:220] if first_line else f"{name} automation routine."
            entry = {
                "id": module,
                "path": module,
                "name": name,
                "description": description,
                "category": category,
                "party": "Solo",
                "launcher": module in LAUNCHER_PATHS,
                "needsConfig": module in LAUNCHER_PATHS,
                "slavery": False,
            }
            if top == "ultra":
                entry["party"] = "Party x4"
            if module in OVERRIDES:
                entry.update(OVERRIDES[module])
            if entry["launcher"]:
                entry["party"] = "Launcher"
            entries.append(entry)
        entries.sort(key=lambda item: (item["category"], item["name"].lower(), item["id"]))
        return entries

    def catalog(self):
        key = self.catalog_key()
        with self._lock:
            if self._catalog is not None and self._catalog_key == key:
                return self._catalog
            entries = self._scan_scripts()
            self._catalog = entries
            self._catalog_key = key
            return entries

    def get_script(self, script_id):
        for entry in self.catalog():
            if entry["id"] == script_id:
                return entry
        return None

    def categories(self):
        seen = []
        for entry in self.catalog():
            cat = entry.get("category") or "Other"
            if cat not in seen:
                seen.append(cat)
        return seen

    def start_update(self, settings):
        with self._lock:
            if self._update_thread and self._update_thread.is_alive():
                return self.status()
            self._status = {"state": "checking", "message": "Checking GitHub...", "progress": 0, "commit": "", "error": ""}
            self._update_thread = threading.Thread(target=self._do_update, args=(dict(settings),), daemon=True)
            self._update_thread.start()
            return self.status()

    def _do_update(self, settings):
        tmp_archive = self.tmp_dir / "scripts-update.tar.gz"
        extract_dir = self.tmp_dir / "scripts-extract"
        try:
            repo = str(settings.get("repo") or "").strip().strip("/")
            ref = str(settings.get("ref") or "").strip()
            token = str(settings.get("token") or "").strip()
            if not repo or "/" not in repo or not ref:
                raise RuntimeError("Repository and ref are required")
            headers = {"User-Agent": "AQW-Bot-Console"}
            if token:
                headers["Authorization"] = f"Bearer {token}"
            commit = ref
            commit_message = ""
            try:
                api = requests.get(
                    f"https://api.github.com/repos/{repo}/commits/{ref}",
                    headers={**headers, "Accept": "application/vnd.github+json"},
                    timeout=15,
                )
                if api.status_code == 200:
                    payload = api.json()
                    commit = payload.get("sha") or ref
                    commit_message = ((payload.get("commit") or {}).get("message") or "").splitlines()[0]
                elif api.status_code in (401, 403, 404):
                    if api.status_code == 404:
                        raise RuntimeError("Repository or ref not found")
            except requests.RequestException:
                pass
            self._set_status(state="downloading", message=f"Downloading scripts...", progress=0, commit=commit)
            archive_url = f"https://codeload.github.com/{repo}/tar.gz/{ref}"
            with requests.get(archive_url, headers=headers, timeout=60, stream=True) as resp:
                if resp.status_code == 404:
                    raise RuntimeError("Repository or ref not found")
                if resp.status_code >= 400:
                    raise RuntimeError(f"GitHub returned HTTP {resp.status_code}")
                total = int(resp.headers.get("Content-Length") or 0)
                done = 0
                with open(tmp_archive, "wb") as handle:
                    for chunk in resp.iter_content(chunk_size=65536):
                        if not chunk:
                            continue
                        handle.write(chunk)
                        done += len(chunk)
                        if total:
                            pct = min(95, int(done * 100 / total))
                            self._set_status(progress=pct, message=f"Downloading scripts... {pct}%")
            self._set_status(state="extracting", message="Extracting and validating...", progress=96)
            if extract_dir.exists():
                shutil.rmtree(extract_dir, ignore_errors=True)
            extract_dir.mkdir(parents=True, exist_ok=True)
            with tarfile.open(tmp_archive, "r:gz") as tar:
                try:
                    tar.extractall(path=extract_dir, filter="data")
                except TypeError:
                    tar.extractall(path=extract_dir)
            roots = [p for p in extract_dir.iterdir() if p.is_dir()]
            source_bot = None
            for root in roots:
                candidate = root / "bot"
                if candidate.is_dir() and (candidate / "__init__.py").exists():
                    source_bot = candidate
                    break
            if source_bot is None:
                raise RuntimeError("Archive does not contain a bot package")
            self._set_status(state="applying", message="Applying scripts...", progress=98)
            if self.staging_dir.exists():
                shutil.rmtree(self.staging_dir, ignore_errors=True)
            self.staging_dir.mkdir(parents=True, exist_ok=True)
            shutil.copytree(source_bot, self.staging_dir / "bot", ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"))
            self._write_meta(self.staging_dir, {
                "commit": commit,
                "updated_at": int(time.time() * 1000),
                "source": f"{repo} @ {ref}",
                "repo": repo,
                "ref": ref,
                "message": commit_message,
                "bundled": False,
            })
            with self._lock:
                if self.prev_dir.exists():
                    shutil.rmtree(self.prev_dir, ignore_errors=True)
                if self.scripts_dir.exists():
                    os.replace(self.scripts_dir, self.prev_dir)
                os.replace(self.staging_dir, self.scripts_dir)
            self._purge_bot_modules()
            self._invalidate_catalog()
            count = len(self.catalog())
            self._set_status(state="done", message=f"Updated to {short_commit(commit)}", progress=100, commit=commit, error="")
        except Exception as exc:
            self._set_status(state="error", message="Update failed", error=str(exc))
        finally:
            try:
                if tmp_archive.exists():
                    tmp_archive.unlink()
            except Exception:
                pass
            shutil.rmtree(extract_dir, ignore_errors=True)
            shutil.rmtree(self.staging_dir, ignore_errors=True)

    def rollback(self):
        with self._lock:
            if not (self.prev_dir / "bot").is_dir():
                return False, "No previous scripts to restore"
            swap = self.data_dir / "scripts_swap"
            if swap.exists():
                shutil.rmtree(swap, ignore_errors=True)
            if self.scripts_dir.exists():
                os.replace(self.scripts_dir, swap)
            os.replace(self.prev_dir, self.scripts_dir)
            if swap.exists():
                os.replace(swap, self.prev_dir)
        self._purge_bot_modules()
        self._invalidate_catalog()
        meta = self._read_meta()
        self._set_status(state="done", message=f"Restored {short_commit(meta.get('commit', 'previous'))}", progress=100, commit=meta.get("commit", ""), error="")
        return True, meta.get("commit", "")

    def clear_scripts(self):
        with self._lock:
            shutil.rmtree(self.scripts_dir, ignore_errors=True)
            shutil.rmtree(self.prev_dir, ignore_errors=True)
            shutil.rmtree(self.staging_dir, ignore_errors=True)
        self._purge_bot_modules()
        self._invalidate_catalog()
        return True

    def _purge_bot_modules(self):
        for name in list(sys.modules.keys()):
            if name == "bot" or name.startswith("bot."):
                sys.modules.pop(name, None)
        importlib.invalidate_caches()

    def path_ready(self):
        return (self.scripts_dir / "bot").is_dir()
