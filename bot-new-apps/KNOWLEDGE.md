# AQW Bot New App — Implementation Knowledge

> Companion document: [`PRD.md`](./PRD.md) (UI/UX feature spec for mockups).
>
> This file is the technical contract for a **new, clean app** built in
> `bot-new-apps/`. The Python engine in this repository (`core/`, `model/`,
> `commands/`, `templates/`, `handlers/`, `abstracts/`, `bot/`) stays the single
> source of truth. The app is a **UI + process/log/config shell** around it.
>
> Nothing from any previous Android attempt is reused.

---

## 1. Scope and goals

Build a new app shell for the existing AQW Python bot that:

1. Compiles/runs on multiple platforms; **Android is the first target**.
2. Runs the existing Python engine and existing script-mode bots (`bot/**`).
3. Manages **saved player profiles** (login, server, farm class, solo class,
   drop whitelist, toggles).
4. Supports **multi-tab sessions** — open, run, and close independent bot tabs.
5. Fetches/updates scripts from this GitHub repository with an **Update Scripts**
   action, so new scripts do not require an app release.
6. Streams **logs** (engine + script output) live per tab.
7. Exposes the bot behaviours already implemented by the engine: server
   selection/login, auto-relogin, auto-restart, death/respawn, quest handlers,
   anti-mod, chat/debug toggles, party/follow options.

Non-goals for v1: replacing the Python engine, re-implementing the game protocol
in the UI language, iOS/Web builds, in-app script authoring, queue-mode
(`bot_cmds/`) UI (script mode only unless added later).

---

## 2. Architecture at a glance

```
┌────────────────────────────────────────────────────────────────┐
│  UI: HTML + CSS + JavaScript (single web frontend bundle)      │
│  Screens: Tabs workspace, Scripts, Profiles, Settings          │
│  State: tab list, profiles, settings, per-tab log buffers      │
└───────────────────────────┬────────────────────────────────────┘
                            │ Bridge API (JSON-RPC-ish methods + events)
┌───────────────────────────▼────────────────────────────────────┐
│  Shell adapter (per platform)                                  │
│  Android: Capacitor shell + native plugin → embedded Python    │
│  Desktop (later): Tauri v2 or Electron → Python sidecar        │
└───────────────────────────┬────────────────────────────────────┘
                            │ same bridge contract on every platform
┌───────────────────────────▼────────────────────────────────────┐
│  Python app layer (new code in bot-new-apps/)                  │
│  - Session manager: 1 thread + 1 asyncio loop per tab          │
│  - Thread-aware stdout/stderr router (per tabId)               │
│  - Script loader (importlib from writable scripts dir)         │
│  - Script update manager (GitHub download, verify, swap)       │
│  - Config/state store (JSON on app-private storage)            │
└───────────────────────────┬────────────────────────────────────┘
                            │ direct Python imports
┌───────────────────────────▼────────────────────────────────────┐
│  Existing engine (bundled read-only from this repo)            │
│  core/ model/ commands/ templates/ handlers/ abstracts/        │
│  Downloaded scripts (writable): bot/** + registry jsonl        │
└────────────────────────────────────────────────────────────────┘
```

**Two layers of failure handling** (keep both):

| Layer | Owner | Behaviour |
|---|---|---|
| Relogin inside one run | Engine `Bot.start_bot()` | Reconnects after socket/login loss while `autoRelogin=True`; delay starts at `RELOGIN_DELAY_S=35s` and grows (`RELOGIN_MAX_DELAY_S=300s`); `RELOGIN_MAX_ATTEMPTS=0` means unlimited |
| Restart after run ends | App supervisor per tab | If run ended (`bot.stop_reason != "stopped"`) and `autoRestart=True`, start the same tab again after `autoRestartDelaySec`, up to `autoRestartMaxAttempts`. Existing configs in the repo already expose `auto_restart` / `auto_restart_delay`; this is the app-layer responsibility described in engine comments. |

---

## 3. Recommended stack (fresh design)

### Recommendation

