# AQW Bot New App — Product & UI/UX Specification (PRD)

> Companion document: [`KNOWLEDGE.md`](./KNOWLEDGE.md) (implementation contract).
> This file is the **single source for UI/UX mockups**. It describes every
> screen, state, field, action, and copy. No build details are required to
> design from it.
>
> Frontend target: **HTML + CSS + JavaScript** (one static web UI bundle) inside
> a cross-platform shell (Android first). Mockups should assume a responsive
> mobile layout (portrait phone first, landscape/tablet second) and a dark
> "game tool / console" visual language.

---

## 1. Product summary

**Working title:** AQW Bot Console (name is placeholder; mockup may use a
generic logo mark).

**One-liner:** A multi-tab mobile dashboard to run the AQW Python bot scripts:
manage accounts, choose scripts from GitHub, start/stop bots, orchestrate
master/slave party runs, and watch live logs.

**Problems it solves**

1. Existing bot control is CLI/desktop-bound; users want Android/mobile control.
2. Scripts change often; the app should fetch updated scripts from GitHub
   instead of requiring an app release.
3. Running several accounts means juggling terminals; the app gives one tab per
   bot session.
4. Users need visible progress/logs and safe control (stop, restart, relogin).

**Goals (v1)**

- Run one bot per tab, up to 4 tabs by default.
- Create/save player profiles with account, server, farm class, solo class,
  whitelist, and behaviour toggles.
- Browse installed scripts and update them from GitHub with one button.
- Show live per-tab logs and connection/character telemetry, plus expandable
  panels for **equipped gear**, **monster telemetry**, and **skill cooldowns/CDR**,
  and telemetry modals for **inventory**, **bank**, **temporary inventory**, and
  **auras**.
- Show **total app CPU and RAM usage** (one aggregate number for the whole app,
  not per tab).
- Make picking a **script** and picking a **player profile** when opening a tab
  quick, clear, and searchable.
- Preserve engine behaviour: server selection, auto-relogin, auto-restart,
  death/respawn, anti-mod, quest handlers.
- Provide a dedicated **Slavery** (party follower) workspace for configuring a
  master/follow target and one or more slave accounts, with per-slave classes,
  skill rotations, HP/MP rules, taunt rotation, movement copying, and
  auto-zone routing.

**Non-goals (v1)**

- iOS/Web production builds, in-app script editor, script marketplace,
  queue-mode (`bot_cmds/`) UI, trading/social client features.

---

## 2. Target users & context

| Persona | Need |
|---|---|
| Solo farmer (phone) | Start one or two accounts quickly, see logs, leave running in background. |
| Multi-account party user | Run a saved Slavery group (master + slaves with class/skill/taunt rules) or open individual tabs, per-tab control and logs. |
| Script user/tester | Update scripts from GitHub, pick a script, see errors quickly. |
| Returning user | Profiles remembered, open tabs restored (stopped), logs clear. |

Usage context: dark room / gaming, phone held one-handed, intermittent
network, long-running sessions where battery and background survival matter.

---

## 3. Design principles & visual direction

1. **Console first, phone friendly.** Logs are the primary content; controls
   stay reachable at the bottom.
2. **One tab = one bot.** A tab's identity is account + script + status. Never
   mix logs between tabs.
3. **Status is always visible and honest.** Show `Running`, `Reconnecting`,
   `Completed`, `Stopped`, `Error` — never fake "live".
4. **Destructive actions confirm.** Closing a running tab, deleting a profile,
   or stopping all tabs asks first.
5. **Progressive disclosure.** Everyday fields on the profile; whitelist,
   party options, advanced toggles under "Advanced".
6. **Offline-tolerant.** Scripts already downloaded remain usable if GitHub is
   unreachable.

**Suggested visual tokens for mockup** (designer may refine):

- Theme: dark slate background (`#0F1419` / `#151B23`), card surface `#1B2430`,
  borders `#2A3544`, primary accent emerald/cyan (`#22C55E` / `#38BDF8`).
- Text: primary `#E6EDF3`, secondary `#9FB0C3`.
- Status colors: idle grey `#94A3B8`, starting/relogin amber `#F59E0B`,
  running green `#22C55E`, completed blue `#3B82F6`, error red `#EF4444`,
  stopped neutral `#64748B`.
- Logs: monospace, 12–13 px, timestamp muted, level color coding (INFO default,
  WARN amber, ERROR red, CHAT violet/cyan, DEBUG grey).
- Touch targets ≥ 44 px; rounded cards 12–16 px; bottom sheets for pickers.
- Icons: simple line icons (play, stop, refresh, plus, close, settings, search,
  terminal, account, script/document, trash, copy, download).

---

## 4. Information architecture

Bottom navigation (5 items) on phone:

1. **Tabs** — running/workspace sessions (default landing screen), including
   launched slavery slave tabs (badged `Slave · <group>`).
2. **Slavery** — party follower workspace: saved master/slave groups,
   multi-slave launch, pause/resume, taunt rotation, auto-zone settings.
3. **Scripts** — installed script library + Update Scripts.
4. **Profiles** — saved accounts/player configs.
5. **Settings** — app, script source, runtime, data.

Global top bar (on each top-level screen):

- Left: screen title (or app mark on Tabs).
- Right: contextual action(s):
  - Tabs: `+` (new tab), maybe status summary of running tabs.
  - Slavery: `+` (new group), maybe active slave count badge.
  - Scripts: Update Scripts icon/button in content header.
  - Profiles: `+` (new profile).
  - Settings: none.

```
┌───────────────────────────────┐
│  Screen title          [btn]  │  app bar
├───────────────────────────────┤
│                               │
│         screen content        │  scrollable
│                               │
├───────────────────────────────┤
│Tabs Slavery Scripts Profiles ⚙│ bottom nav
└───────────────────────────────┘
```

Tablet/landscape (optional frame): left rail with tab list + main detail pane;
bottom nav becomes a side rail.

---

## 5. Status language (shared across app)

Use one status vocabulary everywhere (tab badge, status pill, notifications,
log header).

| State key | Label | Color | Meaning |
|---|---|---|---|
| `idle` | Ready | grey | Tab exists, not started. |
| `starting` | Starting… | amber | Thread starting / opening socket. |
| `authenticating` | Logging in… | amber | HTTP login. |
| `loading` | Loading character… | amber | Connected, waiting for character/inventory. |
| `running` | Running | green | Script is executing. |
| `paused` | Paused | amber/grey | Slave tab paused by user; leaves combat and waits for Resume (connection kept). |
| `relogin_wait` | Reconnecting in 35s (2) | amber | Engine auto-relogin backoff; show attempt count + countdown if known. |
| `restarting` | Restarting (1/3)… | amber | App supervisor restart after end/disconnect. |
| `stopping` | Stopping… | grey | Stop requested, waiting for thread. |
| `completed` | Completed | blue | Script returned normally. |
| `stopped` | Stopped | grey | User stopped it; will not auto-restart. |
| `error` | Error | red | Failure with reason (see inline text/log). |
| `blocked` | Stopped: staff detected | red/amber | Anti-mod stop; auto-relogin/restart disabled. |

Rules:
- `relogin_wait` and `restarting` show a small spinner/dot.
- `error` must show a one-line reason under the pill when space allows.
- Tab strip shows a compact dot using the same colors; running tabs may pulse
  softly (reduce motion respected).

---

## 6. Screens & components

### 6.1 Onboarding / first launch (screen)

Shown only when no profile exists or scripts are not yet downloaded.

**Layout (single scroll page):**

1. App mark + title + one-line promise.
2. **Disclaimer card** (required checkbox or "I understand" button):
   - "This tool automates gameplay. Use at your own risk and follow AQW's
     Terms of Service. Credentials stay on this device."
3. **Run in background card** (Android): short summary + `Set up background
   running` primary button opening the permission screen (§6.1a); secondary
   `Skip for now`. Shows status chip `Ready` / `Limited` once checked.
4. **Scripts card**: status "Not downloaded yet" or "Installed · <commit>".
   Primary button `Download Scripts` (opens update progress inline); secondary
   `Skip for now`.
5. **Account card**: button `Add account` → opens Profile Editor; or `Continue`
   when a profile exists.
6. Footer: `Continue to Tabs`.

**States:** permission granted/denied (denied shows helper text), download
in progress/success/failure, offline error.

---

### 6.1a Run in background permission flow (Android)

**Purpose:** explain and obtain the Android permissions that keep bot tabs
alive when the app is minimized or the screen is off. Reused in three places:
Onboarding step, the warning banner on Tabs, and Settings → Background.

**Entry points**
- Onboarding card button `Set up background running`.
- Tabs warning banner (only when status is `Limited`): see below.
- Settings → Runtime & Android background → `Background running` card.

**Screen layout (full-screen page or tall bottom sheet)**
1. Top bar: back/close `←`, title `Run bots in the background`.
2. Hero block: simple illustration (phone + moon/lock/battery), title
   `Keep bots running when you're away`, body copy:
   "Android pauses apps in the background to save battery. Allow AQW Bot to
   keep running so your tabs stay online when the screen is off or you switch
   to another app."
3. **Permission checklist card** — rows with icon, name, status pill
   (`Allowed` green / `Not allowed` amber / `Optimized` amber / `Unrestricted`
   green / `Not needed` muted), helper text, and action button on the right:
   - **Notifications**
     - Helper: "Shows the ongoing 'AQW Bot is running' notification and alerts
       when a tab finishes or errors."
     - Status: `Allowed` / `Not allowed`.
     - Action: `Allow` (system notification prompt) → if permanently denied,
       button changes to `Open settings`.
   - **Battery optimization**
     - Helper: "Stops Android from pausing the bot in the background."
     - Status: `Unrestricted` (green) / `Optimized` (amber).
     - Action: `Allow background activity` → opens system battery optimization
       prompt/settings; after return button becomes `Change` or hidden when
       unrestricted.
   - **Background app activity (OEM)** — show only on devices that expose an
     extra setting (e.g. "Allow background activity" toggle):
     - Helper: "Extra limit added by your phone maker."
     - Status: `Allowed` / `Restricted`; Action: `Open settings`.
   - **Background data** (optional, show only if restricted):
     - Helper: "Needed so bots can reconnect when using mobile data."
     - Status: `Allowed` / `Restricted`; Action: `Open settings`.
4. **Info note** (small, muted, info icon):
   "You can change these later in Settings → Background. AQW Bot only keeps a
   notification while tabs are running."
