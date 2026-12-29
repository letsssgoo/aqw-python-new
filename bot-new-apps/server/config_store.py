import copy
import json
import os
import threading
import time
import uuid
from pathlib import Path


def now_ms():
    return int(time.time() * 1000)


def default_settings():
    return {
        "repo": "letsssgoo/aqw-python-new",
        "ref": "main",
        "token": "",
        "checkOnLaunch": True,
        "defaultServer": "Alteon",
        "defaultRoom": 9099,
        "maxTabs": 4,
        "defaultFarmClass": "",
        "defaultSoloClass": "",
        "keepRunning": True,
        "keepScreenOn": True,
        "notifyOnFinish": True,
        "logLines": 2000,
        "theme": "dark",
        "reduceMotion": False,
    }


def default_profile(settings=None):
    settings = settings or default_settings()
    return {
        "id": uuid.uuid4().hex[:8],
        "name": "",
        "username": "",
        "password": "",
        "server": settings.get("defaultServer") or "Alteon",
        "room": settings.get("defaultRoom") or 9099,
        "script": "",
        "farmClass": settings.get("defaultFarmClass") or "",
        "soloClass": settings.get("defaultSoloClass") or "",
        "whitelist": [],
        "autoRelogin": True,
        "autoRestart": True,
        "autoRestartDelay": 30,
        "autoRestartMax": 3,
        "restartOnAfk": True,
        "antiMod": True,
        "muteSpam": True,
        "showChat": True,
        "showDebug": False,
        "showLog": True,
        "followPlayer": "",
        "slaves": [],
        "respawnCell": "",
        "respawnPad": "",
        "cmdDelay": 1000,
        "scriptConfig": "{}",
        "createdAt": now_ms(),
        "updatedAt": now_ms(),
    }


DEFAULT_LOCKED_ZONES = [
    "ultraezrajal",
    "ultrawarden",
    "ultraengineer",
    "doomvault",
    "doomvaultb",
    "championdrakath",
    "tercessuinotlim",
    "icestormunder",
]


def default_slave():
    return {
        "id": uuid.uuid4().hex[:10],
        "username": "",
        "password": "",
        "charClass": "",
        "skills": "1,2,3,4",
        "taunter": False,
        "hpOperator": "<",
        "hpThreshold": 0,
        "hpSkills": "",
        "mpOperator": "<",
        "mpThreshold": 0,
        "mpSkills": "",
        "overrides": {
            "followPlayer": "",
            "server": "",
            "room": "",
        },
    }


def default_slavery_group(settings=None):
    settings = settings or default_settings()
    return {
        "id": uuid.uuid4().hex[:8],
        "name": "",
        "masterPlayer": "",
        "server": settings.get("defaultServer") or "Alteon",
        "room": settings.get("defaultRoom") or 9099,
        "targetsPriority": "Defense Drone,Staff of Inversion",
        "whitelist": ["Treasure Chest", "Void Aura"],
        "lockedZones": list(DEFAULT_LOCKED_ZONES),
        "copyWalk": True,
        "autoZone": "none",
        "antiMod": True,
        "autoRelogin": True,
        "autoRestart": True,
        "autoRestartDelay": 30,
        "autoRestartMax": 3,
        "slaves": [],
        "createdAt": now_ms(),
        "updatedAt": now_ms(),
    }


def _alias(payload, camel, snake, default=None):
    if camel in payload:
        return payload[camel]
    if snake in payload:
        return payload[snake]
    return default


def _split_list(value):
    if isinstance(value, str):
        return [part.strip() for part in value.split(",") if part.strip()]
    if isinstance(value, list):
        return [str(part).strip() for part in value if str(part).strip()]
    return []