- **UI:** **plain HTML + CSS + JavaScript** (no framework required; a small
  helper lib is optional), bundled as one static frontend directory `ui/`.
  Works in any WebView, so it is portable to every shell.
- **Android shell:** **Capacitor** Android host + a custom native plugin.
  Python engine embedded in-process via **Chaquopy** (CPython for Android).
  The HTML/CSS/JS UI talks to a single JS bridge (typed wrapper around
  `window.AqwBridge`); the native plugin forwards calls to the Python app layer
  and pushes Python events back to JS.
- **Desktop later:** the **same HTML/CSS/JS UI**, wrapped in **Tauri v2 (Rust)**
  (or Electron if preferred), with Python as a bundled sidecar process
  (PyInstaller/PyOxidizer or embedded CPython). Same bridge contract over
  stdin/stdout or localhost JSON-RPC.
- **Web preview:** the same HTML/CSS/JS UI can open directly in a browser with a
  mock bridge (useful for UI mockups/design review; not a production target).
- **Engine source:** bundled inside the app (read-only). Scripts (`bot/**`):
  downloaded/updated from GitHub into writable app storage.

Why this combination:

| Option | Android Python | Cross-platform UI reuse | Verdict |
|---|---|---|---|
| **HTML/CSS/JS + Capacitor + Chaquopy (Android) / Tauri sidecar (desktop)** | In-process CPython via Chaquopy | Same HTML/CSS/JS UI everywhere | **Recommended** |
| React/React Native + native Python bridge | Needs custom native module | Good | More build tooling than needed for a small app |
| Flutter + Python plugin | Needs custom plugin | Good | Fine alternative, but HTML/CSS/JS is simpler and requested |
| Tauri v2 mobile only | Python still needs native embedding | Shared HTML/CSS/JS UI | Android Python embedding is still the hard part; use Capacitor/Chaquopy glue for Android first |
| Pure Python UI (Kivy/BeeWare) | Native | Single language | Not chosen — weaker modern UI ecosystem/mockup workflow |

The bridge contract and PRD are intentionally **UI-framework agnostic**. If the
shell changes later, only the adapter changes; the Python layer, config schema,
update flow, and feature spec remain valid.

### Build risks to validate early

1. **Python 3.12 on Android:** the engine requires **Python 3.12+**
   (`AGENTS.md`; one bot file uses a backslash inside an f-string, legal from
   3.12). Confirm the chosen Chaquopy version supports Python 3.12 before
   building screens on top. If not, choose an embedding path that does (or make
   an explicit compatibility decision — do not silently ship 3.11 and assume
   scripts work).
2. **Chaquopy + Capacitor Gradle integration:** verify the Android project can
   host Chaquopy alongside Capacitor's module and that the JS↔Kotlin↔Python
   bridge works on device. This is a spike task in Phase 0.
3. **APK size / ABI:** CPython + `requests` + `certifi` + scripts add weight;
   measure and consider ABI splits.
4. Required third-party runtime deps on Android: `requests`, `colorama`,
   `certifi` (and `python-dotenv` only if scripts use it). Do **not** bundle
   `pywebview`, `bottle`, `Pillow` — those belong to desktop GUIs only.

---

## 4. Folder layout for this workstream

```
bot-new-apps/
├── KNOWLEDGE.md      # this file — implementation contract
├── PRD.md            # UI/UX feature spec for mockups
└── (future)          # app source tree goes here, e.g.
                      #   ui/                 HTML + CSS + JavaScript frontend
                      #   android/            Capacitor Android host + native plugin
                      #   python-bridge/      new Python app layer (session mgr, updater)
                      #   desktop/            Tauri wrapper (later)
                      #   scripts-manifest/   scripts.json catalog
```

Nothing from the existing repo is moved. `bot/`, `core/`, etc. remain the
engine. The future app consumes them.

---

## 5. Engine contract

### 5.1 Creating and running a bot session