5. **Sticky footer:**
   - When ready (notifications allowed + battery unrestricted):
     primary `Continue`; helper "Background running is ready."
   - When limited: primary `Continue anyway`; amber helper "Some limits are
     still active. Bots may pause when the screen is off." Secondary link
     `Try again` (re-checks status when returning from settings).
   - Onboarding secondary: `Skip for now` (with helper "You can set this up
     later in Settings").
   - On Settings entry: primary `Done`, secondary `Re-check`.

**System dialogs (mockup annotations / separate mini-frames)**
- Android notification prompt: `Allow AQW Bot to send notifications?`
  buttons `Allow` / `Don't allow`.
- Android battery optimization prompt/settings: system dialog
  `Allow app to run in background?` / battery optimization list with
  `Don't optimize` / `Unrestricted` selected.
- System Settings deep-link screen note: "User returns to the app and status
  updates automatically; show a brief toast (`Background running updated`)."

**Denied / edge states**
- Notification denied once: amber row + helper "Notifications are off. Allow
  them in system settings." button `Open settings`.
- Notification denied permanently: same button; no in-app prompt loop.
- Battery optimization unavailable/failed deep-link: show inline error
  "Couldn't open battery settings" + `Try again`.
- OEM permission hidden: omit row, do not show "Not needed" clutter.
- While checking status: rows show small spinners/skeleton pills.
- After returning from system settings: refresh all rows + status summary.

**Tabs warning banner (only when `Limited`)**
- Slim amber banner directly under the tab strip (above active tab content):
  - Icon + text: `Background running is limited — bots may pause when the
    screen is off.`
  - Buttons: `Fix` (opens §6.1a screen) and dismiss `×`.
  - Dismiss hides for the session; Settings still shows the status.
  - Banner never appears when status is `Ready`.

**Settings summary card (Runtime & Android background)**
- Card titled `Background running` with status chip `Ready` (green) /
  `Limited` (amber), a compact 2-row checklist (Notifications, Battery
  optimization) with status text, and button `Review permissions` opening
  §6.1a screen. Foreground notification text stays as already specified in
  §6.8.

**Copy guidelines**
- Avoid scary words; explain benefit in one line per permission.
- Never block the user permanently: always allow `Continue anyway` / `Skip for
  now`, but keep the limited-state reminder visible in Tabs and Settings.

---

### 6.2 Tabs workspace (Home)

**Purpose:** see and control all bot tabs; active tab shows telemetry + logs.

**Layout (phone portrait), top to bottom:**

1. **Top app bar:** app title `AQW Bot`; right side: **resource pill** showing
   total app usage `CPU 12% · RAM 184 MB` (aggregate for the whole app, never
   per tab; muted, compact, updates live; tap opens the Resource detail sheet
   with the same two numbers plus a short note "Total app usage, all tabs"),
   a small scripts status chip (green dot + `Scripts · <short commit>` or amber
   `Scripts outdated`; tap navigates to Scripts), and settings icon. On narrow
   phones the resource pill may sit on a second slim row under the title so
   nothing truncates; it stays visible on every top-level screen (Tabs,
   Slavery, Scripts, Profiles, Settings).
2. **Tab strip** (horizontal scroll, fixed height ~64–72 px):
   - Each tab card/chip:
     - status dot (color from §5),
     - title: profile/account name (e.g. `player1`),
     - subtitle: script short name (e.g. `Ultra Warden`), or `Slavery Slave`
       plus a small `Slave` badge for slavery-owned tabs,
     - close `×` button,
     - active state highlight (accent underline/background).
   - Last item: `+` button (always visible; disabled at max tabs with tooltip
     "Max 4 tabs").
   - Overflow: if > 4 tabs allowed, horizontal scroll.
3. **Empty state (no tabs):**
   - Illustration/icon + "No bot tabs yet" + helper "Create a tab to pick an
     account and script." + primary button `+ New Tab`.
4. **Active tab content** (scrollable; log area can expand):
   a. **Control card**
      - Row 1: account initial avatar, `username` (bold) + `@server` (secondary),
        status pill on the right.
      - Row 2: script icon + script name + module path (secondary, truncated),
        overflow `⋮` menu. For slavery slave tabs this row also shows a
        `Slave · <group name>` badge (see §6.10).
      - Row 3 (primary controls):
        - `Start` (primary-filled) when idle/completed/stopped/error.
        - `Stop` (danger-outline) when starting/running/relogin_wait/restarting.
        - `Restart` (secondary-outline) when running/error/stopped (icon refresh).
        - `Edit config` (secondary) opens profile/override sheet; on slave tabs
          opens the slave editor in Slavery (§6.11) and saves to the group config.
        - On slave tabs only: `Pause` (secondary) while running and `Resume`
          (primary-outline) while paused.
        - While transitioning: buttons show spinner and disable conflicting
          actions (e.g. Stop during stopping).
      - Error line if `error`: red text with short reason + link `Open log`.
        For slave tabs with `taunt_error`, show an amber line
        `Taunter needs Scroll of Enrage` (non-fatal).
   b. **Telemetry summary card**
      - HP bar: `HP 9,999 / 9,999` (green, red when low).
      - MP bar: `MP 100 / 100` (blue).
      - Grid/chips: `Map —`, `Cell —`, `Pad —`, `Deaths 0`, `Elapsed 00:12:34`.
      - When not connected: values show `—` and label `Offline`.
      - During relogin: extra inline banner "Connection lost — reconnecting in
        35s (attempt 2)" with amber background.
   c. **Expandable telemetry panels** — three collapsible cards stacked under
      the summary card and above the log. Each has a header row with icon,
      title, a one-line summary, and a chevron `▾`/`▸`. Collapsed by default on
      small phones; expansion state is remembered per tab. Only one section
      needs to be expanded at a time (accordion behaviour is fine), and the log
      stays visible below.
      1. **Equipped gear** — header summary e.g. `Class: Legion Revenant ·
         5 items`. Expanded view: slot list (one row per equipment slot):
         `Slot label | Item name | Enhancement badge` + optional small second
         line with enhancement level/rarity if known.
         - Slot order/labels: `Class`, `Weapon`, `Armor`, `Helm`, `Cape`,
           `Pet`, `Other/Scroll` (only show slots that exist; empty slot shows
           muted `—` or hidden — mockup shows filled slots).
         - Each row: item name (primary text, truncated with ellipsis),
           enhancement name pill (e.g. `Valiance`, `Forge`, `Penitence`,
           `Awe Blast`), and small meta `Lv 100 · R7` when available.
         - Missing enhancement shows muted `No enhancement`.
         - Header helper "Live from character inventory" / last updated dot.
         - Empty/offline state: "Equip data appears after the character loads."
      2. **Monster telemetry** — header summary e.g. `3 alive · 5 in area`.
         Expanded view:
         - Filter row: segmented/chips `Alive`, `All` + optional sort `HP low →
           high` (mockup shows `Alive` active).
         - Monster rows (scrollable list, max ~5 visible then scroll):
           - Name (bold) + small id/map-id chip (e.g. `id 1042`).
           - Cell/location chip if available (e.g. `r2`) and aura count/icon if
             any (tap inside the aura control opens the Auras modal on the
             `Monsters` scope, filtered to that monster).
           - HP bar with `current / max` and `%`; color: green > 50%, amber
             20–50%, red < 20% / low.
           - State badge `Alive` / `Dead` (dead rows muted).
         - Optional highlight for the current target (accent outline + `Target`
           chip).
         - Empty state: "No monsters in this area." / offline: "Waiting for
           area data…".
      3. **Skills & cooldown** — header summary `CDR 32%` (no ready-count
         summary). Expanded view:
         - Top stat strip: `Cooldown Reduction 32%` (with `cap 50%` helper if
           capped; show actual used value) and `Mana x1.0` if available. Do
           **not** show a "Ready 2 / 6" or "N skills ready" count anywhere.
         - Skill slot rows (slot 0–5, plus scroll/potion slot if present):
           - Slot badge (e.g. `0`, `1`, `2` … `5`).
           - Skill name + small type/target tags (`aa`, `attack`, `buff`,
             `self`) and mana cost.
           - **Cooldown bar/ring**: remaining time vs effective cooldown
             (e.g. `0.8s` ready, or `4.2s / 6.0s` filling bar).
           - State label `Ready` (green) or `On cooldown` (muted/amber).
           - Optional sub-line: base CD → effective CD after CDR (e.g.
             `6.0s → 4.1s`).
           - Slot 5 shows equipped scroll/potion name when available, otherwise
             `Empty`.
         - Rows update live (bar animation based on timestamps; avoid jitter).
         - Empty/offline state: "Skill bar appears after the character loads."
      - **Collapsed summary examples for mockup:**
        `▸ Equipped gear         Class: Legion Revenant · 6 items`
        `▸ Monster telemetry     3 alive · 5 in area`
        `▸ Skills & cooldown     CDR 32%`
   d. **Telemetry detail modals** — compact launcher row/grid directly under
      the expandable telemetry panels and above the log, plus access from the
      tab overflow menu:
      - Four tiles/buttons with icon, label, and live count:
        - `Inventory` — e.g. `34 items` (show `used / cap` only if capacity is
          known; otherwise item count).
        - `Bank` — e.g. `120 items`.
        - `Temp inventory` — e.g. `4 items`.
        - `Auras` — e.g. `2 active`.
      - Tapping opens a **Telemetry modal** (full-screen bottom sheet on phone;
        centered modal / side drawer on tablet/desktop). Modals are read-only
        telemetry views: no equip/unequip/use/drop/sell/bank actions.
      - Shared modal behaviour: header with close `×`, title, icon, count
        summary; search input `Search items…` / `Search auras…`; filter chips;
        scrollable list; live refresh preserving search/filter/scroll/expanded
        row; empty/offline states; optional copy-visible-list action. See
        §6.2a for each modal's fields and states.
      - Modal opens from the active tab only; switching tab or closing the tab
        closes the modal.
   e. **Log panel** (primary, flexible height; on phone the main body)
      - Header row: `Log` title + line count, right icons: search, filter,
        pause tail (toggle), copy, export/share, clear.
      - Filter chips row: `All`, `Info`, `Warn`, `Error`, `Chat`, `Debug`
        (single-select or multi-select; mockup shows `All` active).
      - Search bar (appears when search icon tapped): placeholder `Search log…`
        with match count and prev/next arrows (or simple highlight).
      - Log list: virtualized monospace lines, each:
        `[HH:MM:SS] LEVEL message` with color; wrap long lines or horizontal
        scroll (prefer wrap with hanging indent).
      - Auto-scroll ("Follow") enabled by default; when user scrolls up, show
        floating pill `Jump to latest ↓`.
      - Empty log state: "No logs yet. Press Start to run this script."
      - Alert strip at top of log when a new error appears while filtered out?
        (optional: chip count e.g. `Error (3)`).
      - Max buffer: show footer hint when truncated ("Showing last 2,000 lines").
   f. **Compact config summary (optional collapsed card):** farm class, solo
      class, room, auto-relogin/restart indicators; tap `Edit` → config sheet.

**Overflow menu (`⋮`) items:** `Edit profile`, `Duplicate tab`, `Save as
profile` (if overrides differ), `Clear log`, `Copy log`, `Close tab`. On
slavery slave tabs: `Open slavery group` and `Edit slave config` replace
`Edit profile` and `Save as profile` (slave accounts live in the group config,
not in Profiles).

**Close tab behaviour:**
- If tab is idle/completed/stopped/error: close immediately (remove tab; if
  active, select neighbor).
- If starting/running/relogin/restarting: confirm dialog
  **"Stop and close tab?"** — "This will stop `player1` and close its log."
  Buttons `Cancel`, `Stop & Close` (danger).

**Max tabs:** if at `maxTabs` (default 4), `+` opens dialog/toast "Tab limit
reached (4). Close a tab or raise the limit in Settings." (Settings may cap at
2/4/6/8). Starting a Slavery group may need `master + N slaves` tabs; the
Slavery launch flow offers to raise the limit instead of failing (§6.10).

---

### 6.2a Telemetry detail modals (Inventory, Bank, Temp inventory, Auras)

**Purpose:** show expandable, searchable read-only detail for the active tab's
inventory, bank, temporary inventory, and active auras without cluttering the
primary Tabs workspace. Opened from the telemetry launcher tiles in §6.2 item
d, from the tab overflow `Inventory`, `Bank`, `Temp inventory`, `Auras`, or
from a monster's aura count in Monster telemetry.

**Common modal layout:**

1. **Header:** close/back `×`, modal icon + title (`Inventory`, `Bank`, `Temp
   inventory`, `Auras`), live count summary (e.g. `34 items`, `2 active`) and
   optional metadata (gold, capacity if known, scope switch for Auras).
2. **Search bar:** sticky below header; `Search items…` (Inventory, Bank, Temp
   inventory) or `Search auras…` (Auras); clear `×`; matching count shown while
   searching.
3. **Filter row:** horizontal chips; single-select for category, multi-select
   or scope only where noted. Only show filters relevant to available data
   (never hide the search field).
4. **List:** scrollable rows; max ~6 visible on phone then scroll. Tapping a
   row expands/collapses an inline detail block (one or multiple rows may stay
   expanded; state preserved while modal is open and across live refreshes if
   the item still exists).
5. **Live updates:** list refreshes from the tab telemetry snapshot while
   open. Preserve scroll position, search, filter, and expanded rows. New
   items/auras may get a subtle highlight (respect Reduce motion). If an
   expanded item disappears, remove its row cleanly. Switching tab or closing
   the tab closes the modal.
6. **Read-only:** no equip, use, drop, sell, withdraw/deposit, or quest actions
   in v1. Optional `Copy visible list` copies text lines of currently filtered
   items (`Name ×Qty`).

**Inventory modal**

- **Tile:** `Inventory` + count (e.g. `34 items`; show `used / cap` only if
  capacity data is available).
- **Header metadata:** item count; `Gold <formatted>` if gold data is known
  (e.g. `Gold 1,234,567`).
- **Filter chips:** `All`, `Equipped`, `Gear`, `Classes`, `Items`, `Other`
  (only categories present, plus `All`; `Equipped` shown when any item is
  equipped/weared).
- **Search:** item name, description, item id.
- **Sort:** default `Name A–Z`; optional `Qty high→low`, `Rarity high→low`.
- **Item row:**
  - Item icon (if available; fallback category glyph/initial) + item name
    (bold, original casing when available).
  - Quantity badge `×N` (show when N > 1; single items may omit or show ×1).
  - Type/category chip (`Class`, `Weapon`, `Armor`, `Helm`, `Cape`, `Pet`,
    `House`, `Scroll`, `Potion`, `Elixir`, `Item`).
  - `Equipped` accent badge when equipped/weared.
  - Enhancement pill (e.g. `Valiance`, `Forge`) + small meta `Lv 100 · R7`
    when available; muted `No enhancement` only if item is gear and none.
  - Optional rarity/level/DPS meta when available.
- **Expanded row detail:** description/`sDesc` if non-empty, item id,
  type/slot, level, rarity, DPS/range if present, enhancement name + level +
  rarity, element if present, stackable limit if >1, and flags when true
  (`AC item`, `Upgrade required`, `House item`, `Stackable`).
- **Empty/offline states:**
  - Not connected/character not loaded: "Inventory appears after the character
    loads."
  - Connected and empty: "Inventory is empty."
  - Search/filter no results: "No items match your filters." + `Clear filters`.

**Bank modal**

- **Tile:** `Bank` + count (e.g. `120 items`).
- **Header metadata:** item count; if bank load has not completed, show slim
  inline loading row `Loading bank…` (spinner) while keeping any already-known
  rows visible.
- **Filter chips:** `All`, `Gear`, `Classes`, `Items`, `Other` (same type
  mapping as Inventory; no `Equipped` badge).
- **Search & sort:** same as Inventory (name/description/id; Name A–Z default).
- **Item row:** same as Inventory minus `Equipped` (icon, name, `×N`,
  category chip, optional enhancement/level/rarity meta).
