import asyncio
import importlib
import json
import os
import re
import sys
import threading
import time
import traceback
import uuid
from datetime import datetime
from pathlib import Path

from logs import parse_line


ACTIVE_STATUSES = (
    "Starting",
    "Logging in",
    "Loading character",
    "Running",
    "Paused",
    "Reconnecting",
    "Restarting",
    "Stopping",
)


class TauntCoordinator:
    def __init__(self):
        self._lock = threading.RLock()
        self.taunters = []
        self.current_index = 0
        self.last_taunt_time = 0.0
        self.taunt_duration = 6.0
        self.active_taunter = None
        self.last_event_time = 0.0

    def register_taunter(self, username):
        with self._lock:
            if username and username not in self.taunters:
                self.taunters.append(username)
                self.taunters.sort()
                if self.active_taunter is None:
                    self.current_index = self.taunters.index(username)
                    self.active_taunter = username
                print(f"[TauntCoordinator] Registered {username}. Current list: {self.taunters}")

    def unregister_taunter(self, username):
        with self._lock:
            if username in self.taunters:
                self.taunters.remove(username)
                if self.current_index >= len(self.taunters):
                    self.current_index = 0
                if self.active_taunter == username:
                    self.active_taunter = self.taunters[self.current_index] if self.taunters else None
                    self.last_taunt_time = time.time()
                print(f"[TauntCoordinator] Unregistered {username}. Current list: {self.taunters}")

    def get_active_taunter(self):
        with self._lock:
            if not self.taunters:
                self.active_taunter = None
                return None
            now = time.time()
            if self.active_taunter is None or (now - self.last_taunt_time >= 15.0):
                if self.active_taunter is not None:
                    self.current_index = (self.current_index + 1) % len(self.taunters)
                self.active_taunter = self.taunters[self.current_index]
                self.last_taunt_time = now
                print(f"[TauntCoordinator] Fallback rotated to {self.active_taunter}")
            return self.active_taunter

    def rotate_taunt(self):
        with self._lock:
            if self.taunters:
                self.current_index = (self.current_index + 1) % len(self.taunters)
                self.active_taunter = self.taunters[self.current_index]
                self.last_taunt_time = time.time()
                print(f"[TauntCoordinator] Rotated to {self.active_taunter} after successful cast.")

    def skip_taunt(self, username):
        with self._lock:
            if not self.taunters:
                self.active_taunter = None
                return
            if self.active_taunter == username or username not in self.taunters:
                if username in self.taunters:
                    self.current_index = (self.taunters.index(username) + 1) % len(self.taunters)
                else:
                    self.current_index = (self.current_index + 1) % len(self.taunters)
                self.active_taunter = self.taunters[self.current_index]
                self.last_taunt_time = time.time()
                print(f"[TauntCoordinator] Skipped {username}. Active taunter: {self.active_taunter}")

    def request_taunt(self, username):
        with self._lock:
            now = time.time()
            if now - self.last_event_time < 5.0:
                return False
            active = self.get_active_taunter()
            if active == username:
                self.last_event_time = now
                self.rotate_taunt()
                return True
            return False

    def snapshot(self):
        with self._lock:
            return {
                "taunters": list(self.taunters),
                "activeTaunter": self.active_taunter,
                "currentIndex": self.current_index,
                "lastTauntTime": self.last_taunt_time,
            }


def _display_name(name):
    text = str(name or "").strip()
    if not text:
        return ""
    return text[0].upper() + text[1:]


def serialize_item(item):
    try:
        slot = str(getattr(item, "slot", "") or "")
        s_es = str(getattr(item, "s_es", "") or "")
        s_type = str(getattr(item, "s_type", "") or "")
        es_lower = (s_es + " " + s_type).lower()
        if s_es == "ar" or "class" in es_lower:
            category = "classes"
            type_label = "Class"
        elif s_es in ("Weapon", "co", "ba", "he", "pe") or any(
            word in es_lower for word in ("weapon", "armor", "cape", "helm", "pet")
        ):
            category = "gear"
            type_label = slot if slot and slot != "None" else "Gear"
        elif any(word in es_lower for word in ("scroll", "elixir", "potion", "house")) or s_es == "ho":
            category = "items"
            type_label = _display_name(s_es or s_type or "Item")
        else:
            category = "other"
            type_label = _display_name(s_type or s_es or "Item")
        qty = int(getattr(item, "qty", 1) or 0)
        if qty <= 0:
            qty = 1
        enhancement = None
        try:
            enhancement = item.enhancement_name
        except Exception:
            enhancement = None
        name = str(getattr(item, "s_name", "") or getattr(item, "item_name", "") or "Unknown item")
        return {
            "id": str(getattr(item, "item_id", "") or ""),
            "name": name,
            "qty": qty,
            "description": str(getattr(item, "desc", "") or ""),
            "icon": str(getattr(item, "icon", "") or ""),
            "link": str(getattr(item, "link", "") or ""),
            "category": category,
            "typeLabel": type_label,
            "slot": slot,
            "level": int(getattr(item, "level", 0) or 0),
            "rarity": int(getattr(item, "rarity", 0) or 0),
            "dps": int(getattr(item, "dps", 0) or 0),
            "range": int(getattr(item, "range", 0) or 0),
            "element": str(getattr(item, "element", "") or ""),
            "enhancement": enhancement,
            "enhancementLevel": int(getattr(item, "enh_level", 0) or 0),
            "enhancementRarity": int(getattr(item, "enh_rarity", 0) or 0),
            "enhancementDps": int(getattr(item, "enh_dps", 0) or 0),
            "equipped": bool(getattr(item, "is_equipped", False) or getattr(item, "is_weared", False)),
            "temp": bool(getattr(item, "is_temp", False)),
            "stackable": bool(getattr(item, "stackable", 0)),
            "maxStack": int(getattr(item, "stackable", 0) or 0),
            "upgrade": bool(getattr(item, "is_upgrade", False)),
            "acs": bool(getattr(item, "is_acs", False)),
            "house": bool(getattr(item, "is_house", False)),
            "cost": int(getattr(item, "cost", 0) or 0),
            "cooldown": "0",
        }
    except Exception:
        return None