```python
from core.bot import Bot
import asyncio, importlib

bot = Bot(
    roomNumber=profile.room_number,
    itemsDropWhiteList=profile.whitelist,
    cmdDelay=profile.cmd_delay_ms,
    showLog=profile.show_log,
    showDebug=profile.show_debug,
    showChat=profile.show_chat,
    autoRelogin=profile.auto_relogin,
    followPlayer=profile.follow_player,
    slavesPlayer=profile.slaves_player,
    isScriptable=True,
    farmClass=profile.farm_class,
    soloClass=profile.solo_class,
    restartOnAFK=profile.restart_on_afk,
    autoAdjustSkillDelay=False,
    respawnCellPad=profile.respawn_cell_pad,
    muteSpamWarning=profile.mute_spam_warning,
    antiMod=profile.anti_mod,
)
bot.set_login_info(profile.username, profile.password, profile.server)

module = importlib.import_module(profile.script_id)   # e.g. "bot.ultra.ultra_warden"
asyncio.run(bot.start_bot(module.main))
```

### 5.2 `Bot(...)` arguments the app must expose

| Arg | Type / default | UI meaning |
|---|---|---|
| `roomNumber` | int / `None` | Private room number (default room appended to map). |
| `itemsDropWhiteList` | list[str] / `[]` | Auto-loot whitelist. Without it drops are ignored. |
| `cmdDelay` | int ms / `1000` | Queue-mode delay; advanced/harmless in script mode. |
| `showLog` | bool / `True` | Gates `bot.log()` lines. |
| `showDebug` | bool / `False` | Gates `bot.debug()` verbose lines. |
| `showChat` | bool / `True` | Gates chat packets printed to log. |
| `autoRelogin` | bool / `False` | Engine relogin loop on disconnect; profiles should default `true`. |
| `followPlayer` | str / `""` | Master account for slave/follow scripts. |
| `slavesPlayer` | list[str] / `[]` | Slave usernames for party invite scripts. |
| `isScriptable` | bool / `False` | **Must be `True`** for script-mode bots. |
| `farmClass` | str / `None` | Class equipped for normal farming (`cmd.get_farm_class()`). |
| `soloClass` | str / `None` | Class equipped for solo steps (`cmd.get_solo_class()`). |
| `restartOnAFK` | bool / `True` | Engine behaviour for queue mode AFK; keep as advanced toggle. |
| `autoAdjustSkillDelay` | bool / `False` | Server "too soon" adaptation. |
| `respawnCellPad` | list[str] / `[]` | `[cell, pad]` used by death handler after respawn. |
| `muteSpamWarning` | bool / `False` | Suppress repeated warning spam. |
| `antiMod` | bool / `True` | Stop + disable relogin when a staff player (`access >= 30`) is detected. |

### 5.3 Script mode lifecycle (`Bot.start_bot(main)`)

1. `set_login_info(username, password, server)` — stored only.
2. `start_bot(main)` loops sessions:
   - `Player.login()` HTTP POST `https://game.aq.com/game/api/login/now?` →
     token, user id, member flag, `SERVERS` list (`sName`, `sIP`, `iPort`).
   - `Bot.login()` calls `player.getServerInfo(server)` (case-insensitive
     match on `sName`); unknown server yields `["", 0]` and connection fails.
   - TCP socket + Flash policy handshake; XML/JSON/zone packet handling.
   - Waits for `is_char_load_complete` (`loadInventoryBig`) and bank fetch.
   - Starts background tasks (auto quest registration, death handler, aggro).
   - Calls `await main(cmd)` where `cmd: Command`.
   - When `main` returns → `stop_bot()` → script finished; `stop_reason =
     "completed"`. Long-running scripts use `while cmd.is_still_connected():`
     or `await cmd.sleep(...)` and only return on disconnect/stop.
3. If a session fails/drops and `autoRelogin=True`, `start_bot` sleeps
   `min(RELOGIN_DELAY_S * attempts, max(35, 300))` seconds and retries.
4. `bot.stop_bot(user_triggered=True)` sets `stop_requested`, disables
   auto-relogin, sets `stop_reason="stopped"`, cancels reader/aggro/watch tasks
   and closes the socket.