- **Expanded row detail:** same fields as Inventory; add `In bank` badge.
- **Empty/offline states:**
  - Bank still loading and no rows: `Loading bank…` (spinner).
  - Bank loaded and empty: "Bank is empty."
  - Not connected: "Bank appears after the character loads."
  - No search/filter results: "No items match your filters." + `Clear filters`.

**Temp inventory modal**

- **Tile:** `Temp inventory` + count (e.g. `4 items`).
- **Header metadata:** item count; helper "Temporary items held by this
  character." if space allows.
- **Filter chips:** `All`, `Gear`, `Classes`, `Items`, `Other`.
- **Search & sort:** same as Inventory.
- **Item row:** icon, name, `×N`, category chip, `Temporary` badge, optional
  enhancement/level/rarity meta.
- **Expanded row detail:** same fields as Inventory; add `Temporary` flag and
  stackable limit when available.
- **Empty/offline states:**
  - Not connected/character not loaded: "Temporary inventory appears after the
    character loads."
  - Connected and empty: "No temporary items."
  - No search/filter results: "No items match your filters." + `Clear filters`.

**Auras modal**

- **Tile:** `Auras` + active count (e.g. `2 active`).
- **Header:** title `Auras`; scope switch `Self` (default) and `Monsters`.
  Count summary reflects current scope. If opened from a monster's aura
  count/icon in Monster telemetry, open on `Monsters` scope scrolled to that
  monster.
- **Self scope:**
  - Shows active auras on the player character.
  - Search `Search auras…`; sort default `Expiring soon` (shortest remaining
    first), optional `Name A–Z`.
  - **Aura row:**
    - Aura icon (if available; fallback glyph) + aura name.
    - Remaining time countdown `mm:ss` (e.g. `0:42`) updating every second
      locally from expiration; `No expiry` when duration ≤ 0 / permanent.
    - Optional slim expiry progress bar (remaining / duration).
    - Stack badge `×N` when stacks ≠ 1; `Value N` chip when value > 0.
    - Optional source spell/type chip when available.
  - **Expanded row detail:** source spell, aura type, duration, applied time,
    expiration time, stacks, value, full name.
  - **Empty/offline states:** "No active auras." / offline "Aura data appears
    after the character loads."
- **Monsters scope:**
  - Groups active auras by monster: group header `Monster name` + id/state
    (alive/dead) + aura count; rows under each monster use the same aura row
    layout (icon, name, countdown, stacks/value, source).
  - Search filters monsters and aura names; if no monster auras: "No monster
    auras in this area."
  - Offline: "Aura data appears after the area loads."

---

### 6.3 New Tab flow (bottom sheet / wizard)

Triggered by `+` on Tabs or `Use in new tab` from a script card.

**Shared picker layout (used for both profile and script pickers).** Full-screen
sheet (or tall bottom sheet on tablet) with:
- Header: back/close `←`, title (`Choose player` / `Choose script`), helper
  step indicator `Step 1 of 3`.
- Sticky search bar at top (stays while list scrolls) with clear `×` button.
- Optional sticky filter row or scope tabs under search.
- Scrollable list with clear **selected state** (accent border/background +
  filled check circle on the right). No need to long-press; single tap selects
  and updates the sticky footer.
- Sticky bottom action bar: selection summary (e.g. `Selected: player1`) +
  primary `Continue` button (disabled until a selection exists) and secondary
  `Create new` / `Manage profiles` or `Update Scripts` where relevant.
- Empty / no-results / loading states always keep the escape action visible.
- Remember last-used selection; on first open preselect the most recently used
  profile/script so `Continue` is one tap away, but still visible.

**Step 1 — Pick player (profile picker)**
- Title: `Choose player`; subtitle helper "Pick which account this tab runs".
- Search field `Search profiles…` — searches profile name, username, server,
  and class names.
- Sort: `Recently used` (default), `Name A–Z`, `Most tabs` (optional chips).
- **Profile cards** (richer than plain rows):
  - Left: avatar circle with initial (or account icon).
  - Line 1: **Profile name** (bold) + small badge if currently used by an open
    tab (e.g. `1 tab open`) — still selectable (multi-tab same account allowed).
  - Line 2: `username @ server`.
  - Line 3: compact class pills `Farm: Legion Revenant` · `Solo: Void HighLord`.
  - Right: selected radio/check; tap card selects.
  - Overflow `⋮` (optional in picker): `Edit profile`, `Duplicate`.
  - Helper if profile has no script set: small amber note `No script set yet`
    (can still continue; script chosen in step 2).
- Quick actions:
  - `+ Create new profile` pinned row/card near top (or footer secondary);
    opens Profile Editor, returns to this picker with the new profile selected.
  - `Manage profiles` link (top-right or footer) opens Profiles screen.
- **Empty state:** friendly illustration/icon, "No players yet", helper "Add an
  account to start a bot tab." primary `Create profile`, secondary `Cancel`.
- **Selected state** stays visible in sticky footer; `Continue` goes to Step 2.

**Step 2 — Pick script (script picker)**
- Title: `Choose script`; subtitle helper "This script runs in the new tab".
- Sticky search `Search scripts…` — searches name, module path, description,
  category, tags.
- Category filter chips (horizontal scroll, same labels as Script Library):
  `All`, `Favorites`, `Recent`, `Classes`, `Ultra`, `Darkon`,
  `Legion Revenant`, `Nation`, `Story`, `Temple`, `Potions`, `Other`
  (show only categories that exist; `All` active by default).
- Optional view toggle list/grid? Keep single vertical list for phone.
- **Grouping:** `Recently used` section first (up to 3) when search is empty,
  then `Favorites`, then `All scripts` grouped alphabetically; section headers
  are sticky and collapsible.
- **Script rows/cards:**
  - Line 1: script name (bold) + favorite star toggle (tap star must not select
    the row) + selected check on right.
  - Line 2: one-line description (clamp 1–2 lines).
  - Line 3: badges — category, party size (`Solo` / `Party ×4` /
    `Launcher script` / `Slavery script`), `Needs config` if applicable.
  - Module path shown as subtle secondary text or in info sheet (not cluttering
    the row).
  - Info `ⓘ` button (optional) opens script detail sheet without selecting.
  - **Not runnable / launcher badge:** amber `Launcher script` badge with helper
    "Runs its own multi-slot flow; check requirements" — row still selectable
    but detail sheet explains before continuing.
  - **Slavery script:** `bot.slavery.bot_slave` carries a purple `Slavery
    script` badge. It is **not** selectable as a generic single tab here; its
    info line says "Configure and launch slaves from the Slavery workspace"
    with an `Open Slavery` action, so slave settings are never lost.
- **Selected state:** row highlighted + check; sticky footer shows
  `Selected: Ultra Warden` with `Continue` button; selecting a different row
  updates it immediately.
- **Script needs config:** when selected, footer expands with a short note
  `This script has extra settings` + link `Open script settings`; user may
  continue with defaults (note stays visible).
- **Not installed state:** icon + "No scripts installed" + helper "Download the
  script catalog from GitHub first." + primary `Update Scripts` (opens update
  inline or navigates to Scripts) + secondary `Cancel`.
- **No search results:** "No scripts match `<query>`" + `Clear filters`.
- **Update available nudge:** slim banner above list: `Script updates
  available` + `Update` link.
- Loading state: skeleton rows while script list loads; never show a blank
  screen.
- `Continue` goes to Step 3 (Review & start).

**Step 3 — Review & start**
- Summary card: Profile (name, user@server), Script (name + path), Farm class,
  Solo class, Room number, toggles summary (Auto-relogin on, Auto-restart on).
- Quick override fields:
  - `Farm class` (searchable text input/combobox)
  - `Solo class` (searchable text input/combobox)
  - `Server` (optional override dropdown)
  - Switch `Start immediately` (default ON). If OFF, tab is created `Ready`.
- Primary button `Create tab` / `Create & Start` (label follows switch).
- Secondary `Back`.

When created: sheet closes; new tab becomes active; if started, status moves
`Starting → Logging in → Loading character → Running`.

---

### 6.4 Profiles list screen

**Layout:**
- Top app bar: `Profiles` + `+` button.
- Search field `Search profiles…`.
- Profile cards (list):
  - Initial avatar; **name** (e.g. `Main farmer`); secondary line
    `username @ server`.
  - Chips: `Farm: Legion Revenant`, `Solo: Void HighLord`, maybe `Room 9099`.
  - Small meta line: `Auto-relogin ON · Auto-restart ON · 2 tabs open`.
  - Overflow `⋮` / swipe actions: `Open in new tab`, `Edit`, `Duplicate`,
    `Delete`.
- Empty state: "No profiles yet" + `Create profile` button.

**Delete behaviour:** confirm dialog; if the profile is used by an open tab,
warn "Used by 1 open tab. The tab keeps its current settings." Buttons
`Cancel`, `Delete`.

---

### 6.5 Profile Editor (Create/Edit profile)

Full-screen scroll page or large bottom sheet. Sections with a sticky bottom
`Save` button. Validate inline; Save disabled or shows errors until valid
(username, password, server, script required; room number numeric > 0;
autoRestartDelay positive if auto-restart on).