def serialize_aura(aura, now_ms):
    try:
        raw_name = str(getattr(aura, "name", "") or "").strip()
        expires = getattr(aura, "expires_at", None)
        expires_ms = 0
        if isinstance(expires, datetime):
            expires_ms = int(expires.timestamp() * 1000)
        duration = int(getattr(aura, "duration", 0) or 0)
        stacks = int(getattr(aura, "stacks", 1) or 1)
        value = int(getattr(aura, "aura_val", stacks) or stacks)
        if expires_ms:
            expires_in = max(0, expires_ms - now_ms)
        elif duration > 0:
            applied = getattr(aura, "applied_time", None)
            base = int(applied.timestamp() * 1000) if isinstance(applied, datetime) else now_ms
            expires_ms = base + duration * 1000
            expires_in = max(0, expires_ms - now_ms)
        else:
            expires_in = 0
        return {
            "name": _display_name(raw_name) or "Aura",
            "rawName": raw_name,
            "type": str(getattr(aura, "aura_type", "") or ""),
            "icon": str(getattr(aura, "icon", "") or ""),
            "duration": duration,
            "stacks": stacks,
            "value": value,
            "source": str(getattr(aura, "source_spell", "") or ""),
            "expiresAt": expires_ms,
            "expiresInMs": expires_in,
            "permanent": duration <= 0 and expires_ms == 0,
        }
    except Exception:
        return None