`bot.stop_reason` values after `start_bot` returns (useful for UI state):
`completed`, `stopped`, `connection-lost`, `failed`, `gave-up`, or `""` while
still running.

### 5.4 Script mode contract (must be preserved by the loader)

- Script module must expose `async def main(cmd: Command)` (legacy
  `main(bot: Bot)` is resolved by engine `_resolve_script_arg()`; script id is
  an importable dotted module path relative to the scripts root).
- **`main` returning = bot stops.** The app must not treat that as a crash.
- Scripts import engine modules (`from core.command import Command`,
  `from templates.hunt import hunt_item`, `from bot.<folder>...`) so both the
  engine root and the writable scripts root must be on `sys.path`, with the
  scripts root's `bot` package importable as `bot.*`.
- Scripts may read sibling modules/assets inside `bot/`; download/update must
  preserve directory structure.
- Scripts can use environment variables:
  - `AQW_RUN_ID` — party coordination between processes (`bot/ultra/party.py`
    uses marker files under `capture_logs/ultra/<run_id>/party/`). For multiple
    tabs in one app process, choose one run id per party/tab group. For solo
    tabs leaving it unset disables party barriers (as designed).
  - Optional telemetry `AQW_TELEMETRY=1` (off by default).
- Runtime files (daily ledger `daily_state_<username>.json`, `logs/`,
  `capture_logs/`) must go to a writable app data directory. Ensure the process
  working directory is writable and persistent on Android. Engine enhancement
  registries `basic_enhancement.jsonl` / `forge_enhancement.jsonl` are resolved
  relative to `model/enhancement.py` (`parents[1]`), so they must ship next to
  the bundled `model/` package (root of the bundled Python tree).
- Some modules are **launchers**, not single-tab `main(cmd)` scripts: e.g.
  `bot/ultra/daily.py`, `bot/ultra/grammiel.py`, `bot/templeshrine/**/bot_temple.py`,
  `bot/slavery/bot_slave.py` manage their own `asyncio.run`/multi-slot/account
  logic. Label these in the catalog and either exclude them from generic
  single-tab launch or provide a dedicated party launcher mode later.

### 5.5 Server selection

- Do not hardcode only one server. Provide:
  1. Static fallback list of common server names (configurable), and
  2. **Fetch servers** action: use `Player().login(username, password)` (HTTP
     only, no game socket) to get `player.SERVERS`, cache names in
     profile/settings.
- A wrong server name does not raise; it makes `connect_client` fail. Validate
  the chosen server against the fetched list where possible and warn in UI.
- Server matching is case-insensitive (`getServerInfo` lowercases both sides).

### 5.6 Background behaviours already inside the engine (do not reimplement)

- **Death/respawn**: `handlers/death_handler.py` waits the countdown, sends
  `resPlayerTimed`, jumps to `respawnCellPad` or the cell where death happened
  (`bot.death_cell_pad`).
- **Quest auto-register**: `handlers/register_quest.py`.
- **Aggro loop**: `handlers/aggro_handler.py` (per bot; stopped with bot).
- **Anti-mod**: staff (`access >= 30`) seen while `antiMod=True` → logs warning,
  `autoRelogin=False`, `stop_bot()`. App supervisor must not auto-restart a tab
  after anti-mod stop; expose status "Stopped: staff detected".
- **Stall/heartbeat/freeze watch**: engine loop (`STALL_SECONDS` 15m,
  `HEARTBEAT_SECONDS` 15m, `LOOP_FREEZE_SECONDS` 60s) reports via `print` →
  must appear in the tab log.
- **Pause flags**: engine has `bot.is_paused` / `bot.is_script_paused`, but only
  scripts that explicitly check them honour pause. v1 exposes Stop / Restart,
  not a promise of universal Pause.

---

## 6. Python bridge layer (new code to write)

Keep all Python-facing operations behind one small module (e.g.
`python-bridge/app_bridge.py`) exposing the same JSON contract on every
platform. Do not depend on UI framework code inside Python.

### 6.1 Methods exposed to the UI