class ConfigStore:
    def __init__(self, data_dir):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.path = self.data_dir / "config.json"
        self._lock = threading.RLock()
        self.data = self._load()
        self.save()

    def _load(self):
        base = {
            "profiles": [],
            "settings": default_settings(),
            "favorites": [],
            "recentScripts": [],
            "recentProfiles": [],
            "slaveryGroups": [],
        }
        if self.path.exists():
            try:
                raw = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    base["profiles"] = raw.get("profiles") or []
                    merged = default_settings()
                    merged.update(raw.get("settings") or {})
                    if merged.get("repo") == "letsssgoo/aqw-python-new" and merged.get("ref") == "apps":
                        merged["ref"] = "main"
                    base["settings"] = merged
                    base["favorites"] = raw.get("favorites") or []
                    base["recentScripts"] = raw.get("recentScripts") or []
                    base["recentProfiles"] = raw.get("recentProfiles") or []
                    base["slaveryGroups"] = raw.get("slaveryGroups") or []
            except Exception:
                pass
        return base

    def save(self):
        with self._lock:
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.data, indent=2, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, self.path)

    def public_settings(self):
        with self._lock:
            out = dict(self.data["settings"])
            out["hasToken"] = bool(out.get("token"))
            out["token"] = ""
            return out

    def update_settings(self, patch):
        with self._lock:
            clear_token = bool(patch.get("clearToken"))
            for key, value in patch.items():
                if key in ("hasToken", "clearToken"):
                    continue
                if key == "token":
                    if value:
                        self.data["settings"]["token"] = str(value).strip()
                    elif clear_token:
                        self.data["settings"]["token"] = ""
                    continue
                if key in self.data["settings"]:
                    self.data["settings"][key] = value
            if "maxTabs" in patch:
                try:
                    value = int(patch["maxTabs"])
                    self.data["settings"]["maxTabs"] = value if value in (2, 4, 6, 8) else 4
                except Exception:
                    self.data["settings"]["maxTabs"] = 4
            if "defaultRoom" in patch:
                try:
                    self.data["settings"]["defaultRoom"] = max(1, int(patch["defaultRoom"]))
                except Exception:
                    self.data["settings"]["defaultRoom"] = 9099
            if "logLines" in patch:
                try:
                    value = int(patch["logLines"])
                    self.data["settings"]["logLines"] = value if value in (500, 1000, 2000, 5000) else 2000
                except Exception:
                    self.data["settings"]["logLines"] = 2000
            self.save()
            return self.public_settings()

    def raw_settings(self):
        with self._lock:
            return dict(self.data["settings"])

    def profiles(self):
        with self._lock:
            return [dict(p) for p in self.data["profiles"]]

    def get_profile(self, profile_id):
        with self._lock:
            for profile in self.data["profiles"]:
                if profile.get("id") == profile_id:
                    return dict(profile)
            return None

    def normalize_profile(self, payload, existing=None):
        base = default_profile(self.raw_settings())
        if existing:
            base.update(existing)
        else:
            base["id"] = uuid.uuid4().hex[:8]
        for key in list(base.keys()):
            if key in payload and payload[key] is not None:
                base[key] = payload[key]
        text_fields = ("name", "username", "password", "server", "script", "farmClass", "soloClass", "followPlayer", "respawnCell", "respawnPad", "scriptConfig")
        for key in text_fields:
            if isinstance(base.get(key), str):
                base[key] = base[key].strip()
        if not base["name"]:
            base["name"] = base["username"] or "Player"
        for key in ("room", "autoRestartDelay", "autoRestartMax", "cmdDelay"):
            try:
                base[key] = int(base.get(key) or 0)
            except Exception:
                base[key] = 0
        if isinstance(base.get("whitelist"), str):
            base["whitelist"] = [x.strip() for x in base["whitelist"].split(",") if x.strip()]
        if isinstance(base.get("slaves"), str):
            base["slaves"] = [x.strip() for x in base["slaves"].split(",") if x.strip()]
        for key in ("autoRelogin", "autoRestart", "restartOnAfk", "antiMod", "muteSpam", "showChat", "showDebug", "showLog"):
            base[key] = bool(base.get(key))
        base["updatedAt"] = now_ms()
        return base

    def create_profile(self, payload):
        with self._lock:
            profile = self.normalize_profile(payload)
            if not profile.get("id"):
                profile["id"] = uuid.uuid4().hex[:8]
            self.data["profiles"].append(profile)
            self.save()
            return dict(profile)

    def update_profile(self, profile_id, payload):
        with self._lock:
            for idx, existing in enumerate(self.data["profiles"]):
                if existing.get("id") == profile_id:
                    profile = self.normalize_profile(payload, existing)
                    profile["id"] = profile_id
                    self.data["profiles"][idx] = profile
                    self.save()
                    return dict(profile)
            return None

    def delete_profile(self, profile_id):
        with self._lock:
            before = len(self.data["profiles"])
            self.data["profiles"] = [p for p in self.data["profiles"] if p.get("id") != profile_id]
            if len(self.data["profiles"]) != before:
                self.data["recentProfiles"] = [x for x in self.data["recentProfiles"] if x != profile_id]
                self.save()
            return len(self.data["profiles"]) != before

    def normalize_slave(self, payload, existing=None):
        base = default_slave()
        if existing:
            base.update(copy.deepcopy(existing))
        if not isinstance(payload, dict):
            return base
        mapping = {
            "username": ("username", "username"),
            "password": ("password", "password"),
            "charClass": ("charClass", "char_class"),
            "skills": ("skills", "skills"),
            "taunter": ("taunter", "taunter"),
            "hpOperator": ("hpOperator", "hp_operator"),
            "hpThreshold": ("hpThreshold", "hp_threshold"),
            "hpSkills": ("hpSkills", "hp_skills"),
            "mpOperator": ("mpOperator", "mp_operator"),
            "mpThreshold": ("mpThreshold", "mp_threshold"),
            "mpSkills": ("mpSkills", "mp_skills"),
        }
        for key, (camel, snake) in mapping.items():
            if camel in payload and payload[camel] is not None:
                base[key] = payload[camel]
            elif snake in payload and payload[snake] is not None:
                base[key] = payload[snake]
        if not base.get("id"):
            base["id"] = uuid.uuid4().hex[:10]
        for key in ("username", "password", "charClass", "skills", "hpSkills", "mpSkills"):
            base[key] = str(base.get(key) or "").strip()
        base["skills"] = base["skills"] or "1,2,3,4"
        base["taunter"] = bool(base.get("taunter"))
        for key in ("hpThreshold", "mpThreshold"):
            try:
                base[key] = int(base.get(key) or 0)
            except Exception:
                base[key] = 0
        base["hpOperator"] = base.get("hpOperator") if base.get("hpOperator") in ("<", "<=", ">", ">=") else "<"
        base["mpOperator"] = base.get("mpOperator") if base.get("mpOperator") in ("<", "<=", ">", ">=") else "<"
        raw_overrides = payload.get("overrides") if isinstance(payload.get("overrides"), dict) else {}
        existing_overrides = base.get("overrides") if isinstance(base.get("overrides"), dict) else {}
        overrides = dict(existing_overrides)
        for camel, snake in (("followPlayer", "follow_player"), ("server", "server"), ("room", "room_number")):
            if camel in raw_overrides:
                overrides[camel] = raw_overrides[camel]
            elif snake in raw_overrides:
                overrides[camel] = raw_overrides[snake]
        if "follow_player" in payload:
            overrides["followPlayer"] = payload["follow_player"]
        if "room_number" in payload:
            overrides["room"] = payload["room_number"]
        base["overrides"] = {
            "followPlayer": str(overrides.get("followPlayer") or "").strip(),
            "server": str(overrides.get("server") or "").strip(),
            "room": overrides.get("room") if overrides.get("room") not in (None, "") else "",
        }
        return base

    def normalize_slavery_group(self, payload, existing=None):
        base = default_slavery_group(self.raw_settings())
        if existing:
            base.update(copy.deepcopy(existing))
        elif isinstance(payload, dict) and payload.get("id"):
            base["id"] = str(payload["id"])
        payload = payload if isinstance(payload, dict) else {}
        fields = {
            "name": ("name", "name"),
            "masterPlayer": ("masterPlayer", "follow_player"),
            "server": ("server", "server"),
            "room": ("room", "room_number"),
            "targetsPriority": ("targetsPriority", "targets_priority"),
            "autoZone": ("autoZone", "auto_zone"),
        }
        for key, (camel, snake) in fields.items():
            if camel in payload and payload[camel] is not None:
                base[key] = payload[camel]
            elif snake in payload and payload[snake] is not None:
                base[key] = payload[snake]
        list_fields = {
            "whitelist": ("whitelist", "whitelist"),
            "lockedZones": ("lockedZones", "locked_zones"),
        }
        for key, (camel, snake) in list_fields.items():
            if camel in payload:
                base[key] = _split_list(payload[camel])
            elif snake in payload:
                base[key] = _split_list(payload[snake])
            else:
                base[key] = _split_list(base.get(key))
        bool_fields = {
            "copyWalk": ("copyWalk", "copy_walk"),
            "antiMod": ("antiMod", "anti_mod"),
            "autoRelogin": ("autoRelogin", "auto_relogin"),
            "autoRestart": ("autoRestart", "auto_restart"),
        }
        for key, (camel, snake) in bool_fields.items():
            value = _alias(payload, camel, snake, base.get(key))
            base[key] = bool(value)
        for key, snake in (("autoRestartDelay", "auto_restart_delay"), ("autoRestartMax", "auto_restart_max")):
            value = _alias(payload, key, snake, base.get(key))
            try:
                base[key] = int(value or 0)
            except Exception:
                base[key] = 0
        try:
            base["room"] = max(1, int(base.get("room") or 9099))
        except Exception:
            base["room"] = 9099
        for key in ("name", "masterPlayer", "server", "targetsPriority", "autoZone"):
            base[key] = str(base.get(key) or "").strip()
        base["name"] = base["name"] or "Slavery group"
        base["autoZone"] = base["autoZone"] or "none"
        if "slaves" in payload and isinstance(payload["slaves"], list):
            incoming = payload["slaves"]
            existing_by_id = {s.get("id"): s for s in base.get("slaves") or [] if isinstance(s, dict)}
            slaves = []
            for item in incoming:
                if not isinstance(item, dict):
                    continue
                sid = item.get("id")
                slaves.append(self.normalize_slave(item, existing_by_id.get(sid)))
            base["slaves"] = slaves
        else:
            base["slaves"] = [self.normalize_slave(item) for item in base.get("slaves") or [] if isinstance(item, dict)]
        base["updatedAt"] = now_ms()
        return base

    def slavery_groups(self):
        with self._lock:
            return copy.deepcopy(self.data.get("slaveryGroups") or [])

    def get_slavery_group(self, group_id):
        with self._lock:
            for group in self.data.get("slaveryGroups") or []:
                if group.get("id") == group_id:
                    return copy.deepcopy(group)
            return None

    def create_slavery_group(self, payload):
        with self._lock:
            group = self.normalize_slavery_group(payload)
            group["id"] = uuid.uuid4().hex[:8]
            group["createdAt"] = now_ms()
            self.data.setdefault("slaveryGroups", []).append(group)
            self.save()
            return copy.deepcopy(group)

    def update_slavery_group(self, group_id, payload):
        with self._lock:
            groups = self.data.setdefault("slaveryGroups", [])
            for idx, existing in enumerate(groups):
                if existing.get("id") == group_id:
                    group = self.normalize_slavery_group(payload, existing)
                    group["id"] = group_id
                    groups[idx] = group
                    self.save()
                    return copy.deepcopy(group)
            return None

    def delete_slavery_group(self, group_id):
        with self._lock:
            groups = self.data.setdefault("slaveryGroups", [])
            before = len(groups)
            self.data["slaveryGroups"] = [g for g in groups if g.get("id") != group_id]
            if len(self.data["slaveryGroups"]) != before:
                self.save()
                return True
            return False

    def favorites(self):
        with self._lock:
            return list(self.data["favorites"])

    def recent_scripts(self):
        with self._lock:
            return list(self.data["recentScripts"])

    def recent_profiles(self):
        with self._lock:
            return list(self.data["recentProfiles"])

    def toggle_favorite(self, script_id):
        with self._lock:
            favs = self.data["favorites"]
            if script_id in favs:
                favs.remove(script_id)
            else:
                favs.insert(0, script_id)
            self.save()
            return list(favs)

    def touch_script(self, script_id):
        with self._lock:
            recent = self.data["recentScripts"]
            if script_id in recent:
                recent.remove(script_id)
            recent.insert(0, script_id)
            self.data["recentScripts"] = recent[:12]
            self.save()

    def touch_profile(self, profile_id):
        with self._lock:
            recent = self.data["recentProfiles"]
            if profile_id in recent:
                recent.remove(profile_id)
            recent.insert(0, profile_id)
            self.data["recentProfiles"] = recent[:12]
            self.save()

    def export_public(self):
        with self._lock:
            settings = self.public_settings()
            profiles = []
            for profile in self.data["profiles"]:
                item = dict(profile)
                item["password"] = ""
                profiles.append(item)
            groups = copy.deepcopy(self.data.get("slaveryGroups") or [])
            for group in groups:
                for slave in group.get("slaves") or []:
                    slave["password"] = ""
            return {
                "profiles": profiles,
                "settings": settings,
                "favorites": list(self.data["favorites"]),
                "slaveryGroups": groups,
            }

    def import_config(self, payload, merge=True):
        with self._lock:
            if not isinstance(payload, dict):
                raise ValueError("Invalid config")
            incoming_profiles = payload.get("profiles") or []
            if merge:
                by_id = {p.get("id"): p for p in self.data["profiles"]}
                by_user = {str(p.get("username", "")).lower(): p for p in self.data["profiles"]}
                for item in incoming_profiles:
                    if not isinstance(item, dict):
                        continue
                    target = by_id.get(item.get("id")) or by_user.get(str(item.get("username", "")).lower())
                    if target:
                        allowed = {"name", "server", "room", "script", "farmClass", "soloClass", "whitelist", "autoRelogin", "autoRestart", "autoRestartDelay", "autoRestartMax", "restartOnAfk", "antiMod", "muteSpam", "showChat", "showDebug", "showLog", "followPlayer", "slaves", "respawnCell", "respawnPad", "cmdDelay", "scriptConfig"}
                        for key in allowed:
                            if key in item:
                                target[key] = item[key]
                    else:
                        profile = self.normalize_profile(item)
                        if not item.get("id"):
                            profile["id"] = uuid.uuid4().hex[:8]
                        else:
                            profile["id"] = item["id"]
                        self.data["profiles"].append(profile)
            else:
                self.data["profiles"] = [self.normalize_profile(item) for item in incoming_profiles if isinstance(item, dict)]
            incoming_settings = payload.get("settings") or {}
            if isinstance(incoming_settings, dict):
                clear_token = "token" not in incoming_settings
                self.update_settings({k: v for k, v in incoming_settings.items() if k in self.data["settings"] or k == "token"})
            if isinstance(payload.get("favorites"), list):
                self.data["favorites"] = [str(x) for x in payload["favorites"]]
            incoming_groups = payload.get("slaveryGroups")
            if isinstance(incoming_groups, list):
                if merge:
                    groups = self.data.setdefault("slaveryGroups", [])
                    by_id = {g.get("id"): g for g in groups}
                    by_name = {str(g.get("name", "")).lower(): g for g in groups}
                    for item in incoming_groups:
                        if not isinstance(item, dict):
                            continue
                        target = by_id.get(item.get("id")) or by_name.get(str(item.get("name", "")).lower())
                        if target:
                            incoming_slaves = item.get("slaves") or []
                            target["slaves"] = [
                                self.normalize_slave(s, next((x for x in target.get("slaves") or [] if x.get("id") == s.get("id")), None))
                                for s in incoming_slaves if isinstance(s, dict)
                            ]
                            for key, value in item.items():
                                if key in ("id", "slaves", "createdAt", "updatedAt"):
                                    continue
                                target[key] = value
                        else:
                            group = self.normalize_slavery_group(item)
                            if not item.get("id"):
                                group["id"] = uuid.uuid4().hex[:8]
                            else:
                                group["id"] = item["id"]
                            groups.append(group)
                else:
                    self.data["slaveryGroups"] = [
                        self.normalize_slavery_group(item) for item in incoming_groups if isinstance(item, dict)
                    ]
            self.save()
            return len(self.data["profiles"])

    def reset(self):
        with self._lock:
            self.data = {
                "profiles": [],
                "settings": default_settings(),
                "favorites": [],
                "recentScripts": [],
                "recentProfiles": [],
                "slaveryGroups": [],
            }
            self.save()