class Tab:
    def __init__(self, manager, tab_id, profile, script_entry):
        self.manager = manager
        self.id = tab_id
        self.profile_id = profile.get("id", "")
        self._slavery = profile.get("_slavery") or None
        self.profile = {k: v for k, v in profile.items() if not str(k).startswith("_")}
        self.script_id = script_entry["id"]
        self.script_name = script_entry.get("name") or self.script_id
        self.name = profile.get("name") or profile.get("username") or "Player"
        self.username = profile.get("username") or ""
        self.server = profile.get("server") or ""
        self.slavery_group_id = ""
        self.slavery_group_name = ""
        self.slavery_slave_id = ""
        if self._slavery:
            self.slavery_group_id = self._slavery.get("groupId") or ""
            self.slavery_group_name = self._slavery.get("groupName") or ""
            self.slavery_slave_id = self._slavery.get("slaveId") or ""
        self._lock = threading.RLock()
        self._status = "Ready"
        self._detail = ""
        self._error = ""
        self._status_since = time.time()
        self._started_at = 0.0
        self._ended_at = 0.0
        self._restart_attempt = 0
        self._staff_detected = False
        self._stop_requested = False
        self._stop_event = threading.Event()
        self._thread = None
        self._loop = None
        self._bot = None
        self._logs = []
        self._log_seq = 0
        self._log_gen = 0
        self._truncated = False
        self.max_lines = manager.log_lines
        self._router = manager.router

    def _set_status(self, status, detail=None):
        with self._lock:
            self._status = status
            if detail is not None:
                self._detail = detail

    def status(self):
        with self._lock:
            return self._status

    def is_active(self):
        return self.status() in ACTIVE_STATUSES and self._thread is not None and self._thread.is_alive()

    def feed_line(self, raw):
        parsed = parse_line(raw)
        if not parsed:
            return
        now = time.time()
        with self._lock:
            self._log_seq += 1
            entry = {
                "seq": self._log_seq,
                "time": parsed["time"],
                "level": parsed["level"],
                "text": parsed["text"],
            }
            self._logs.append(entry)
            limit = max(50, int(self.max_lines or 2000))
            if len(self._logs) > limit:
                removed = len(self._logs) - limit
                self._logs = self._logs[removed:]
                self._truncated = True
            text = parsed["text"]
            lower = text.lower()
            if "you meet" in lower and "a staff" in lower:
                self._staff_detected = True
                self._status = "Stopped: staff detected"
                self._detail = text
                self._status_since = now
                return
            if self._status == "Paused":
                return
            if "[relogin]" in lower:
                if not self._stop_requested:
                    self._status = "Reconnecting"
                    self._detail = text.replace("[relogin]", "").strip()
                    self._status_since = now
            elif "login " in lower and (lower.startswith("login ") or "login " in lower) and "failed" not in lower:
                if self._status in ("Starting", "Reconnecting"):
                    self._status = "Logging in"
                    self._detail = ""
                    self._status_since = now
            elif "connected to" in lower:
                if self._status in ("Starting", "Logging in", "Reconnecting", "Loading character"):
                    self._status = "Loading character"
                    self._detail = ""
                    self._status_since = now

    def get_logs(self, after=0):
        try:
            after = int(after or 0)
        except Exception:
            after = 0
        with self._lock:
            lines = self._logs
            reset = False
            if after and lines and after < lines[0]["seq"] - 1:
                reset = True
                selected = list(lines)
            else:
                selected = [line for line in lines if line["seq"] > after]
            return {
                "generation": self._log_gen,
                "lines": selected,
                "lastSeq": self._log_seq,
                "firstSeq": lines[0]["seq"] if lines else self._log_seq + 1,
                "count": len(lines),
                "truncated": self._truncated,
                "reset": reset,
                "status": self._status,
            }

    def clear_log(self):
        with self._lock:
            self._logs = []
            self._truncated = False
            self._log_gen += 1

    def _make_bot(self):
        from core.bot import Bot

        profile = self.profile
        room = profile.get("room")
        try:
            room = int(room) if room not in (None, "") else None
        except Exception:
            room = None
        respawn = []
        if profile.get("respawnCell") or profile.get("respawnPad"):
            respawn = [str(profile.get("respawnCell") or ""), str(profile.get("respawnPad") or "")]
        config_json = str(profile.get("scriptConfig") or "").strip()
        if config_json and config_json != "{}":
            os.environ["AQW_SCRIPT_CONFIG"] = config_json
        bot = Bot(
            roomNumber=room,
            itemsDropWhiteList=list(profile.get("whitelist") or []),
            cmdDelay=int(profile.get("cmdDelay") or 1000),
            showLog=bool(profile.get("showLog", True)),
            showDebug=bool(profile.get("showDebug", False)),
            showChat=bool(profile.get("showChat", True)),
            autoRelogin=bool(profile.get("autoRelogin", True)),
            followPlayer=str(profile.get("followPlayer") or ""),
            slavesPlayer=list(profile.get("slaves") or []),
            isScriptable=True,
            farmClass=profile.get("farmClass") or None,
            soloClass=profile.get("soloClass") or None,
            restartOnAFK=bool(profile.get("restartOnAfk", True)),
            autoAdjustSkillDelay=False,
            respawnCellPad=respawn,
            muteSpamWarning=bool(profile.get("muteSpam", True)),
            antiMod=bool(profile.get("antiMod", True)),
        )
        bot.set_login_info(profile.get("username") or "", profile.get("password") or "", profile.get("server") or "Alteon")
        if self._slavery:
            meta = self._slavery
            group = dict(meta.get("group") or {})
            slave = dict(meta.get("slave") or {})
            overrides = slave.get("overrides") or {}
            follow_player = str(overrides.get("followPlayer") or group.get("masterPlayer") or "")
            room_value = overrides.get("room") or group.get("room") or 9099
            try:
                room_value = int(room_value)
            except Exception:
                room_value = 9099
            bot.username = str(slave.get("username") or profile.get("username") or "")
            bot.password = str(slave.get("password") or profile.get("password") or "")
            bot.char_class = str(slave.get("charClass") or "")
            bot.follow_player = follow_player
            bot.default_room_number = room_value
            bot.targets_priority = str(group.get("targetsPriority") or "Defense Drone,Staff of Inversion")
            bot.whitelist = list(group.get("whitelist") or [])
            bot.locked_zones = list(group.get("lockedZones") or [])
            bot.copy_walk = bool(group.get("copyWalk", True))
            bot.auto_zone = str(group.get("autoZone") or "none")
            bot.skills = str(slave.get("skills") or "1,2,3,4")
            bot.taunter = bool(slave.get("taunter", False))
            bot.hp_operator = str(slave.get("hpOperator") or "<")
            bot.hp_threshold = int(slave.get("hpThreshold") or 0)
            bot.hp_skills = str(slave.get("hpSkills") or "")
            bot.mp_operator = str(slave.get("mpOperator") or "<")
            bot.mp_threshold = int(slave.get("mpThreshold") or 0)
            bot.mp_skills = str(slave.get("mpSkills") or "")
            bot.taunt_coordinator = meta.get("coordinator")
            bot.taunt_error = False
            bot.is_paused = False
            bot.is_script_paused = False
            bot.was_paused = False
        return bot

    async def _monitor_bot(self, bot):
        while True:
            try:
                if self._staff_detected:
                    return
                if self.status() == "Paused":
                    await asyncio.sleep(0.2)
                    continue
                if getattr(bot, "is_client_connected", False):
                    if getattr(bot, "is_char_load_complete", False):
                        if self.status() != "Running":
                            self._set_status("Running", "")
                    else:
                        current = self.status()
                        if current in ("Starting", "Logging in", "Reconnecting", "Loading character"):
                            self._set_status("Loading character")
            except Exception:
                pass
            await asyncio.sleep(0.2)

    def _thread_main(self):
        self._router.bind(self)
        try:
            while not self._stop_requested:
                self._loop = asyncio.new_event_loop()
                asyncio.set_event_loop(self._loop)
                self._set_status("Starting", "")
                error = None
                try:
                    module = importlib.import_module(self.script_id)
                    main_fn = getattr(module, "main", None)
                    if not callable(main_fn):
                        raise RuntimeError(f"Script {self.script_id} has no main()")
                    bot = self._make_bot()
                    self._bot = bot
                    self._set_status("Logging in", "")

                    async def runner():
                        monitor = asyncio.create_task(self._monitor_bot(bot))
                        try:
                            await bot.start_bot(main_fn)
                        finally:
                            monitor.cancel()
                            try:
                                await monitor
                            except BaseException:
                                pass

                    self._loop.run_until_complete(runner())
                except BaseException as exc:
                    error = exc
                    try:
                        traceback.print_exc()
                    except Exception:
                        pass
                finally:
                    if self._bot is not None:
                        try:
                            self._bot.stop_bot()
                        except Exception:
                            pass
                    self._bot = None
                    try:
                        if self._loop is not None:
                            tasks = [t for t in asyncio.all_tasks(self._loop) if not t.done()]
                            for task in tasks:
                                task.cancel()
                            if tasks:
                                self._loop.run_until_complete(asyncio.gather(*tasks, return_exceptions=True))
                            self._loop.close()
                    except Exception:
                        pass
                    self._loop = None

                with self._lock:
                    if self._stop_requested:
                        self._status = "Stopped"
                        self._detail = ""
                        self._error = ""
                        self._status_since = time.time()
                        break
                    if self._staff_detected:
                        self._status = "Stopped: staff detected"
                        self._detail = self._detail or "Staff member detected"
                        self._status_since = time.time()
                        break
                    if error is not None:
                        self._status = "Error"
                        self._detail = ""
                        self._error = str(error) or error.__class__.__name__
                        self._status_since = time.time()
                    else:
                        self._status = "Completed"
                        self._detail = ""
                        self._error = ""
                        self._status_since = time.time()
                    profile = self.profile
                    auto_restart = bool(profile.get("autoRestart", True))
                    if not auto_restart:
                        break
                    try:
                        delay = max(1, int(profile.get("autoRestartDelay") or 30))
                    except Exception:
                        delay = 30
                    try:
                        max_attempts = max(0, int(profile.get("autoRestartMax") or 0))
                    except Exception:
                        max_attempts = 0
                    self._restart_attempt += 1
                    if max_attempts and self._restart_attempt > max_attempts:
                        break
                    suffix = f"/{max_attempts}" if max_attempts else ""
                    self._status = "Restarting"
                    self._detail = f"Restarting ({self._restart_attempt}{suffix}) in {delay}s"
                    self._error = ""
                    self._status_since = time.time()
                if self._stop_event.wait(delay):
                    with self._lock:
                        self._status = "Stopped"
                        self._detail = ""
                        self._status_since = time.time()
                    break
        finally:
            with self._lock:
                self._ended_at = time.time()
            self._router.unbind()

    def start(self):
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                return False
            self._stop_requested = False
            self._stop_event.clear()
            self._staff_detected = False
            self._restart_attempt = 0
            self._error = ""
            self._detail = ""
            self._started_at = time.time()
            self._ended_at = 0.0
            self._status = "Starting"
            self._status_since = time.time()
            self._thread = threading.Thread(target=self._thread_main, name=f"tab-{self.id}", daemon=True)
            self._thread.start()
            return True

    def stop(self, join=False):
        with self._lock:
            self._stop_requested = True
            self._stop_event.set()
            alive = self._thread is not None and self._thread.is_alive()
            if alive and self._status not in ("Stopped: staff detected",):
                self._status = "Stopping"
                self._detail = ""
                self._status_since = time.time()
            bot = self._bot
            loop = self._loop
        if alive and bot is not None and loop is not None:
            try:
                loop.call_soon_threadsafe(bot.stop_bot, True)
            except Exception:
                pass
        if join and self._thread is not None:
            self._thread.join(timeout=4.0)

    def restart(self):
        if self._thread is not None and self._thread.is_alive():
            self.stop(join=True)
            if self._thread is not None and self._thread.is_alive():
                return False
        return self.start()

    def pause(self):
        with self._lock:
            if not self._slavery:
                return False
            bot = self._bot
            if bot is None or self._thread is None or not self._thread.is_alive():
                return False
            if self._status in ("Ready", "Stopped", "Completed", "Error", "Stopped: staff detected", "Stopping"):
                return False
            bot.is_paused = True
            bot.is_script_paused = True
            if self._status != "Paused":
                self._status = "Paused"
                self._detail = ""
                self._status_since = time.time()
            return True

    def resume(self):
        with self._lock:
            if not self._slavery:
                return False
            bot = self._bot
            if self._status != "Paused" or bot is None:
                return False
            bot.is_paused = False
            bot.is_script_paused = False
            self._detail = ""
            if getattr(bot, "is_client_connected", False):
                if getattr(bot, "is_char_load_complete", False):
                    self._status = "Running"
                else:
                    self._status = "Loading character"
            else:
                self._status = "Starting"
            self._status_since = time.time()
            return True

    def _telemetry(self):
        with self._lock:
            bot = self._bot
        offline = {
            "online": False,
            "hp": 0,
            "maxHp": 0,
            "mp": 0,
            "maxMp": 0,
            "map": "",
            "cell": "",
            "pad": "",
            "deaths": 0,
            "level": 0,
            "gold": 0,
            "inventoryCount": 0,
            "bankCount": 0,
            "tempInventoryCount": 0,
            "auraCount": 0,
            "monsterAuraCount": 0,
            "bankLoaded": False,
            "equipment": [],
            "monsters": [],
            "monsterAlive": 0,
            "monsterTotal": 0,
            "skills": {"cdrPct": 0, "manaMultiplier": 1.0, "skills": []},
        }
        if bot is None or not getattr(bot, "is_client_connected", False):
            return offline
        try:
            player = bot.player
            inventory = list(getattr(player, "INVENTORY", []) or [])
            bank = list(getattr(player, "BANK", []) or [])
            temp = list(getattr(player, "TEMPINVENTORY", []) or [])
            player_auras = list(getattr(player, "AURAS", []) or [])
            data = {
                "online": True,
                "hp": int(getattr(player, "CURRENT_HP", 0) or 0),
                "maxHp": int(getattr(player, "MAX_HP", 0) or 0),
                "mp": int(getattr(player, "MANA", 0) or 0),
                "maxMp": int(getattr(player, "MAX_MP", 0) or 0),
                "map": str(getattr(bot, "strMapName", "") or ""),
                "cell": str(getattr(player, "CELL", "") or ""),
                "pad": str(getattr(player, "PAD", "") or ""),
                "deaths": int(getattr(bot, "deaths", 0) or 0),
                "level": int(getattr(player, "LEVEL", 0) or 0),
                "gold": int(getattr(player, "GOLD", 0) or 0),
                "inventoryCount": len(inventory),
                "bankCount": len(bank),
                "tempInventoryCount": len(temp),
                "auraCount": len(player_auras),
                "monsterAuraCount": 0,
                "bankLoaded": bool(getattr(player, "bank_load_finished", False)),
                "equipment": [],
                "monsters": [],
                "monsterAlive": 0,
                "monsterTotal": 0,
                "skills": {"cdrPct": 0, "manaMultiplier": 1.0, "skills": []},
            }
            slot_order = {"Class": 0, "Weapon": 1, "Armor": 2, "Helm": 3, "Cape": 4, "Pet": 5}
            equipment = []
            for item in inventory:
                try:
                    if not (getattr(item, "is_equipped", False) or getattr(item, "is_weared", False)):
                        continue
                    enhancement = None
                    try:
                        enhancement = item.enhancement_name
                    except Exception:
                        enhancement = None
                    equipment.append({
                        "slot": str(getattr(item, "slot", "Other") or "Other"),
                        "name": str(getattr(item, "s_name", "") or getattr(item, "item_name", "") or "Unknown"),
                        "enhancement": enhancement,
                        "enhancementLevel": int(getattr(item, "enh_level", 0) or 0),
                        "rarity": int(getattr(item, "enh_rarity", 0) or 0),
                        "level": int(getattr(item, "level", 0) or 0),
                    })
                except Exception:
                    continue
            equipment.sort(key=lambda entry: (slot_order.get(entry["slot"], 9), entry["slot"]))
            data["equipment"] = equipment
            try:
                last_target = getattr(player, "last_target", None)
                last_target_id = str(getattr(last_target, "mon_map_id", "")) if last_target else ""
            except Exception:
                last_target_id = ""
            monsters = []
            total_monster_auras = 0
            for mon in list(getattr(bot, "monsters", []) or [])[:60]:
                try:
                    alive = bool(getattr(mon, "is_alive", False))
                    aura_list = list(getattr(mon, "AURAS", []) or [])
                    total_monster_auras += len(aura_list)
                    monsters.append({
                        "name": str(getattr(mon, "mon_name", "") or "Monster"),
                        "id": str(getattr(mon, "mon_map_id", "") or ""),
                        "monId": str(getattr(mon, "mon_id", "") or ""),
                        "hp": int(getattr(mon, "current_hp", 0) or 0),
                        "maxHp": int(getattr(mon, "max_hp", 0) or 0),
                        "alive": alive,
                        "cell": str(getattr(mon, "frame", "") or ""),
                        "auras": len(aura_list),
                        "target": bool(last_target_id and str(getattr(mon, "mon_map_id", "")) == last_target_id),
                    })
                except Exception:
                    continue
            data["monsters"] = monsters
            data["monsterAlive"] = sum(1 for m in monsters if m["alive"])
            data["monsterTotal"] = len(monsters)
            data["monsterAuraCount"] = total_monster_auras
            try:
                stats = getattr(player, "STATS", None)
                cdr = float(getattr(stats, "cooldown_reduction", 0.0) or 0.0) if stats is not None else min(float(getattr(player, "CDREDUCTION", 0.0) or 0.0), 0.5)
                mana_mult = float(getattr(stats, "mana_cost_multiplier", 1.0) or 1.0) if stats is not None else float(getattr(player, "ManaCost", 1.0) or 1.0)
                skills_out = []
                for idx, skill in enumerate(list(getattr(player, "SKILLS", []) or [])):
                    try:
                        if isinstance(skill, dict):
                            name = str(skill.get("nam") or "")
                            typ = str(skill.get("typ") or "")
                            target = str(skill.get("tgt") or "")
                            mana = int(skill.get("mp") or 0)
                            base_cd = int(skill.get("cd") or 0)
                        else:
                            name = str(getattr(skill, "name", "") or "")
                            typ = str(getattr(skill, "type", "") or "")
                            target = str(getattr(skill, "target", "") or "")
                            mana = int(getattr(skill, "mana", 0) or 0)
                            base_cd = int(getattr(skill, "cooldown_ms", 0) or 0)
                        if hasattr(skill, "effective_cooldown_ms"):
                            eff_cd = float(skill.effective_cooldown_ms(cdr))
                        else:
                            eff_cd = base_cd * (1.0 - max(0.0, min(cdr, 0.5)))
                        if hasattr(skill, "ready_in_ms"):
                            ready_in = float(skill.ready_in_ms())
                        else:
                            next_use = skill.get("nextUse") if isinstance(skill, dict) else getattr(skill, "next_use", None)
                            if isinstance(next_use, datetime):
                                ready_in = max(0.0, (next_use - datetime.now()).total_seconds() * 1000.0)
                            else:
                                ready_in = 0.0
                        ready = ready_in <= 0.0
                        skills_out.append({
                            "slot": idx,
                            "name": name or f"Slot {idx}",
                            "type": typ,
                            "target": target,
                            "mana": mana,
                            "cooldownMs": base_cd,
                            "effectiveMs": round(eff_cd),
                            "readyInMs": round(ready_in),
                            "ready": ready,
                        })
                    except Exception:
                        continue
                data["skills"] = {
                    "cdrPct": round(cdr * 100.0, 1),
                    "manaMultiplier": mana_mult,
                    "skills": skills_out,
                }
            except Exception:
                pass
            return data
        except Exception:
            return offline

    def details(self, kind):
        with self._lock:
            bot = self._bot
            now_ms = int(time.time() * 1000)
        empty = {"online": False, "kind": kind}
        if bot is None or not getattr(bot, "is_client_connected", False):
            if kind in ("inventory", "bank", "temp"):
                empty["items"] = []
            else:
                empty["self"] = []
                empty["monsters"] = []
            return empty
        try:
            player = bot.player
        except Exception:
            if kind in ("inventory", "bank", "temp"):
                empty["items"] = []
            else:
                empty["self"] = []
                empty["monsters"] = []
            return empty
        if kind in ("inventory", "bank", "temp"):
            if kind == "inventory":
                source = list(getattr(player, "INVENTORY", []) or [])
            elif kind == "bank":
                source = list(getattr(player, "BANK", []) or [])
            else:
                source = list(getattr(player, "TEMPINVENTORY", []) or [])
            items = []
            for item in source:
                data = serialize_item(item)
                if data is not None:
                    items.append(data)
            return {
                "online": True,
                "kind": kind,
                "items": items,
                "count": len(items),
                "gold": int(getattr(player, "GOLD", 0) or 0),
                "bankLoaded": bool(getattr(player, "bank_load_finished", False)),
            }
        if kind == "auras":
            self_auras = []
            for aura in list(getattr(player, "AURAS", []) or []):
                data = serialize_aura(aura, now_ms)
                if data is not None:
                    self_auras.append(data)
            monster_groups = []
            for mon in list(getattr(bot, "monsters", []) or [])[:80]:
                mon_auras = []
                for aura in list(getattr(mon, "AURAS", []) or []):
                    data = serialize_aura(aura, now_ms)
                    if data is not None:
                        mon_auras.append(data)
                if not mon_auras:
                    continue
                monster_groups.append({
                    "id": str(getattr(mon, "mon_map_id", "") or uuid.uuid4().hex[:8]),
                    "monsterId": str(getattr(mon, "mon_id", "") or ""),
                    "name": str(getattr(mon, "mon_name", "") or "Monster"),
                    "alive": bool(getattr(mon, "is_alive", False)),
                    "hp": int(getattr(mon, "current_hp", 0) or 0),
                    "maxHp": int(getattr(mon, "max_hp", 0) or 0),
                    "auras": mon_auras,
                })
            return {
                "online": True,
                "kind": "auras",
                "self": self_auras,
                "monsters": monster_groups,
                "selfCount": len(self_auras),
                "monsterCount": sum(len(group["auras"]) for group in monster_groups),
            }
        return empty

    def update_config(self, profile=None, script_entry=None):
        with self._lock:
            if profile:
                merged = dict(self.profile)
                merged.update(profile)
                self.profile = merged
                self.name = merged.get("name") or merged.get("username") or self.name
                self.username = merged.get("username") or self.username
                self.server = merged.get("server") or self.server
            if script_entry:
                self.script_id = script_entry.get("id") or self.script_id
                self.script_name = script_entry.get("name") or self.script_id

    def summary(self):
        with self._lock:
            status = self._status
            detail = self._detail
            error = self._error
            started = self._started_at
            ended = self._ended_at
            attempt = self._restart_attempt
            staff = self._staff_detected
            log_count = len(self._logs)
            log_seq = self._log_seq
            log_gen = self._log_gen
            truncated = self._truncated
            profile = dict(self.profile)
            active = self._thread is not None and self._thread.is_alive()
            bot = self._bot
            slavery = None
            if self._slavery:
                coord = self._slavery.get("coordinator")
                snap = coord.snapshot() if coord is not None and hasattr(coord, "snapshot") else {}
                username = self.username or ""
                is_current = bool(snap.get("activeTaunter") and str(snap.get("activeTaunter")).lower() == username.lower())
                paused = status == "Paused" or bool(
                    bot is not None and (getattr(bot, "is_paused", False) or getattr(bot, "is_script_paused", False))
                )
                slavery = {
                    "groupId": self.slavery_group_id,
                    "groupName": self.slavery_group_name,
                    "slaveId": self.slavery_slave_id,
                    "taunter": bool((self._slavery.get("slave") or {}).get("taunter", False)),
                    "activeTaunter": snap.get("activeTaunter") or "",
                    "isActiveTaunter": is_current,
                    "tauntError": bool(bot is not None and getattr(bot, "taunt_error", False)),
                    "paused": paused,
                    "taunters": snap.get("taunters") or [],
                }
        if active and started:
            elapsed = max(0.0, time.time() - started)
        elif started and ended:
            elapsed = max(0.0, ended - started)
        else:
            elapsed = 0.0
        return {
            "id": self.id,
            "profileId": self.profile_id,
            "name": self.name,
            "username": self.username,
            "server": self.server,
            "scriptId": self.script_id,
            "scriptName": self.script_name,
            "status": status,
            "detail": detail,
            "error": error,
            "startedAt": int(started * 1000) if started else 0,
            "elapsedSec": int(elapsed),
            "restartAttempt": attempt,
            "staffDetected": staff,
            "logCount": log_count,
            "logSeq": log_seq,
            "logGen": log_gen,
            "logTruncated": truncated,
            "profile": profile,
            "slavery": slavery,
            "telemetry": self._telemetry(),
        }