| Method | Params | Returns / events |
|---|---|---|
| `app.ping` | — | `{ok, engineVersion, pythonVersion}` |
| `scripts.update` | `{repo, ref, token?}` | progress events + final `{commit, fileCount, updatedAt}`; atomic swap/rollback |
| `scripts.status` | — | `{installedCommit, updatedAt, count, source}` |
| `scripts.list` | — | catalog entries (see §8.3) |
| `scripts.rollback` | — | restore previous downloaded bundle |
| `servers.list` | `{username, password}` | cached/static list or fresh `Player.login()` server names |
| `session.start` | `tabId, profile, scriptId, overrides` | starts thread/loop; emits status/log events |
| `session.stop` | `tabId, userTriggered=true` | schedules `stop_bot(user_triggered=True)` on the bot loop; joins thread |
| `session.restart` | `tabId` | stop then start same config |
| `session.stopAll` | — | stop every tab (for foreground notification / app exit) |
| `session.snapshot` | `tabId` | current status/telemetry object |
| `config.validate` | profile draft | list of field errors (empty = OK) |

Events pushed from Python to UI (callback or JSON envelope):
- `log` `{tabId, ts, level, text}` — already ANSI-stripped.
- `status` `{tabId, state, ...telemetry}` — on every meaningful transition.
- `update.progress` `{phase, percent, message}`.
- `tab.exited` `{tabId, stopReason, error?}`.

### 6.2 Multi-tab runtime model

- **One Python thread + one dedicated `asyncio` event loop per tab**, matching
  the engine's per-session design. On Android all tabs share one interpreter; on
  desktop a process-per-tab option can be added later without changing the
  bridge API.
- Session manager holds `tabId -> session` record:
  `{thread, loop, bot, module, config, state, startedAt, supervisorStop}`.
- Robust stop: UI/bridge calls from another thread must not call `stop_bot`
  directly on the wrong loop; schedule via `loop.call_soon_threadsafe(...)`.
  Also set a session cancel flag so the supervisor does not restart.
- Restart supervisor lives in the session's outer thread after `asyncio.run()`
  returns: inspect `bot.stop_reason` / error; if `autoRestart` and not
  user-stopped and attempts left, emit `restarting` status, sleep delay, rerun.
- Crash containment: wrap each session thread in `try/except BaseException`,
  log traceback to that tab, emit `error` status. On Android an interpreter
  crash kills the app — avoid `os._exit`, guard native/socket errors.
- Closing a tab: request stop (`user_triggered=True`), wait bounded timeout,
  then detach; remove log buffer when tab is closed.

### 6.3 Log routing (critical)

Engine and scripts write with `print()` and `colorama` globally; Android has one
process-wide `sys.stdout`. Therefore:

1. Install a **thread-aware log redirector** once at Python startup.
2. Map `threading.get_ident() -> tabId` when a session thread starts; tag the
   main/bridge thread as system logs.
3. In `write()`: strip ANSI escape sequences, split into complete lines (buffer
   partial writes), classify level, emit event with `tabId`.
4. Anything printed before a session thread is registered goes to app/system
   log, not into a random tab.
5. Tasks created inside the bot loop run on that loop's thread, but if code
   spawns helper threads, propagate the current tab context (contextvars or an
   explicit thread-local set at task creation) and fall back to a process
   "last active tab" guard only when no context exists.
6. Keep stream `flush()` semantics so `print` never blocks; the UI-side ring
   buffer cap (default 2,000 lines/tab) is enforced in the app layer.

Level classification suggestion: `ERROR` (traceback / `Error:` / `failed` /
`Exception`), `WARN` (`[relogin]`, `warning`, `refused`, `too soon`), `DEBUG`
(verbose engine debug), `CHAT` (chat lines when `showChat`), default `INFO`.
Engine timestamps `[HH:MM:SS]`; add bridge timestamp if missing.

### 6.4 Telemetry snapshot for UI