**Section A — Profile**
- `Profile name` (text; default = username).
- `Username` (text, autocapitalize off).
- `Password` (masked password field with show/hide eye icon; helper "Stored
  securely on this device").
- `Server` (dropdown/combobox) + refresh icon button `Fetch servers` (calls
  login-only request; shows loading spinner; on success updates list and
  helper "12 servers fetched"; on failure shows inline error and keeps manual
  editable text). Server names case-insensitive; helper "Must match AQW server
  name (e.g. Alteon, Twilly)".
- `Room number` (numeric; default 9099; helper "Used as private room
  number/party room").
- `Script` (row): shows selected script name + path; tap opens script picker
  sheet (same as New Tab step 2). Button `Change`.

**Section B — Classes & drops**
- `Farm class` — searchable combobox/text; placeholder `e.g. Legion Revenant`;
  helper "Class used for normal farming steps." Offer suggestions list and
  allow free text.
- `Solo class` — same; helper "Class used for solo/boss steps."
- `Drop whitelist` — chip/tag input:
  - Existing items as removable chips.
  - Input placeholder `Add item name and press enter`.
  - Helper "Drops are ignored unless listed here (or added by the script)."
  - Optional `Paste list` action (comma/line separated).

**Section C — Behaviour switches** (grouped cards, all with short helper text)
- `Auto relogin` (default ON) — "Reconnect automatically if the connection
  drops."
- `Auto restart` (default ON for scripts? spec: ON) — "Restart this tab when
  the script finishes or the session ends unexpectedly (unless you stopped it)."
  - Sub-fields shown when ON: `Restart delay (seconds)` (number, default 30),
    `Max attempts` (number, default 3; `0` = unlimited; helper).
- `Restart on AFK` (default ON) — advanced/queue behaviour helper.
- `Anti-mod` (default ON) — "Stop immediately and do not reconnect if a staff
  member is detected in the area."
- `Mute spam warnings` (default ON).
- `Show chat` (default ON) — "Include chat/game messages in the log."
- `Show debug` (default OFF) — "Verbose engine logs."
- `Show log` (default ON) — "Show bot.log() messages from scripts."

**Section D — Advanced (collapsed by default)**
- `Follow player` (text) — "Master account name for follower/slave scripts."
- `Slaves` (comma-separated list / chip input) — "Slave accounts for legacy
  party invite scripts. The built-in Slavery bot uses the Slavery workspace
  (§6.10) instead."
- `Respawn cell / pad` (two text inputs, or empty) — helper "Cell and pad used
  after death respawn (optional)."
- `Command delay (ms)` (number, default 1000) — queue-mode/advanced.
- `Script config (JSON)` — monospace textarea, validated JSON; helper "Only
  for scripts that document config fields." Hidden or shown only when selected
  script `requiresConfig` / always under advanced with empty `{}`. If manifest
  defines `configFields`, render those fields instead of raw JSON, with a
  toggle to view JSON.

**Sticky footer actions**
- `Save profile` (primary).
- `Cancel` / back (discard confirm if dirty).
- When editing from an open tab: after save, prompt "Apply to open tab?" or
  update profile and let tab use new values on next start (copy note in UI:
  "Changes apply next time this tab starts.").

**Server fetch states:** idle, loading ("Logging in to fetch servers…"), success
(list + toast), error (inline red message; keep typed server).

---

### 6.6 Script Library screen

**Purpose:** catalog of runnable scripts + Update Scripts.

**Header area:**
- App bar title `Scripts`.
- **Update card** at top:
  - Status line: `Installed · <short commit>` + `Updated 2h ago · 42 scripts`
    (or `No scripts downloaded`).
  - Primary button `Update Scripts` (icon refresh/download).
  - Secondary link `Rollback` (enabled when previous version exists).
  - States:
    - idle.
    - checking: "Checking GitHub…" spinner.
    - downloading: progress bar with percent (indeterminate bar if unknown),
      text `Downloading scripts… 64%`.
    - extracting/validating/applying: step text.
    - done: green check "Scripts updated to <commit>" + `Updated just now`
      (toast too).
    - up-to-date: "Scripts are up to date (<commit>)".
    - error: red card "Update failed: <reason>" + `Retry`; note "Installed
      scripts are unchanged."
    - offline variant: icon + "No connection. Using installed scripts."
  - Small info link: `Source: letsssgoo/aqw-python-new @ apps` (ellipsis) →
    opens Settings script source.

**Search & filters:**
- Search input `Search scripts…`.
- Category chips (horizontal scroll): `All`, `Favorites`, `Classes`, `Ultra`,
  `Darkon`, `Legion Revenant`, `Nation`, `Story`, `Temple`, `Potions`, `Other`
  (only categories present, plus All/Favorites).
- Sort/filter icon optional: `Name A–Z`, `Recently added`.

**Script list cards:**
- Row 1: script name (bold) + favorites star toggle; right overflow `⋮`.
- Row 2: path/id (secondary, monospace small, truncated/ellipsized).
- Row 3: description (2-line clamp).
- Badge row: category badge, party badge (`Solo` / `Party ×4` /
  `Launcher script` / `Slavery script`), `Needs config` warning badge if
  applicable.
- Tap card → **Script detail bottom sheet**:
  - Name, path/id (copyable), category, party size, description/full notes.
  - Requirements section (if any): classes, party/accounts, config fields.
  - For `bot.slavery.bot_slave`: note "Multi-slot slavery slave script — one
    tab per slave, launched from the Slavery workspace" and show primary
    action `Configure in Slavery` (navigates to Slavery workspace) instead of
    `Use in new tab`; it may still be favorited.
  - `Last updated` and source commit (not per-file, bundle-level).
  - Actions: `Use in new tab` (primary, opens New Tab wizard with script
    preselected; replaced by `Configure in Slavery` for the slavery slave
    script), `Toggle favorite`, maybe `Copy module path`.
- Overflow `⋮`: `Use in new tab`, `Copy module path`, `Toggle favorite`.

**Empty states:**
- No scripts installed: illustration + "No scripts installed" + "Download the
  script catalog from GitHub." + button `Update Scripts`.
- Search no results: "No scripts match `<query>`" + `Clear search`.
- Update not possible offline with no installed scripts: error card + `Retry`.

---

### 6.7 Settings screen

Grouped list of sections:

**1. Script source**
- `Repository` (text, e.g. `letsssgoo/aqw-python-new`).
- `Branch / tag / commit` (text, default `apps`; helper "Scripts update from
  this ref").
- `GitHub token (optional)` — masked input or `Set token` / `Remove token`;
  helper "Needed for private repositories. Stored securely; never logged."
  Show only `Token saved` status, never the value.
- Switch `Check for script updates on launch`.
- Button `Update scripts now` → jumps to Scripts with update running.
- Button `Restore previous scripts (rollback)` (disabled if none).
- Button `Delete downloaded scripts` (confirm; keeps config/profiles).

**2. Defaults**
- `Default server` (dropdown/text; used when creating profiles).
- `Default room number` (number, default 9099).
- `Max open tabs` (selector 2 / 4 / 6 / 8; default 4; helper "Affects memory
  and background battery use. Slavery groups need 1 master + N slave tabs;
  launching a group can raise this limit (up to 8).").
- `Default farm class` / `Default solo class` (optional text; prefills new
  profiles).

**3. Runtime & Android background**
- Switch `Keep running in background` (default ON; explains foreground
  notification).
- Switch `Foreground notification` info/status (permission state + `Grant`).
- Switch `Keep screen on while viewing a running tab` (default ON).
- Button `Battery optimization settings` (opens system prompt; status text
  "Allowed" / "Restricted" if known).
- Switch `Notify when a tab finishes or errors` (default ON).

**4. Logs & display**
- `Log lines kept per tab` (selector 500 / 1000 / 2000 / 5000; default 2000).
- `Theme`: System / Dark / Light (default Dark; mockups dark).
- Switch `Reduce motion`.

**5. Data**
- `Export config` (profiles/settings without passwords, JSON; share sheet).
- `Import config` (file picker; validation/merge prompt).
- `Clear all logs` (no effect on saved config; confirm).
- `Reset app` (danger zone; confirm with typed/checkbox warning; removes
  profiles, settings, downloaded scripts).

**6. About**
- App version + engine version (from bridge `app.ping`).
- Python version.
- Disclaimer link/text.
- `Open source licenses`.

---

### 6.8 Notifications & background (Android)

- **Foreground service notification** while ≥1 tab is active (starting →
  stopping): title `AQW Bot is running`, text `2 tabs active · player1,
  player2` (or `1 tab active · player1`), actions: `Stop all` (danger) and
  `Open app`. Tapping opens Tabs screen with the active tab selected.
- When no tabs active: notification dismissed (unless transient completion
  notice).
- **Completion/error notification** (if enabled, app in background):
  - `player1 — Completed` / `player1 — Stopped: staff detected` / `player1 —
    Error: <short reason>`. Tap opens that tab and scrolls log to bottom.
- No notification spam for relogin retries; show that only inside the tab UI.

---

### 6.9 Dialogs & toasts (inventory)

| Dialog | Trigger | Content | Buttons |
|---|---|---|---|
| Stop & close tab | Close running tab | "Close `player1`?" / "This stops the bot and clears its log." | Cancel / Stop & Close |
| Stop all | Foreground notification or Settings | "Stop all 3 running tabs?" | Cancel / Stop All |
| Delete profile | Profile delete | "Delete `Main farmer`? Saved settings will be removed." If used by tab, warn. | Cancel / Delete |
| Discard unsaved changes | Back in Profile Editor with edits | "Discard changes?" | Keep editing / Discard |
| Tab limit reached | `+` at max tabs | "Tab limit reached (4)." | OK / Open Settings |
| Update available | Launch auto-check finds newer commit | Small banner on Tabs/Scripts (not modal): "Script updates available" + `Update` | Update / Dismiss |
| Script download warning | First update / token use | "Scripts are Python code downloaded from GitHub and run on your device. Only use a source you trust." | Cancel / Continue |
| Apply to open tab | Saving profile used by open tab | "Apply changes to the open tab?" (only affects next start; info) | OK |
| Clear logs | Clear log action | If running, log clears live; confirm only for "Clear all logs" | — |

Additional dialogs for Slavery (§6.10):

| Dialog | Trigger | Content | Buttons |
|---|---|---|---|
| Not enough tab slots | Start selected slaves would exceed `maxTabs` | "Need N new tabs; limit is M." (e.g. 3 new slave tabs, limit 4) | Cancel / Raise limit (to required, max 8) / Open Settings |
| Too many tabs for Slavery | Required tabs > 8 | "Slavery groups support up to 6 slave tabs (8 tabs incl. others). Close some tabs or select fewer slaves." | OK / Open Settings |
| Stop all slave tabs | `Stop all` in Slavery workspace | "Stop all N active slave tabs in `<group>`?" Stopped tabs stay open. | Cancel / Stop All |
| Delete slavery group | Delete in group editor/overflow | "Delete `<group>`? Saved slave settings will be removed." If tabs open: "This stops and closes N slave tabs." | Cancel / Delete |
| Remove slave from group | Delete slave in Slave editor | "Remove `<username>` from `<group>`?" If its tab is open: "This stops and closes its open tab." | Cancel / Remove |
| Discard group changes | Back in group/slave editor with edits | "Discard changes?" | Keep editing / Discard |

Slavery toasts: `Slavery group saved`, `Started N slave tabs`, `Slave tabs
paused`, `Slave tabs resumed`, `Slave tabs stopped`, `Tab limit raised to 8`.

Toasts: `Profile saved`, `Tab created`, `Scripts updated`, `Scripts are up to
date`, `Copied to clipboard`, `Update failed`.

---

### 6.10 Slavery workspace (party follower orchestration)

**Purpose:** configure and run the built-in **Slavery** bot: one master
(follow target) plus one or more slave accounts that follow the master, copy
its movement, fight priority targets, use per-skill HP/MP rules, rotate taunt
with Scroll of Enrage, and handle selected boss zone mechanics. Each slave runs
as a normal managed tab, so logs, telemetry, relogin, auto-restart, anti-mod,
and background notifications keep working. This screen replaces hand-editing
`slavery_config.json` or launching `bot_slave.py` per terminal.

**Entry:** fifth bottom nav item **Slavery** (group/people icon). A small badge
shows the number of active slavery slave tabs (status-colored if any are
reconnecting/paused/error). The workspace is also reachable from
`Configure in Slavery` on the slave script detail sheet and from `Open
slavery group` in a slave tab's overflow menu.

**Layout (phone portrait), top to bottom:**

1. **Top app bar:** title `Slavery`; right side: resource pill
   `CPU 12% · RAM 184 MB` (same aggregate as all screens), scripts status chip,
   settings icon; `+` button for new group (also in group selector).
2. **Group selector** (horizontal scroll chips/cards):
   - Each saved group chip: group name + small aggregate status dot (grey ready,
     amber any reconnecting/paused, green any running, red any error).
   - Active chip highlighted (accent underline/background).
   - Trailing `+ New group` chip.
   - If no group exists: show only empty state (below), no blank selector.
3. **Empty state (no slavery groups):**
   - Group/people illustration/icon.
   - "No slavery groups yet".
   - Helper: "Create a group to run slave accounts following your master."
   - Primary `+ New group`; secondary link `Open Scripts` if the slavery
     script is not installed.
4. **Active group overview card:**
   - **Row 1:** group name (bold) + overflow `⋮` with `Edit group`, `Duplicate
     group`, `Delete group`.
   - **Row 2 (summary):** `Master @<followPlayer>` · `Server <resolved
     server>` · `Room <roomNumber>` · `N slaves`.
     - If a local profile has `username == followPlayer`, show a small chip
       `Master profile: <profile name>` with open-tab indicator
       (`tab open` / `not open`). This is derived, not stored.
     - If the master account is not in a local open tab, show a non-blocking
       amber helper: "Master @<followPlayer> has no open local tab. Start it
       from Tabs before or after starting slaves."
   - **Row 3 (run summary counters):** only non-zero states, e.g.
     `Running 2 · Paused 1 · Reconnecting 1 · Stopped 1` with matching status
     dots. If no slave tabs exist yet: `Not running`.
   - **Row 4 (Taunt rotation strip):** shown whenever at least one slave in the
     group has `taunter` ON:
     - `Taunt rotation · 2 enrolled · Active: <username>` while running; if
       none active yet, `Taunt rotation · waiting for slave tabs`; if no
       enrolled slaves, hide strip.
     - Helper line: "Only the active taunter casts Scroll of Enrage (slot 5);
       skips while Elegy of Madness or Seed Planted is active."
     - If a running taunter has no Scroll of Enrage in inventory or has
       `taunt_error`, show amber chip `No Scroll of Enrage: <username>`.
     - Coordination is shared across all slave tabs from this group so only
       one casts slot 5 at a time.
   - **Row 5 (launch controls):**
     - Selection summary `N selected` + text actions `Select all` / `Clear`.
     - Primary `Start selected (N)` — disabled if N = 0 or validation fails;
       inline helper explains why (e.g. "Select at least one slave").
     - Secondary `Pause all` when any slave tab is running; changes to
       `Resume all` when any slave tab is paused (can show both if mix? Show
       both `Pause all` and `Resume all` when both states exist).
     - Danger-outline `Stop all` enabled when any slave tab is
       starting/running/relogin/restarting; confirms (§6.9). Stopped tabs stay
       open in Tabs, ready to restart.
     - `Open first slave tab` shortcut when any slave tab is open.
   - **Warning cards** (inside/under overview, non-dismissible until fixed):
     - Missing slave script after a script update/clear: red/amber card
       "Slavery script is missing from installed scripts. Update Scripts to
       restore `bot.slavery.bot_slave`." with `Update Scripts` button; disable
       Start selected and per-slave Start.
     - Validation errors for the active group show a compact amber summary
       "Fix group config before starting: <first error>" + `Edit group` link.
5. **Slave list** (cards, one per slave in group order):
   - **Leading:** selection checkbox (for launching) + avatar circle with
     username initial. At max/if tab already active selection may stay checked;
     start logic skips already-active tabs.
   - **Line 1:** `username` (bold) + status pill when a tab exists
     (`Ready`, `Starting`, `Running`, `Paused`, `Reconnecting`, `Completed`,
     `Stopped`, `Error`, `Stopped: staff detected`). Badges: `Taunter` if
     enabled; `Override` if any per-slave override differs from group.
   - **Line 2:** `@<resolved server>` · `Class: <charClass>` · resolved follow
     if overridden (`follow <name>`).
   - **Line 3:** rotation summary (`Skills 1,2,3,4`) + threshold summary
     (`HP < 50% → 2,3`, `MP < 30% → 4`, or `No HP/MP rules`) in muted small
     text, truncated to one line with ellipsis.
   - **Trailing actions:**
     - When no tab exists: overflow `⋮` with `Edit slave`, `Remove from group`.
     - When a tab exists: compact status-aware buttons matching tab controls
       (`Stop` while active; `Start`/`Restart` when stopped/error/completed;
       `Pause`/`Resume` when running/paused) + `Open tab` icon/button and
       overflow `Edit slave`, `Open tab`, `Remove from group`.
     - `Open tab` switches to Tabs with this tab active.
   - (**Running state:** card border/status dot uses status color; paused card
     gets amber-tinted border and `Paused` pill.)
6. **Add slave row / button** at bottom of list: `+ Add slave` opens Slave
   editor (§6.11). If group has no slaves: inline empty block "No slaves in
   this group yet." + `+ Add slave`.

**Launch behaviour (Start selected):**

1. Validate group and selected slaves: follow player, server, room > 0, at
   least one selected slave, each selected slave has username, password, and
   farm class; usernames unique in group and not equal to master (inline error
   with `Edit` link). Disabled Start explains first error.
2. For each selected slave:
   - If a managed tab for this `(group, slave)` already exists and is active
     (starting/running/relogin/paused/restarting/stopping), skip it and focus
     nothing (it keeps running).
   - If a managed tab exists but is idle/completed/stopped/error, call Start
     on that existing tab (no new slot needed).
   - Otherwise create a new tab for this slave (needs 1 tab slot).
3. **Tab slot check** uses `neededNewTabs` vs `maxTabs - openTabs`:
   - If too many: open `Not enough tab slots` dialog (§6.9). `Raise limit`
     sets `maxTabs = max(current maxTabs, openTabs + neededNewTabs)` rounded up
     to the next allowed value from `2 / 4 / 6 / 8` (never above 8) and then
     continues the launch. If required > 8, show `Too many tabs for Slavery`
     dialog instead.
4. **Master helper warning** appears when follow player has no matching open
   local tab, but does not block (master may run on another device/client;
   slaves will locate master in locked zones and goto master).
5. Create/start each selected slave tab and stay on the Slavery workspace.
   Toast: `Started 3 slave tabs`. Cards update live; Tabs strip also shows the
   new tabs (title `username`, subtitle `Slavery Slave` + `Slave` badge, group
   badge `Slave · <group name>` in the control card).
6. If a selected slave is already open/active, it is skipped; toast counts only
   newly started/restarted tabs.

**Per-slave tab behaviour in Tabs:**

- Tabs workspace rules (status, logs, telemetry, HP/MP, equipment, monsters,
  skills/CDR, resource pill, background banner) apply unchanged.
- Tab identity:
  - title: slave `username` (fallback `Slave`),
  - subtitle: `Slavery Slave` + `Slave` badge,
  - control card script row: `Slavery Slave` (`bot.slavery.bot_slave`) and
    `Slave · <group name>` badge.
- Control card adds `Pause`/`Resume`; status `Paused` uses amber/grey pill and
  dark/amber card accent. `taunt_error` shows amber inline line.
- Overflow: `Open slavery group` (navigates to Slavery with group selected)
  and `Edit slave config` (opens Slave editor; changes apply on next Start/
  Restart, current run keeps old settings) replace profile-specific items.
- Closing a slave tab from Tabs stops it and removes its tab; the slave card in
  Slavery immediately returns to "no tab" state (still configured, selectable
  again). Deleting a group or removing a slave stops and closes its tabs as
  described in §6.9.
- Pause all sets pause on each active slave tab in group. In `Paused` state the
  slave stops aggro, clears target, leaves combat, and keeps the connection
  alive. Resume clears pause and normal follow/fight loop continues. Pause does
  not persist across app restart.

**Runtime mapping (for implementation, not shown raw to user):**

- The app builds each slave tab from a snapshot of the group + slave, never
  from a Profile. Fields injected into the engine bot match what
  `bot.slavery.bot_slave` reads:
  - login: `username`, `password`, server = slave override or group server;
  - class: `char_class` → farm class, equipped at start;
  - `roomNumber` / `default_room_number` = slave room override or group room;
  - `follow_player` = slave follow override or group follow player;
  - `skills` = rotation string/list; `taunter` = bool;
  - `hp_operator`, `hp_threshold`, `hp_skills`, `mp_operator`, `mp_threshold`,
    `mp_skills`;
  - `targets_priority` (ordered string/list), `whitelist`, `locked_zones`,
    `copy_walk`, `auto_zone`;
  - runtime: auto-relogin ON, anti-mod ON, `cmdDelay` 500 ms, showDebug
    follows group/advanced? (default OFF, logs still show script log),
    auto-restart from group settings; shared `taunt_coordinator` per group;
    pause flags `is_paused` / `is_script_paused`.
- Workflow summary: slaves equip class, follow/copy master movement from
  `uotls` updates, goto master cell when out of cell; if master is in a locked
  zone the slave warns and checks each configured `locked_zones` map at the
  group room number to find and follow the master; in combat it cycles skills
  in order with HP/MP threshold checks, uses priority targets, auto-attack
  slot 0, buff-only when target has `Counter Attack`, and taunt rotation with
  Scroll of Enrage when enabled; auto-zone routing reacts to `zoneSet` events
  for the selected boss.

**States & edge cases:**

- **No groups:** empty state with `+ New group`.
- **Group with zero slaves:** overview shows `0 slaves`, Start disabled, slave
  list empty block; `+ Add slave` visible.
- **Script missing:** warning card + Update Scripts; slave cards still show
  config but start actions disabled.
- **Tab limit hit:** `Not enough tab slots` dialog with Raise limit (up to 8),
  Cancel, Open Settings.
- **Master offline/not local:** non-blocking note; slave logs handle goto/
  locked-zone check; group still launches.
- **Duplicate username:** inline validation error blocks Start until fixed.
- **Taunter without Scroll of Enrage:** tab logs taunt error amber line; group
  overview shows `No Scroll of Enrage: <username>`; slave keeps running
  non-taunt rotation (engine sets `taunt_error`, unregisters from rotation).
- **Mixed statuses:** summary counts cover all; Pause all only affects active
  tabs; Resume all only affects paused; Stop all confirms and stops active
  tabs (keeps tails/logs).
- **Edit while running:** show note at bottom of editor "Changes apply to new
  slave tabs or after Restart. Running tabs keep their current settings."
  Saving updates group config and any future starts; optional later `Apply to
  open tabs` is out of scope for v1.
- **App restart:** saved groups persist; open tabs are not auto-started (same
  as normal tabs); running/paused group runtime state is not restored.

---

### 6.11 Slavery group editor & Slave editor

**Entry:** `+ New group` / `Edit group` from Slavery workspace; `+ Add slave` /
`Edit slave` from group editor or slave card.

Full-screen scroll page/sheet with sticky bottom `Save group` (or `Save slave`
when editing a slave standalone) and `Cancel`/back. Inline validation; errors
stay attached to fields; Save disabled or shows errors until valid. Back with
unsaved edits asks `Discard changes?`.

**A. Group editor**

- **Section A — Group & master**
  - `Group name` (text, required; default `My party`).
  - `Master / follow player` (text, required; AQW username, matching is
    case-insensitive; helper "Slaves follow this character and copy its
    movement. Start the master account from Tabs.").
  - `Server` (combobox + `Fetch servers` button, same loading/success/error
    states as Profile Editor; required; default from Settings default server).
  - `Room number` (number > 0; default 9099; helper "Private room used to
    check whether the master is in a locked zone.").
  - `Target priority` (ordered text/chip input, comma-separated; default
    `Defense Drone,Staff of Inversion`; helper "Monster names in priority
    order; the first matching target is preferred."). Show parsed chips in
    order with remove (×), input placeholder `Add monster name`.
  - `Drop whitelist` (chip input; default chips `Treasure Chest`, `Void
    Aura`; helper "Items slaves may pick up; added to engine drop whitelist.").
  - `Locked zones` (chip input; default chips `ultraezrajal`, `ultrawarden`,
    `ultraengineer`, `doomvault`, `doomvaultb`, `championdrakath`,
    `tercessuinotlim`, `icestormunder`; text link `Restore defaults`; helper
    "Maps checked at the group room number when the master cannot be reached
    due to a locked zone.").
- **Section B — Movement & combat**
  - `Copy master movement` switch (default ON; helper "Slaves copy the
    master's cell/pad/walk position updates. Turn off if slaves should stay
    put until the master enters their cell.").
  - `Auto-zone routing` select: `None` (default), `Astral Empyrean`,
    `Dark Carnax`, `Ultra Dage`, `Queen Iona`, `Vordred`; helper "Automates
    zone A/B transitions for the selected boss when the room sends a zoneSet
    event. Use None for normal following.".
- **Section C — Group runtime**
  - `Auto-relogin` switch (default ON, helper "Reconnect automatically if a
    slave loses connection.").
  - `Auto-restart` switch (default ON); sub-fields shown when ON:
    `Restart delay (seconds)` default 30, `Max attempts` default 3 (`0` =
    unlimited); helper "Restart stopped/ended slave tabs automatically (unless
    you pressed Stop or anti-mod triggered).".
  - `Anti-mod` switch (default ON; helper "Stop immediately and do not
    reconnect if a staff member is detected."). Shown as default-on and
    editable for group; applies to all slaves.
- **Section D — Slaves**
  - List of configured slaves (same summary rows as workspace without launch
    controls): index/avatar, username, class, badges (`Taunter`, `Override`),
    resolved follow/server/room if overridden, rotation + threshold summary,
    actions `Edit` and `Remove` (confirm per §6.9).
  - Optional reorder up/down arrows (order is display/registration order for
    taunt rotation; stable otherwise).
  - Button `+ Add slave` opens Slave editor.
  - Empty block "No slaves yet. Add at least one slave to run this group."
- **Sticky footer:** `Save group` (primary), `Cancel`; when editing a saved
  group with open tabs show helper above footer "Changes apply to new slave
  tabs or after Restart.".

**B. Slave editor**

Opened from group editor (edits draft; `Save slave` returns to group editor
with draft updated, overall Save group persists) or from workspace/slave tab
(`Save` persists immediately to group). Fields:

- **Section A — Account & class**
  - `Username` (text, required; must be unique within group, must not equal
    group follow player; helper "AQW account for this slave.").
  - `Password` (masked password with show/hide eye; required; helper "Stored
    locally on this device; never logged or exported without explicit
    password export option.").
  - `Farm class` (searchable combobox/text, required; default suggestion
    `Legion Revenant`; helper "Class equipped when the slave starts. e.g.
    Legion Revenant, Lord of Order.").
- **Section B — Skills & thresholds**
  - `Skills rotation` (text/chip input, default `1,2,3,4`; helper
    "Comma-separated skill slot numbers cast in order. Allowed 1–5. Slot 0
    auto-attack is added automatically. Slot 5 = Scroll of Enrage when
    Taunter is ON. Invalid/empty falls back to 1,2,3,4."). Validation: tokens
    digits 1–5; if Taunter ON, slot 5 is appended automatically if missing.
  - `Taunter (Scroll of Enrage)` switch (default OFF; helper "Joins the shared
    taunt rotation for this group. Requires Scroll of Enrage in inventory;
    auto-equips it and adds slot 5. Skips while the player has Elegy of
    Madness or Seed Planted.").
  - `HP rule` row:
    - `Operator` select `<` (below) or `>` (above), default `<`.
    - `Threshold %` number 0–100, default 0 (helper "0 disables rule.").
    - `Skills` text (e.g. `2,3`; comma-separated slots 1–5 allowed; helper
      "Optional skills to use when HP condition matches; empty means normal
      rotation is unaffected.").
  - `MP rule` row: same controls (`Operator`, `Threshold %` 0–100, `Skills`),
    default `<`, `0`, empty.
  - **Resolved preview** card (read-only): `Resolves to: follow <name> @
    <server> · room <number> · class <farmClass> · rotation <skills> · taunt
    <on/off>`, updating as fields change.
- **Section C — Overrides (collapsed by default, expandable)**
  - `Follow player override` (text; empty = inherit group master).
  - `Server override` (combobox; empty = inherit group server).
  - `Room override` (number; empty = inherit group room).
  - Helper "Leave blank to use group values. Overrides apply only to this
    slave.".
- **Sticky footer:** `Save slave` / `Save`, `Cancel`; standalone `Delete
  slave` danger text action (confirm per §6.9; if tab open, stops and closes
  it). Back with unsaved edits asks discard.

**Validation summary (shown inline and as first-error helper):**

- Group: name non-empty, follow player non-empty, server non-empty, room
  numeric > 0, targets non-empty? (may be empty; empty means any target),
  locked zones/whitelist free chips.
- Slave: username non-empty, password non-empty, farm class non-empty, rotation
  tokens valid 1–5 if provided, HP/MP threshold 0–100 when rule enabled and
  skills tokens valid 1–5, operator `<` or `>`.
- Cross-field: duplicate slave usernames in group; slave username equals
  follow player (warn/error "Slave username must differ from master.").

---

## 7. Key user flows

### 7.1 First launch → first running bot

1. Splash/Launch → Onboarding.
2. Accept disclaimer.
3. `Set up background running` → permission screen (§6.1a): allow
   notifications + battery optimization (or `Skip for now` / `Continue
   anyway`; limited banner remains on Tabs).
4. `Download Scripts` → progress → success.
5. `Add account` → Profile Editor → fill username/password, fetch servers &
   pick server, pick script, farm/solo class, save.
6. `Continue to Tabs` → `+ New Tab` wizard preselected profile → pick script →
   review → `Create & Start`.
7. Tab status: Starting → Logging in → Loading character → Running; telemetry
   fills; logs stream.
8. Backgrounding app shows foreground notification.

### 7.2 Open second tab (different account)

1. Tabs → `+`.
2. Pick existing profile 2 (or create new).
3. Pick script → `Create & Start`.
4. Tab strip shows both with independent status dots; switching tabs swaps
   telemetry/log; both run concurrently.

### 7.3 Stop / close a tab

1. Active tab → `Stop` → status Stopping → Stopped; buttons switch to Start.
2. Close `×` on a running tab → confirm Stop & Close → session stops, tab and
   log removed; neighbor tab becomes active.
3. Foreground notification `Stop all` → confirm → all tabs stopped, notification
   clears.

### 7.4 Update scripts

1. Scripts screen → `Update Scripts`.
2. Card transitions checking → downloading (progress) → applying → done with
   new commit; list refreshes.
3. If up to date → green "Scripts are up to date".
4. If failed → red error card, installed scripts remain usable, `Retry`.

### 7.5 Relogin & restart visibility

1. While running, network drops → status `Reconnecting in 35s (1)` amber banner
   in telemetry; log shows `[relogin] attempt 1 in 35 secs...`.
2. When engine gives up or script ends and Auto-restart is on → status
   `Restarting (1/3)…`; after delay logs show a fresh session.
3. If user taps `Stop` during any wait → immediately transitions to Stopping →
   Stopped and no further restart occurs.
4. If anti-mod triggers → status `Stopped: staff detected`; no auto-restart;
   error-style dismissible banner in control card.

### 7.6 Edit a profile while a tab is open

1. Tab overflow → `Edit profile` (or Profiles → Edit).
2. Change solo class + auto-restart delay → Save.
3. Snackbar/info "Saved. Changes apply when this tab starts again." Tab keeps
   current run.

### 7.7 Run a Slavery group (master + slaves)

1. User starts the master account from Tabs (or already has it running on
   another client/device).
2. Bottom nav → **Slavery**. If first time: `+ New group` → group editor
   (§6.11): enter group name, master/follow player, server (Fetch servers),
   room, target priority, whitelist, locked zones, movement/auto-zone, runtime;
   add slaves via `+ Add slave` (username, password, farm class, rotation,
   taunter, HP/MP rules, overrides) → `Save group`.
3. Workspace shows group overview + slave cards. User selects slaves (default
   all selected) and taps `Start selected (N)`.
4. If new tabs would exceed `maxTabs`, dialog `Not enough tab slots` appears:
   `Raise limit` (up to 8) continues launch, or `Open Settings`/`Cancel`.
   If required tabs > 8, message asks to close tabs or select fewer slaves.
5. App creates/starts slave tabs with `Slavery Slave` script; remains on
   Slavery workspace. Status counts update (`Starting → Running`), slave cards
   show status pills, taunt rotation strip shows enrolled/active taunter.
   Toast `Started N slave tabs`.
6. User can tap `Open tab` on a slave card to jump to Tabs and read its log/
   telemetry, or use `Pause all` / `Resume all` / `Stop all` from Slavery
   workspace. Starting the slave tab directly from Tabs after Stop also works.
7. Closing a slave tab in Tabs removes it; slave card returns to selectable
   state. `Stop` keeps the tab open and lets the group restart it later.

### 7.8 Edit or delete a Slavery group while slaves are open

1. Slavery → group overflow `Edit group` or `Edit slave config`.
2. Change rotation/HP rule/add slave → `Save group`/`Save slave`. Note shown:
   "Changes apply to new slave tabs or after Restart. Running tabs keep their
   current settings." Open slave tabs keep running with old snapshot.
3. Removing a slave with an open tab → confirm "This stops and closes its
   open tab." Tab removed; slave removed from group.
4. Deleting group with open tabs → confirm "Delete `<group>`? This stops and
   closes N slave tabs." All its tabs stop/close; Slavery shows empty state or
   next group.

---

## 8. Component & field reference (for mockup annotations)

### 8.1 Tab strip item
Fields: status dot, title (profile name or username), subtitle (script short
name), close button `×`, active style, optional running pulse.

### 8.2 Control card
Fields: avatar/initial, username, server, status pill, script name, script
module path, primary action button, secondary actions, overflow menu, inline
error/banner.

### 8.3 Telemetry card
Fields: HP current/max + bar, MP current/max + bar, map, cell, pad, deaths,
elapsed time, connection indicator, relogin banner (attempt, countdown),
restart banner (attempt/max). Below the summary card: expandable telemetry
panels and the four telemetry modal launcher tiles (`Inventory`, `Bank`,
`Temp inventory`, `Auras`).

### 8.4 Log panel
Fields: title `Log`, line count, toolbar actions, level filter chips, search
input + match count, log rows (`timestamp`, `level`, `text`), follow toggle /
`Jump to latest` pill, truncated-buffer footer, empty state, clear action.
Row color rules: INFO default, WARN amber, ERROR red, CHAT violet, DEBUG grey.

### 8.5 Profile form field table

| Field | Control | Required | Default | Notes |
|---|---|---|---|---|
| Profile name | text | yes | username | display name |
| Username | text | yes | — | AQW account |
| Password | password | yes | — | secure storage, show/hide |
| Server | combobox + fetch | yes | Default server | case-insensitive |
| Room number | number | no | 9099 | private room |
| Script | picker row | yes | — | module id |
| Farm class | combobox/text | no | Default farm class | item name |
| Solo class | combobox/text | no | Default solo class | item name |
| Drop whitelist | chips input | no | `[]` | auto-loot list |
| Auto relogin | switch | — | ON | engine relogin |
| Auto restart | switch + delay + max attempts | — | ON / 30 / 3 | app supervisor; 0 max = unlimited |
| Restart on AFK | switch | — | ON | advanced |
| Anti-mod | switch | — | ON | stop on staff |
| Mute spam warnings | switch | — | ON | |
| Show chat | switch | — | ON | log chat lines |
| Show debug | switch | — | OFF | verbose |
| Show log | switch | — | ON | script logs |
| Follow player | text | no | empty | advanced |
| Slaves | chips/comma list | no | `[]` | advanced |
| Respawn cell / pad | 2 text inputs | no | empty | advanced |
| Command delay | number (ms) | no | 1000 | advanced |
| Script config | dynamic fields or JSON | no | `{}` | only if script declares |

### 8.6 Script card
Fields: favorite star, name, module path, description, category badge, party
badge (`Solo`/`Party ×4`/`Launcher`), `Needs config` badge, overflow menu.

### 8.7 Script detail sheet
Fields: name, module path (copy), category, party size, full description,
requirements/warnings, bundle update info, primary `Use in new tab`, favorite
toggle.

### 8.8 Resource usage (global, aggregate only)
Visible on every top-level screen in the app bar:
- `CPU <n>%` — total CPU usage of the app across all tabs.
- `RAM <n> MB` — total memory usage of the app across all tabs.
- Combined pill `CPU 12% · RAM 184 MB`; compact variant `12% · 184 MB` only
  if space is tight (keep units in detail sheet).
- Never show per-tab CPU/RAM anywhere; the detail sheet explicitly labels
  "Total app usage (all tabs)" and shows the two big numbers + a refresh/time
  hint (`Updated 1s ago`).
- Offline/unavailable state: `CPU — · RAM —` (muted), not zeros.
- Color rule: neutral text; optionally amber CPU ≥ 80% or RAM highlight on
  high usage (designer choice; avoid alarmist red in normal mockups).

### 8.9 Expandable telemetry panels
All three live between the telemetry summary card and the log panel:
- **Header row (collapsed):** icon, title, one-line summary, chevron.
  Titles/summaries:
  - `Equipped gear` — e.g. `Class: Legion Revenant · 6 items`.
  - `Monster telemetry` — e.g. `3 alive · 5 in area`.
  - `Skills & cooldown` — e.g. `CDR 32%` (no ready-count summary).
- **Equipped gear rows:** slot label, item name, enhancement pill, optional
  `Lv/Rarity` meta, `No enhancement` muted text.
- **Monster rows:** name, id chip, cell chip, HP bar + `cur/max` + `%`, alive
  state, optional `Target` highlight, aura icon/count.
- **Skill rows:** slot badge, name, type/target tag, mana cost, cooldown
  progress bar + remaining/effective values, `Ready`/`On cooldown` state,
  optional `base → effective` CD line; top strip `CDR x%` (cap hint) and
  `Mana x1.x` when available. No `Ready n/m`, `N ready`, or other ready-skill
  count is shown.
- Expand/collapse animation; only one expanded at a time (accordion), each
  panel has its own empty/offline message as described in §6.2.

### 8.9a Telemetry detail modal components
- **Launcher tiles:** four compact tiles under the expandable panels:
  `Inventory` (item count, optional `used/cap`), `Bank` (item count), `Temp
  inventory` (item count), `Auras` (active count). Each has icon, label, count.
- **Modal shell:** close `×`, icon/title, live count/metadata, search bar,
  category/scope chips, live list, read-only helper, optional `Copy visible
  list`, empty/offline/no-results states. Full-screen bottom sheet on phone;
  centered modal/drawer on tablet/desktop.
- **Item rows (Inventory/Bank/Temp):** icon/fallback glyph, item name, `×Qty`,
  type/category chip, `Equipped` (Inventory) or `Temporary` (Temp) or
  `In bank` (Bank) badge, enhancement pill, optional `Lv/Rarity` meta, chevron
  for expanded details. Expanded block: description, item id, type/slot,
  level, rarity, DPS/range, enhancement name/level/rarity, element, stack
  limit, flags.
- **Item modal header metadata:** Inventory = count + `Gold <formatted>` when
  available; Bank = count + `Loading bank…` row while bank load incomplete;
  Temp = count + helper text.
- **Aura scope switch:** `Self` / `Monsters`; Self list sorted by `Expiring
  soon` (default) or `Name A–Z`; Monsters grouped by monster name + id/state +
  aura count.
- **Aura rows:** icon/fallback, name, live `mm:ss` countdown or `No expiry`,
  optional expiry progress bar, `×Stacks` badge when ≠1, `Value N` chip when
  >0, optional source spell/type chip, chevron for details (source spell,
  type, duration, applied/expiration time, stacks, value, full name).
- **States:** per-modal loading/offline/empty/no-results messages as defined
  in §6.2a; preserve search/filter/scroll/expanded rows across live updates.

### 8.10 Picker components
- **Player picker (`Choose player`):** header + step, sticky search, sort chips,
  profile cards (avatar, profile name, username@server, open-tab badge, farm/
  solo class pills, selected check, `No script set yet` warning), create-new
  row, manage link, sticky footer with selection + `Continue`, empty state.
- **Script picker (`Choose script`):** header + step, sticky search, category
  chips, sections (Recent / Favorites / All), script rows (name, star,
  description, badges: category / party / needs-config / launcher / slavery,
  info icon, selected check), update-available banner, not-installed /
  no-results / skeleton states, sticky footer with selection + `Continue` +
  optional `Open script settings`.

### 8.11 Slavery components
- **Group selector chip:** group name, aggregate status dot, active state.
- **Group overview card:** group name/menu, master/server/room/slave summary,
  derived master profile chip + non-blocking master note, status counters,
  taunt rotation strip (enrolled count, active taunter, missing-scroll warning),
  `N selected` + Select all/Clear, Start selected, Pause all/Resume all,
  Stop all, Open first slave tab, warning cards (missing script, config error).
- **Slave card:** launch checkbox, avatar initial, username, status pill,
  `Taunter`/`Override` badges, resolved server/class/follow, rotation +
  threshold summary, status-aware actions (`Open tab`, Start/Stop/Restart,
  Pause/Resume) and overflow (`Edit slave`, `Open tab`, `Remove from group`).
- **Taunt rotation strip:** enrolled count, active username, state
  (`waiting for slave tabs`, running), helper text, no-scroll warning chip.
- **Slavery tab badge:** `Slave · <group name>` shown in Tabs control card;
  `Slave` badge in tab strip subtitle.
- **Threshold rule editor:** operator select (`<`/`>`), threshold % numeric
  0–100, skills comma input, inline helper/validation.
- **Chip editors:** target priority (ordered), drop whitelist, locked zones
  with add/remove and `Restore defaults`.

### 8.12 Slavery field reference

**Group fields**

| Field | Control | Required | Default | Notes |
|---|---|---|---|---|
| Group name | text | yes | `My party` | display name |
| Master / follow player | text | yes | — | AQW username, case-insensitive |
| Server | combobox + fetch | yes | Default server | inherited by slaves w/o override |
| Room number | number | yes | 9099 | locked-zone check room |
| Target priority | ordered chips/text | no | `Defense Drone,Staff of Inversion` | order matters |
| Drop whitelist | chips | no | `Treasure Chest`, `Void Aura` | items slaves may loot |
| Locked zones | chips | no | 8 defaults (see §6.11) | maps checked when master unreachable |
| Copy master movement | switch | — | ON | copy `uotls` cell/pad/walk updates |
| Auto-zone routing | select | — | None | None / Astral Empyrean / Dark Carnax / Ultra Dage / Queen Iona / Vordred |
| Auto relogin | switch | — | ON | engine relogin for slaves |
| Auto restart | switch + delay + max | — | ON / 30s / 3 | 0 max = unlimited |
| Anti-mod | switch | — | ON | stop on staff |

**Slave fields**

| Field | Control | Required | Default | Notes |
|---|---|---|---|---|
| Username | text | yes | — | unique in group, != master |
| Password | password | yes | — | masked, stored locally |
| Farm class | combobox/text | yes | suggestion `Legion Revenant` | equipped at start |
| Skills rotation | text/chips | no | `1,2,3,4` | slots 1–5; 0 auto-attack automatic |
| Taunter (Scroll of Enrage) | switch | — | OFF | shared rotation, auto slot 5, needs scroll |
| HP operator / threshold / skills | select / number / text | no | `<` / `0` / empty | threshold 0 disables |
| MP operator / threshold / skills | select / number / text | no | `<` / `0` / empty | threshold 0 disables |
| Follow player override | text | no | empty = group | per-slave |
| Server override | combobox | no | empty = group | per-slave |
| Room override | number | no | empty = group | per-slave |

**Resolved slave runtime attributes** (implementation reference):
`username`, `password`, `char_class`/farm class, server override or group
server, `default_room_number`, `follow_player`, `skills`, `taunter`,
`hp_operator`, `hp_threshold`, `hp_skills`, `mp_operator`, `mp_threshold`,
`mp_skills`, `targets_priority`, `whitelist`, `locked_zones`, `copy_walk`,
`auto_zone`, `taunt_coordinator` (shared per group), pause flags.

---

## 9. ASCII wireframes (phone portrait)

### 9.1 Tabs workspace — running tab

```
┌──────────────────────────────────┐
│ AQW Bot          Scripts ●  ⚙    │
├──────────────────────────────────┤
│ [● player1     ×] [+ tab2 ×] [+] │
│  Ultra Warden                    │
├──────────────────────────────────┤
│ (P) player1 @Alteon   [● Running]│
│     Ultra Warden                 │
│     bot.ultra.ultra_warden   ⋮   │
│  [ Restart ]  [ Edit ]  [ Stop ] │
├──────────────────────────────────┤
│ HP ████████████░░ 8,420/9,999    │
│ MP ████████░░░░░░    72/100      │
│ Map ultrawarden  Cell r2  Pad L  │
│ Deaths 0        Elapsed 00:12:34 │
├──────────────────────────────────┤
│ Log · 184 lines   🔍 ⏸ ⎘ 🗑      │
│ (All) Info  Warn  Error  Chat    │
│ ┌──────────────────────────────┐ │
│ │12:01:02 INFO  Connecting... │ │
│ │12:01:04 INFO  Connected     │ │
│ │12:01:07 WARN  relogin ...   │ │
│ │12:01:09 ERROR Failed ...    │ │
│ └──────────────────────────────┘ │
│               [ Jump to latest ↓]│
├──────────────────────────────────┤
│ Tabs Slavery Scripts Profiles ⚙  │
└──────────────────────────────────┘
```

### 9.2 Tabs workspace — empty state

```
┌──────────────────────────────────┐
│ AQW Bot                     ⚙    │
├──────────────────────────────────┤
│                                  │
│            [ + ]                 │
│      No bot tabs yet             │
│  Create a tab to pick an account │
│          and a script.           │
│                                  │
│         [ + New Tab ]            │
│                                  │
├──────────────────────────────────┤
│ Tabs Slavery Scripts Profiles ⚙  │
└──────────────────────────────────┘
```

### 9.3 Script Library with update card

```
┌──────────────────────────────────┐
│ Scripts                          │
├──────────────────────────────────┤
│ Installed · a1b2c3d              │
│ Updated 2h ago · 42 scripts      │
│ [ ↻ Update Scripts ]   Rollback  │
│ Source: letsssgoo/... @ apps     │
├──────────────────────────────────┤
│ 🔍 Search scripts…               │
│ (All) Favorites Classes Ultra …  │
├──────────────────────────────────┤
│ ★ Ultra Warden          Solo  ⋮  │
│   bot.ultra.ultra_warden         │
│   Ultra boss routine with 4-slot │
│   loadouts.                      │
├──────────────────────────────────┤
│ ☆ Void Aura             Solo  ⋮  │
│   bot.void_aura                  │
│   Farm Void Aura essences.       │
├──────────────────────────────────┤
│ Tabs Slavery Scripts Profiles ⚙  │
└──────────────────────────────────┘
```

### 9.4 Profile Editor (partial)

```
┌──────────────────────────────────┐
│ ← Edit profile                   │
├──────────────────────────────────┤
│ PROFILE                          │
│ Profile name  [ Main farmer    ] │
│ Username      [ player1        ] │
│ Password      [ ••••••••    👁 ] │
│ Server        [ Alteon       ▾ ] │
│               [ ↻ Fetch servers ]│
│ Room number   [ 9099           ] │
│ Script        Ultra Warden       │
│               [ Change ]         │
│                                  │
│ CLASSES & DROPS                  │
│ Farm class    [ Legion Revenant] │
│ Solo class    [ Void HighLord  ] │
│ Drop whitelist                   │
│ [Gem of Nulgath ×] [ + Add ]     │
│                                  │
│ BEHAVIOUR                        │
│ Auto relogin            [ ON  ]  │
│ Auto restart            [ ON  ]  │
│   Delay (s)  [ 30 ] Attempts [3] │
│ Anti-mod                [ ON  ]  │
│ Show chat               [ ON  ]  │
│ Show debug              [ OFF ]  │
│ ▸ Advanced                       │
├──────────────────────────────────┤
│        [ Save profile ]          │
└──────────────────────────────────┘
```

### 9.5 Settings (partial)

```
┌──────────────────────────────────┐
│ Settings                         │
├──────────────────────────────────┤
│ SCRIPT SOURCE                    │
│ Repository [ letsssgoo/aqw-... ] │
│ Ref        [ apps              ] │
│ Token      Token saved  [Remove] │
│ Auto-check updates      [ ON  ]  │
│ [ Update scripts now ]           │
│ [ Restore previous scripts ]     │
│                                  │
│ DEFAULTS                         │
│ Default server [ Alteon       ▾] │
│ Room number    [ 9099          ] │
│ Max open tabs  [ 4         ▾ ]   │
│                                  │
│ BACKGROUND                       │
│ Keep running in background [ON]  │
│ Battery optimization: Allowed    │
│ Notify on finish/error     [ON]  │
├──────────────────────────────────┤
│ Tabs Slavery Scripts Profiles ⚙  │
└──────────────────────────────────┘
```

### 9.6 Tabs workspace — telemetry expanded + resource pill

```
┌──────────────────────────────────┐
│ AQW Bot    12% · 184MB Scripts ● ⚙│
├──────────────────────────────────┤
│ [● player1     ×] [+]            │
├──────────────────────────────────┤
│ (P) player1 @Alteon   [● Running]│
│     Ultra Warden                 │
│  [ Restart ]  [ Edit ]  [ Stop ] │
├──────────────────────────────────┤
│ HP ████████████░░ 8,420/9,999    │
│ MP ████████░░░░░░    72/100      │
│ Map ultrawarden Cell r2   Pad L  │
├──────────────────────────────────┤
│ ▸ Equipped gear  Class: LR · 6   │
├──────────────────────────────────┤
│ ▸ Monster telemetry  3 alive · 5 │
├──────────────────────────────────┤
│ ▾ Skills & cooldown     CDR 32%  │
│   CDR 32% (cap 50%)   Mana x1.0  │
│   [0] Malevolent Burst  aa  Ready│
│       ─────────────────── 0.0s   │
│   [1] Atramentous Shade 4.2/6.0s │
│       ███████░░░░ On cooldown    │
│       base 6.0s → eff 4.1s       │
│   [2] Buff Skill        Ready    │
│   [5] Scroll of Enrage 12s       │
├──────────────────────────────────┤
│ [Inventory 34] [Bank 120] [Temp 4]│
│ [Auras 2]                        │
├──────────────────────────────────┤
│ Log · 184 lines   🔍 ⏸ ⎘ 🗑      │
│ (All) Info  Warn  Error  Chat    │
│ 12:01:02 INFO  Connecting...     │
│ 12:01:04 INFO  Connected         │
├──────────────────────────────────┤
│ Tabs Slavery Scripts Profiles ⚙  │
└──────────────────────────────────┘
```

### 9.7 Player picker (Step 1 of New Tab)

```
┌──────────────────────────────────┐
│ ←  Choose player      Step 1/3   │
├──────────────────────────────────┤
│ 🔍 Search profiles…              │
│ (Recently used) Name A–Z         │
├──────────────────────────────────┤
│+ Create new profile              │
├──────────────────────────────────┤
│ (P) Main farmer          ✓       │
│     player1 @ Alteon             │
│     [Farm: Legion Rev] [Solo: VHL]│
│     1 tab open                    │
├──────────────────────────────────┤
│ (A) Alt account                  │
│     player2 @ Twilly             │
│     [Farm: ArchPaladin] [Solo: —]│
│     No script set yet             │
├──────────────────────────────────┤
│ Manage profiles                   │
├──────────────────────────────────┤
│ Selected: Main farmer  [Continue]│
└──────────────────────────────────┘
```

### 9.8 Script picker (Step 2 of New Tab)

```
┌──────────────────────────────────┐
│ ←  Choose script      Step 2/3   │
├──────────────────────────────────┤
│ 🔍 Search scripts…               │
│ (All) Favorites Recent Ultra …   │
│ ⚠ Script updates available Update│
├──────────────────────────────────┤
│ RECENT                           │
│ ★ Ultra Warden         Solo  ✓   │
│   Ultra boss routine...          │
│   [Ultra] [Party ×4]             │
├──────────────────────────────────┤
│ FAVORITES                        │
│ ☆ Void Aura            Solo  ○   │
│   Farm Void Aura essences.       │
│   [Other] [Solo]                 │
├──────────────────────────────────┤
│ ALL SCRIPTS                      │
│ ☆ Darkon All           Launcher ○│
│   Run all Darkon mats...         │
│   [Darkon] [Launcher] [Needs cfg]│
├──────────────────────────────────┤
│ Selected: Ultra Warden [Continue]│
│ “This script has extra settings” │
└──────────────────────────────────┘
```

### 9.9 Run in background permission screen

```
┌──────────────────────────────────┐
│ ← Run bots in the background     │
├──────────────────────────────────┤
│          [ illustration ]        │
│ Keep bots running when you're away│
│ Android pauses apps in background│
│ to save battery. Allow AQW Bot...│
├──────────────────────────────────┤
│ Notifications        [ Not allowed]│
│ Shows ongoing notification and   │
│ alerts on finish/error.  [ Allow ]│
├──────────────────────────────────┤
│ Battery optimization [ Optimized ]│
│ Stops Android from pausing bot.  │
│           [ Allow background ]   │
├──────────────────────────────────┤
│ Background app activity (OEM)    │
│ Extra limit added by phone maker.│
│                    [ Open settings]│
├──────────────────────────────────┤
│ ℹ Change these later in Settings │
├──────────────────────────────────┤
│ ⚠ Some limits are still active.  │
│   Bots may pause when screen off.│
│         [ Continue anyway ]      │
│         Try again   Skip for now │
└──────────────────────────────────┘
```

**System prompts (mini-frames / annotations):**

```
┌──────────────────────────────────┐
│  Allow AQW Bot to send           │
│  notifications?                  │
│                                  │
│       [ Don't allow ] [ Allow ]  │
└──────────────────────────────────┘

┌──────────────────────────────────┐
│  Battery optimization            │
│  AQW Bot                     [●] │
│  Don't optimize                  │
│  Optimize  (battery saver)       │
└──────────────────────────────────┘
```

### 9.10 Tabs workspace — background-limited banner

```
┌──────────────────────────────────┐
│ AQW Bot   12% · 184MB Scripts ● ⚙│
├──────────────────────────────────┤
│ [● player1   ×] [+]              │
├──────────────────────────────────┤
│ ⚠ Background running is limited —│
│   bots may pause when screen off.│
│                   [ Fix ]    ×   │
├──────────────────────────────────┤
│ (P) player1 @Alteon  [● Running] │
│ ... tab content ...              │
└──────────────────────────────────┘
```

### 9.11 Slavery workspace

```
┌──────────────────────────────────┐
│ Slavery   12% · 184MB Scripts ● ⚙│
├──────────────────────────────────┤
│ [Ultra Party ●] [Farm] [+ New]   │
├──────────────────────────────────┤
│ ULTRA PARTY                  ⋮   │
│ Master @yuvy · Twilly · 9919 · 4│
│ Master profile: Main (tab open)  │
│ Running 2 · Paused 1 · Stopped 1│
│ Taunt rotation · 2 enrolled      │
│ Active: puvy · Scroll ready      │
│ 4 selected  Select all / Clear   │
│ [ Start selected (4) ] [Stop all]│
│ [ Pause all ]  [ Open tab ]      │
├──────────────────────────────────┤
│ [✓] (P) puvy   [● Running] [Open]│
│     @Twilly · Class: Legion Rev. │
│     Taunter · Skills 1,2,3,4     │
│     HP < 50% → 2,3               │
├──────────────────────────────────┤
│ [✓] (A) pavy   [‖ Paused] [Open] │
│     @Twilly · Class: Lord of Order│
│     Taunter · Skills 1,2,3,4,5   │
├──────────────────────────────────┤
│ [✓] (B) povy   [○ Stopped] [Open]│
│     @Twilly · Class: Legion Rev. │
├──────────────────────────────────┤
│        [ + Add slave ]           │
├──────────────────────────────────┤
│ Tabs Slavery Scripts Profiles ⚙  │
└──────────────────────────────────┘
```

### 9.12 Slavery group editor (partial)

```
┌──────────────────────────────────┐
│ ← Edit slavery group             │
├──────────────────────────────────┤
│ GROUP & MASTER                   │
│ Group name  [ Ultra Party      ] │
│ Master      [ yuvy             ] │
│ Server      [ Twilly          ▾] │
│             [ ↻ Fetch servers ]  │
│ Room        [ 9919             ] │
│ Target priority                  │
│ [Defense Drone ×] [Staff ×] [+]  │
│ Drop whitelist                   │
│ [Treasure Chest ×] [Void Aura ×] │
│ Locked zones                     │
│ [ultraezrajal ×] [ultrawarden ×] │
│ [Restore defaults]               │
│                                  │
│ MOVEMENT & COMBAT                │
│ Copy master movement      [ ON ] │
│ Auto-zone routing  [ None     ▾] │
│                                  │
│ GROUP RUNTIME                    │
│ Auto relogin              [ ON ] │
│ Auto restart              [ ON ] │
│   Delay (s) [30] Attempts [ 3 ]  │
│ Anti-mod                  [ ON ] │
│                                  │
│ SLAVES (4)                       │
│ (P) puvy  Taunter   [Edit] [×]   │
│ (A) pavy  Override  [Edit] [×]   │
│ [ + Add slave ]                  │
├──────────────────────────────────┤
│ [ Save group ]        Cancel     │
└──────────────────────────────────┘
```

### 9.13 Slave editor (partial)

```
┌──────────────────────────────────┐
│ ← Edit slave                     │
├──────────────────────────────────┤
│ ACCOUNT & CLASS                  │
│ Username  [ puvy               ] │
│ Password  [ ••••••••        👁 ] │
│ Farm class[ Legion Revenant    ] │
│                                  │
│ SKILLS & THRESHOLDS              │
│ Skills rotation [ 1,2,3,4      ] │
│ Taunter (Scroll of Enrage) [ON]  │
│ HP rule  [< ▾] [50]% skills [2,3]│
│ MP rule  [< ▾] [ 0]% skills [ ]  │
│ Resolved: follow yuvy @ Twilly   │
│   room 9919 · Legion Revenant    │
│                                  │
│ ▸ Overrides (follow/server/room) │
├──────────────────────────────────┤
│ [ Save slave ]       [ Delete ]  │
└──────────────────────────────────┘
```

### 9.14 Inventory modal with expanded item

```
┌──────────────────────────────────┐
│ ×  Inventory        34 items     │
│    Gold 1,234,567                │
├──────────────────────────────────┤
│ 🔍 Search items…                 │
│ (All) Equipped Gear Classes …    │
├──────────────────────────────────┤
│ ▸ [icon] Legion Revenant   ×1    │
│          Class · Equipped        │
│ ▸ [icon] Gem of Nulgath    ×12   │
│          Item · Stackable        │
│ ▾ [icon] Blade of Awe      ×1    │
│          Weapon · Lv 100 · R7    │
│          Enhancement: Valiance   │
│          id 12345 · DPS 100      │
│          Description ...         │
│          Element: None           │
├──────────────────────────────────┤
│ [ Copy visible list ]            │
└──────────────────────────────────┘
```

### 9.15 Bank / Temp inventory modal states

```
┌──────────────────────────────────┐
│ ×  Bank              120 items   │
├──────────────────────────────────┤
│ Loading bank…        (if pending)│
│ 🔍 Search items…                 │
│ (All) Gear Classes Items Other   │
├──────────────────────────────────┤
│ ▸ [icon] Gem of Nulgath    ×40   │
│          Item · In bank          │
│ ▸ [icon] Exalted Apotheosis ×1   │
│          Weapon · Lv 100 · R8    │
│          Enhancement: Forge      │
├──────────────────────────────────┤
│ [ Copy visible list ]            │
└──────────────────────────────────┘

┌──────────────────────────────────┐
│ ×  Temp inventory      4 items   │
├──────────────────────────────────┤
│ 🔍 Search items…                 │
│ (All) Gear Classes Items Other   │
├──────────────────────────────────┤
│ ▸ [icon] Treasure Chest     ×3   │
│          Item · Temporary        │
│ ▸ [icon] Void Aura          ×1   │
│          Item · Temporary        │
├──────────────────────────────────┤
│ Empty: "No temporary items."     │
└──────────────────────────────────┘
```

### 9.16 Auras modal (Self / Monsters)

```
┌──────────────────────────────────┐
│ ×  Auras             2 active    │
├──────────────────────────────────┤
│ (Self)   Monsters                │
│ 🔍 Search auras…                 │
│ Sort: Expiring soon ▾            │
├──────────────────────────────────┤
│ ▾ [icon] King's Echo      0:42   │
│          ███████░░░  ×3 Value 5  │
│          Source: skill ...       │
│          Applied 12:00:01        │
│          Expires 12:00:43        │
│ ▸ [icon] Blood Ritual  No expiry │
├──────────────────────────────────┤
│ Empty: "No active auras."        │
└──────────────────────────────────┘
```

`Monsters` scope: groups auras under each monster header (`name · id ·
alive/dead · N auras`). Opened from a monster aura count, it lands on
`Monsters` scrolled to that monster.

---

## 10. Mockup deliverables (frames to draw)

Minimum frame set for the designer:

1. Onboarding / disclaimer + download scripts.
2. **Run in background permission screen** — Allowed/Ready state and
   Limited/amber state; plus mini-frames for Android notification prompt and
   battery optimization prompt/settings.
3. Tabs workspace — empty state.
4. Tabs workspace — running tab with logs (primary hero screen, includes
   resource pill `CPU · RAM` in the app bar and collapsed telemetry panels).
5. Tabs workspace — each expandable telemetry panel open (3 variants or one
   screen with annotations): Equipped gear, Monster telemetry, Skills &
   cooldown (with CDR; no ready-count summary).
6. Resource usage detail sheet (`CPU` + `RAM`, total app usage).
7. Tabs workspace — background-limited warning banner (`Fix` / dismiss).
8. Tabs workspace — reconnecting banner + `Restarting (1/3)` variant.
9. Tabs workspace — error state + staff-detected state.
10. **Player picker** — `Choose player` (Step 1) with search, cards, selected
    state, empty state.
11. **Script picker** — `Choose script` (Step 2) with search, category chips,
    recent/favorites sections, badges, selected state, not-installed / no-results
    / skeleton states.
12. New Tab wizard — Step 3 Review & start (with pickers in frames 10–11).
13. Profiles list (+ empty state).
14. Profile Editor — default view and expanded Advanced view; server fetch
    loading/error.
15. Script Library — installed state, update in-progress, update error/offline,
    no scripts empty state.
16. Script detail bottom sheet.
17. Settings — all sections (includes Background running status card).
18. Close/stop confirmation dialogs + update warning dialog.
19. Android foreground notification + completion notification (visual).
20. **Slavery workspace** — empty state; configured group with running,
    paused, reconnecting, stopped slave cards; taunt rotation strip; warning
    states (missing script, config error, no Scroll of Enrage); tab-slot-limit
    dialog.
21. **Slavery group editor** — full sections (group/master, movement/combat,
    group runtime, slaves list) and **Slave editor** — account/class, skills &
    thresholds, overrides expanded, validation errors.
22. **Slave tab in Tabs** — control card with `Slave · <group>` badge,
    Pause/Resume, `Paused` status, `taunt_error` line; plus `Not enough tab
    slots` dialog and delete/stop/remove confirmations.
23. **Telemetry detail modals** — Inventory (default, expanded item detail,
    filters/search, empty/offline), Bank (`Loading bank…`, populated, empty),
    Temp inventory (populated, empty); shared read-only layout and launcher
    tiles on Tabs.
24. **Auras modal** — Self scope with countdown/stacks/value, Monsters scope
    grouped by monster, expanded aura detail, empty/offline states.
25. Tablet/landscape two-pane variant (optional).

Each frame should show status bar (mock time/battery), bottom nav active item,
and both light/dark if time permits (dark is canonical).

---

## 11. Acceptance criteria (for design review)

Design passes if a reviewer can answer "yes" to all:

1. Can a user create a profile with username, password, server (with fetch),
   farm class, solo class, whitelist, and all behaviour toggles?
2. Is it obvious how to open, switch, and close multiple independent tabs, and
   what happens to a running tab when closed?
3. Is the **Update Scripts** action visible, with progress / up-to-date /
   error / offline states and source ref shown?
4. Does every tab show its own live log, with filter/search/copy and empty
   state?
5. Are all states (`Ready`, `Starting`, `Running`, `Paused`, `Reconnecting`,
   `Restarting`, `Completed`, `Stopped`, `Error`, `Stopped: staff detected`)
   represented and distinguishable by label + color, not color alone?
6. Is server selection understandable (dropdown + fetch + manual fallback)?
7. Are auto-relogin and auto-restart explained so the user knows what happens
   on disconnect/finish?
8. Are destructive actions protected (confirm dialogs) and is there an obvious
   way to stop one tab or all tabs?
9. Does it fit a phone one-handed (primary controls reachable, bottom nav,
   readable logs) and degrade sensibly to tablet/landscape?
10. Is total **CPU and RAM usage** visible as one aggregate app-wide number
    (never per tab), with a clear detail sheet and an unavailable state?
11. Can the user expand **Equipped gear** and read each slot's item +
    enhancement (level/rarity when present), with an offline/empty state?
12. Can the user expand **Monster telemetry** and read alive monsters with name,
    id, cell/location, HP bar/numbers/%, state, and empty/offline states?
13. Can the user expand **Skills & cooldown** and see CDR (with cap note),
    per-slot name, cost, remaining cooldown vs effective cooldown, and
    Ready/On cooldown state — with **no** ready-skill count (`N ready` or
    `Ready n/m`) shown in the header or top stat strip?
14. Are the **player picker** and **script picker** clear, searchable, filterable,
    with selected state, sticky Continue, create/manage shortcuts, and proper
    empty/loading/no-results states?
15. Is the **run in background permission** flow clear: explains why, shows
    Notifications + Battery optimization (and optional OEM/data rows) with
    Allowed/Limited status, has system-prompt annotations, handles denied /
    returning-from-settings states, appears in Settings as a status card, and
    shows the limited warning banner on Tabs with a `Fix` action?
16. Can the user configure a **Slavery group** with master/follow player,
    server/room, ordered targets, drop whitelist, locked zones, copy-movement,
    auto-zone routing, group auto-relogin/auto-restart/anti-mod, and add/edit/
    reorder/remove slaves with username, password, farm class, skills rotation,
    Taunter toggle, HP/MP operator+threshold+skills rules, and follow/server/
    room overrides?
17. Does the **Slavery workspace** show group selector/empty state, master
    summary and derived master-profile note, live status counters, taunt
    rotation strip (enrolled/active/no-scroll warning), per-slave selection and
    status pills, Start selected, Pause all/Resume all, Stop all (confirm),
    Open tab, Add slave, and missing-script/config warning states?
18. Does launching a group handle **tab slots** clearly (Not enough tab slots
    dialog with Raise limit up to 8, or too-many-tabs message), reuse stopped
    slave tabs, skip already-active slave tabs, stay on the Slavery workspace
    with a toast, and show launched slaves as normal Tabs with `Slave · <group>`
    badge, logs/telemetry, Pause/Resume, and Paused/taunt-error visibility?
19. Are Slavery destructive actions protected and scoped (Stop all confirms and
    keeps tabs; Delete group/Remove slave stops+closes affected tabs and
    confirms; edits while running clearly say they apply only to new/restarted
    tabs), and is the `bot.slavery.bot_slave` script excluded from generic New
    Tab launch with a `Configure in Slavery` path?
20. Can the user open read-only **Inventory**, **Bank**, and **Temp inventory**
    modals from the Tabs telemetry launcher tiles, with live counts, gold/
    loading metadata, search, category filters, `×Qty`, equipped/temporary/
    in-bank badges, enhancement/level/rarity meta, expandable item details,
    live refresh preserving filters/scroll, copy-visible-list, and correct
    loading/empty/offline/no-results states?
21. Can the user open the **Auras** modal from the launcher tile (and from a
    monster's aura count), switch `Self`/`Monsters` scopes, search and sort,
    see live countdown/`No expiry`, stacks/value/source chips, expanded aura
    details, grouped monster auras, and proper empty/offline states?
22. Does the Tabs workspace show the four telemetry modal launcher tiles
    (`Inventory`, `Bank`, `Temp inventory`, `Auras`) with live counts, and does
    opening a modal stay read-only with no equip/use/drop/transfer actions?

---

## 12. Out of scope / future ideas (do not mockup as v1 mandatory)

- In-app script editor / syntax highlighting.
- Script marketplace/community ratings.
- Queue-mode (`bot_cmds/`) visual builder.
- iOS/Web store builds.
- Cloud sync of profiles across devices.
- Overlay/floating log window.
- Advanced battle telemetry charts (DPS graphs) — may reuse engine telemetry
  later; tab telemetry card keeps basic HP/MP/map info for now.