class SessionManager:
    def __init__(self, data_dir, engine_root, store, script_manager, router):
        self.data_dir = Path(data_dir)
        self.engine_root = Path(engine_root) if engine_root else None
        self.store = store
        self.scripts = script_manager
        self.router = router
        self._lock = threading.RLock()
        self._tabs = {}
        self._order = []
        self._coordinators = {}
        self.log_lines = int(store.raw_settings().get("logLines") or 2000)
        self._prepare_paths()

    def _prepare_paths(self):
        scripts_root = str(self.scripts.scripts_dir)
        if scripts_root in sys.path:
            sys.path.remove(scripts_root)
        sys.path.insert(0, scripts_root)
        if self.engine_root and (self.engine_root / "core").is_dir():
            root = str(self.engine_root)
            if root in sys.path:
                sys.path.remove(root)
            sys.path.insert(1, root)

    def set_log_lines(self, value):
        try:
            value = int(value)
        except Exception:
            value = 2000
        self.log_lines = max(50, min(10000, value))
        with self._lock:
            for tab in self._tabs.values():
                tab.max_lines = self.log_lines
                with tab._lock:
                    if len(tab._logs) > self.log_lines:
                        removed = len(tab._logs) - self.log_lines
                        tab._logs = tab._logs[removed:]
                        tab._truncated = True

    def list_tabs(self):
        with self._lock:
            return [self._tabs[tab_id] for tab_id in self._order if tab_id in self._tabs]

    def get_tab(self, tab_id):
        with self._lock:
            return self._tabs.get(tab_id)

    def summaries(self):
        return [tab.summary() for tab in self.list_tabs()]

    def coordinator_for_group(self, group_id):
        with self._lock:
            if group_id not in self._coordinators:
                self._coordinators[group_id] = TauntCoordinator()
            return self._coordinators[group_id]

    def find_slavery_tab(self, group_id, slave_id):
        with self._lock:
            for tab in self._tabs.values():
                if tab.slavery_group_id == group_id and tab.slavery_slave_id == slave_id:
                    return tab
        return None

    def create_tab(self, profile, script_id, start=True):
        script_entry = self.scripts.get_script(script_id)
        if not script_entry:
            raise ValueError("Script not found")
        if script_entry.get("slavery"):
            raise ValueError("Slavery Slave is launched from the Slavery workspace")
        return self._create_tab(profile, script_entry, start=start, touch=True)

    def _create_tab(self, profile, script_entry, start=True, touch=True):
        with self._lock:
            max_tabs = int(self.store.raw_settings().get("maxTabs") or 4)
            if len(self._tabs) >= max_tabs:
                raise ValueError(f"Tab limit reached ({max_tabs})")
            tab_id = uuid.uuid4().hex[:8]
            tab = Tab(self, tab_id, profile, script_entry)
            self._tabs[tab_id] = tab
            self._order.append(tab_id)
        if touch:
            self.store.touch_script(script_entry["id"])
            if profile.get("id"):
                self.store.touch_profile(profile["id"])
        if start:
            tab.start()
        return tab

    def _slavery_profile(self, group, slave, coordinator):
        overrides = slave.get("overrides") or {}
        server = str(overrides.get("server") or group.get("server") or "Alteon")
        room_value = overrides.get("room") or group.get("room") or 9099
        try:
            room_value = int(room_value)
        except Exception:
            room_value = 9099
        follow_player = str(overrides.get("followPlayer") or group.get("masterPlayer") or "")
        username = str(slave.get("username") or "").strip()
        profile = {
            "id": "",
            "name": username or "Slave",
            "username": username,
            "password": str(slave.get("password") or ""),
            "server": server,
            "room": room_value,
            "script": "bot.slavery.bot_slave",
            "farmClass": str(slave.get("charClass") or ""),
            "soloClass": "",
            "whitelist": list(group.get("whitelist") or []),
            "cmdDelay": 500,
            "showLog": True,
            "showDebug": False,
            "showChat": True,
            "autoRelogin": bool(group.get("autoRelogin", True)),
            "autoRestart": bool(group.get("autoRestart", True)),
            "autoRestartDelay": int(group.get("autoRestartDelay") or 30),
            "autoRestartMax": int(group.get("autoRestartMax") or 0),
            "restartOnAfk": True,
            "antiMod": bool(group.get("antiMod", True)),
            "muteSpam": True,
            "followPlayer": follow_player,
            "slaves": [],
            "respawnCell": "",
            "respawnPad": "",
            "scriptConfig": "{}",
            "_slavery": {
                "groupId": group.get("id") or "",
                "groupName": group.get("name") or "Slavery group",
                "slaveId": slave.get("id") or "",
                "group": dict(group),
                "slave": dict(slave),
                "coordinator": coordinator,
            },
        }
        return profile

    def create_slavery_tab(self, group, slave_id, start=True):
        group = group or {}
        slave = None
        for item in group.get("slaves") or []:
            if item.get("id") == slave_id:
                slave = item
                break
        if not slave:
            raise ValueError("Slave not found")
        if not str(slave.get("username") or "").strip() or not str(slave.get("password") or ""):
            raise ValueError("Slave username and password are required")
        existing = self.find_slavery_tab(group.get("id"), slave.get("id"))
        if existing:
            if start and not existing.is_active():
                status = existing.status()
                if status in ("Stopped", "Completed", "Error", "Ready", "Stopped: staff detected"):
                    existing.start()
            return existing, True
        coordinator = self.coordinator_for_group(group.get("id"))
        profile = self._slavery_profile(group, slave, coordinator)
        script_entry = self.scripts.get_script("bot.slavery.bot_slave") or {
            "id": "bot.slavery.bot_slave",
            "name": "Slavery Slave",
            "slavery": True,
        }
        tab = self._create_tab(profile, script_entry, start=start, touch=False)
        return tab, False

    def close_tabs_for_slave(self, group_id, slave_id):
        targets = []
        with self._lock:
            for tab in self._tabs.values():
                if tab.slavery_group_id == group_id and tab.slavery_slave_id == slave_id:
                    targets.append(tab.id)
        for tab_id in targets:
            self.close_tab(tab_id)
        return len(targets)

    def close_tabs_for_group(self, group_id):
        targets = []
        with self._lock:
            for tab in self._tabs.values():
                if tab.slavery_group_id == group_id:
                    targets.append(tab.id)
        for tab_id in targets:
            self.close_tab(tab_id)
        return len(targets)

    def close_tab(self, tab_id):
        with self._lock:
            tab = self._tabs.pop(tab_id, None)
            if tab_id in self._order:
                self._order.remove(tab_id)
        if tab:
            tab.stop(join=True)
            return True
        return False

    def stop_all(self):
        for tab in self.list_tabs():
            tab.stop(join=False)

    def close_all(self):
        for tab in self.list_tabs():
            tab.stop(join=False)
        for tab in self.list_tabs():
            if tab._thread is not None:
                tab._thread.join(timeout=2.0)
        with self._lock:
            self._tabs.clear()
            self._order.clear()
            self._coordinators.clear()