Read from live `bot` safely (best-effort, guard missing attrs):
- `is_client_connected`, `player.CELL`, `player.PAD`, `bot.strMapName`,
- `player.CURRENT_HP`, `MAX_HP`, `MANA`, `MAX_MP`, `ISDEAD`, `LEVEL`,
- `bot.deaths`, `stop_reason`, relogin state (derived from logs/session flags),
- script progress: logged lines are available in the log stream; optional
  parsed progress later.
- Update snapshot at a throttled cadence (e.g. 1 Hz) while running.

---

## 7. Configuration data model

All config is local JSON in app-private storage, schema-versioned, with
passwords in secure storage (Android Keystore / encrypted storage) — never in
plain exported JSON or logs.

### 7.1 App settings (`settings.json`)

```json
{
  "schemaVersion": 1,
  "scriptSource": {
    "repo": "letsssgoo/aqw-python-new",
    "ref": "apps",
    "path": "bot",
    "hasToken": false,
    "autoCheckOnLaunch": true
  },
  "defaultServer": "Alteon",
  "defaultRoomNumber": 9099,
  "maxTabs": 4,
  "logBufferLines": 2000,
  "theme": "dark",
  "backgroundRun": true,
  "keepScreenOn": true,
  "notifyOnFinish": true
}
```

`ref` is configurable (branch/tag/commit). Do not assume `main`; the app's
script branch may be `apps` or `main`. The updater must accept any ref.

### 7.2 Player profile (`profiles.json` entries)

```json
{
  "id": "prof_01",
  "name": "Main farmer",
  "username": "player1",
  "server": "Alteon",
  "roomNumber": 9099,
  "scriptId": "bot.other.classes.kathool_adept",
  "farmClass": "Legion Revenant",
  "soloClass": "Legion Revenant",
  "whitelist": ["Gem of Nulgath", "Tainted Gem"],
  "autoRelogin": true,
  "autoRestart": true,
  "autoRestartDelaySec": 30,
  "autoRestartMaxAttempts": 3,
  "showLog": true,
  "showDebug": false,
  "showChat": true,
  "muteSpamWarning": true,
  "antiMod": true,
  "restartOnAFK": true,
  "cmdDelayMs": 1000,
  "followPlayer": "",
  "slavesPlayer": [],
  "respawnCellPad": [],
  "scriptConfig": {}
}
```

Mapping to engine is 1:1 in §5.2; `password` is stored separately in secure
storage keyed by profile id. `scriptConfig` holds optional script-specific
overrides (for scripts declared with config fields in the manifest; unknown
keys are passed to the script wrapper via file/env, never to the `Bot` ctor).

Defaults should match safe values: `isScriptable=true`, `autoRelogin=true`,
`antiMod=true`, `showChat=true`, `showLog=true`. `farmClass`/`soloClass` are
plain strings (item names); offer a searchable picker (free text allowed) with
a static class list or manifest hints. `whitelist` is a chip/tag editor.

### 7.3 Tab/session snapshot (persisted UI state)

```json
{
  "tabId": "tab_1",
  "profileId": "prof_01",
  "title": "player1",
  "scriptId": "bot.ultra.ultra_warden",
  "overrides": { "farmClass": null, "soloClass": null },
  "createdAt": 1767225600
}
```

Open tabs may be restored on next launch **stopped** (never auto-run without
user action). Logs are not persisted across app restarts by default.

---

## 8. Script delivery and Update Scripts

### 8.1 What is bundled vs downloaded

| Bundled with app (read-only) | Downloaded to writable app dir |
|---|---|
| `core/`, `model/`, `commands/`, `templates/`, `handlers/`, `abstracts/` | `bot/**` (all script-mode bots + helper packages) |
| `basic_enhancement.jsonl`, `forge_enhancement.jsonl` (next to bundled `model/`) | Optional manifest `scripts.json` (catalog metadata) |
| Bridge/app Python startup files, static engine data | Runtime state (`daily_state_*.json`, `logs/`, `capture_logs/`) in separate data dir |

Rationale: scripts evolve faster than the app; when a script needs a brand-new
engine API the bundled engine lacks, the run fails loudly with a clear
"update the app" message rather than crashing the shell.

### 8.2 Update flow

1. User taps **Update Scripts** (or auto-check on launch if enabled).
2. Resolve current remote commit for `{repo, ref}`:
   `GET https://api.github.com/repos/{repo}/commits/{ref}` (optional token header
   `Authorization: Bearer <token>` for private repos).
3. If commit equals installed commit → "Scripts are up to date".
4. Else download archive for the ref:
   `https://codeload.github.com/{repo}/tar.gz/{ref}` (single request; avoids
   dozens of raw file requests / rate limits). Public repo needs no auth;
   private repo requires token.
5. Extract only allowed paths (`bot/**`, plus `scripts.json` if present) into a
   temp dir inside app storage.
6. Validate: manifest (if present) parses; paths are safe (reject `..`,
   absolute paths, symlinks); required folders exist; `bot/` tree non-empty.
7. Atomic swap: move current scripts dir to `scripts_prev`, move temp to
   `scripts`; on any error restore `scripts_prev`. Keep previous version for
   **Rollback**.
8. Store `installedCommit`, `updatedAt`, `source`; emit done event; refresh
   script list.
9. Offline/no network: show error, keep installed scripts untouched; if nothing
   is installed, show empty state with Retry. Ship a small fallback copy of
   `bot/` with the app (optional but recommended so first launch works offline).

Progress phases for UI: `checking` → `downloading` (percent if content length
known, else indeterminate + bytes) → `extracting` → `validating` → `applying`
→ `done` / `error`.

### 8.3 Script catalog (`scripts.json` manifest, lives in this repo)

Suggested location: `bot-new-apps/scripts.json` (or `bot/scripts.json`) so the
updater can fetch it with the same ref. Shape:

```json
{
  "schemaVersion": 1,
  "scripts": [
    {
      "id": "bot.other.classes.kathool_adept",
      "name": "Kathool Adept",
      "category": "Classes",
      "description": "Unlocks/farms Kathool Adept.",
      "tags": ["solo", "class"],
      "partySize": 1,
      "requiresConfig": false,
      "configFields": [],
      "favorite": false
    }
  ]
}
```

- `id` = importable module path (`BOT_PATH` string, e.g.
  `bot.ultra.ultra_warden`). Must expose `main(cmd)`.
- `category` drives filter chips: Classes, Ultra, Darkon, Legion Revenant,
  Nation, Story, Temple, Potions, Other (manifest decides; UI groups).
- `partySize` (1 = solo; 4 = party; etc.) drives a badge and validation hint.
- `requiresConfig` / `configFields` (optional list of
  `{key,label,type,default,options/help}`) let the profile editor render
  script-specific inputs. Existing scripts have none → UI shows only generic
  fields. Values go into `profile.scriptConfig` and are made available to the
  script (e.g. env `AQW_SCRIPT_CONFIG` JSON file path or module-level override
  wrapper — define once in bridge; scripts opt in later).
- If manifest is missing/stale: fall back to scanning `bot/**/*.py` for files
  that define `async def main` (or legacy `main(bot)`), excluding `__init__.py`
  and helper modules; generate name from filename. Manifest entries always win.
- Special cases to label clearly: multi-slot party runners (`bot/daily.py`,
  `grammiel.py`, `bot_temple.py`, `bot_slave.py`) may start their own
  `asyncio.run`/multi-slot logic and expect 4 accounts/separate processes.
  Show a warning badge ("launcher script — run one tab per slot") or exclude
  from generic single-tab launch until supported. Generic per-tab scripts are
  modules exposing `main(cmd)`.

### 8.4 Security of the update channel

- HTTPS only; verify TLS with bundled `certifi` if needed on Android.
- Optional token stored in secure storage, never logged; settings shows
  `hasToken` only.
- Safe extraction (zip-slip/tar-slip protection), size limits, no executable
  scripts run during extraction/validation.
- Warn user that scripts run arbitrary Python from the configured repo.

---

## 9. Android-specific notes

- **Python embedding**: Chaquopy inside the Capacitor Android project. Verify
  Python 3.12 support and Gradle integration in Phase 0 (see §3 risks).
- **Foreground service**: running tabs need a foreground service with ongoing
  notification ("N tab(s) running", action "Stop all") so Android does not
  freeze/kill background work. Declare the permissions required by the target
  SDK (`FOREGROUND_SERVICE`, notification permission on Android 13+, `INTERNET`,
  `WAKE_LOCK` if needed).
- **Battery optimization**: prompt the user to disable battery optimization /
  allow background activity where OEMs require it, and explain why.
- **Storage**: app-internal `filesDir` for scripts/config/state; no broad
  storage permissions. Script updates and logs stay internal.
- **Lifecycle**: UI may be destroyed/recreated while the service keeps sessions;
  keep the session manager in service/Application scope, not Activity/ViewModel.
  Restore tab state from the manager on reconnect.
- **Network**: raw TCP socket to game servers + HTTPS login/GitHub. Ensure
  `INTERNET` permission.
- **Threading**: bridge calls may run on arbitrary threads; marshal UI events to
  the main thread (Compose/coroutines or React state bridge). Never block the
  Android main thread with login/update/join.
- **ANSI/colorama**: strip ANSI before storing logs; optionally parse color for
  terminal rendering.

---

## 10. Cross-platform path

- Keep the bridge API and event schemas identical across platforms.
- Put the HTML/CSS/JS frontend in `bot-new-apps/ui/`; the platform adapter
  implements the same `bridge.invoke(method, params)` + `bridge.onEvent(cb)`
  interface (`window.AqwBridge`).
- Android adapter: Capacitor native plugin → Chaquopy Python bridge.
- Desktop adapter (later): Tauri v2 Rust commands → Python sidecar over
  JSON-lines stdio; writable scripts dir under platform app data (`~/.aqw_bot`
  or equivalent). Reuse the same updater/manifest and UI.
- Web mock adapter: in-browser fake bridge for design review/tests.
- Future iOS: out of scope; Python embedding/App Store constraints may require
  a different adapter or remote sidecar.

---

## 11. Error handling / edge cases checklist

- Invalid credentials → login fails; surface error in tab log + status, allow
  editing profile; do not tight-loop restarts (respect restart delay/max
  attempts, exponential backoff for login failures).
- Unknown server → explicit validation error before start when possible.
- Script id not installed → prompt "Update scripts" / disable Start.
- Script import error / missing dependency → log traceback, status error, do
  not crash app.
- Script returns normally → status `Completed`, not an error; auto-restart only
  if `autoRestart` is on and policy permits (make the UI copy explicit:
  "Restart when finished or disconnected").
- User stop → never auto-relogin/auto-restart; state `Stopped`.
- Anti-mod stop → no auto-restart; keep log evidence; status explains.
- Closing running tab → confirm, call stop(user_triggered), remove tab.
- App killed / process death → sessions stop; reopen with saved tabs stopped.
- Long logs → ring buffer per tab; prevent UI jank (virtualized list, batch
  updates ~10 Hz max).
- Update while tabs running → allowed (new scripts affect next start only;
  don't hot-swap modules under running sessions); show note in UI.
- Settings/profile file migration: add `schemaVersion`, migrate on load.

---

## 12. Verification checklist before claiming an app feature done

Docs-only now; when code lands:

1. Python bridge unit tests (mock Bot/threads): start/stop, stop scheduling,
   log routing by thread, supervisor no-restart on user stop, update
   extract/swap/rollback with local fixture archive.
2. Engine compile gate still green (`python -m compileall ...` per `AGENTS.md`);
   do not modify engine unless necessary; engine changes stay in the repo and
   are bundled by the app build script.
3. Android build `assembleDebug`; manual smoke: login to real server with one
   account, run a short script, verify logs visible, stop works, relogin after
   network toggle, update scripts from GitHub, multi-tab 2+ accounts, close tab
   stops session, foreground notification.
4. Desktop (later): sidecar spawn/kill, same smoke with 2 tabs.
5. Security pass: no passwords/tokens in logs or exported config; update
   extraction safe; TLS.
