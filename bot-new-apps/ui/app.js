const root = document.getElementById('app');
const ICON_PATHS = {
  terminal: '<path d="M4 17l6-5-6-5"/><path d="M12 19h8"/>',
  users: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
  file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M8 13h8"/><path d="M8 17h8"/>',
  user: '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .34 1.87l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.7 1.7 0 0 0-1.87-.34 1.7 1.7 0 0 0-1.03 1.56V21a2 2 0 1 1-4 0v-.09A1.7 1.7 0 0 0 8.9 19.3a1.7 1.7 0 0 0-1.87.34l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.7 1.7 0 0 0 4.54 15a1.7 1.7 0 0 0-1.56-1.03H3a2 2 0 1 1 0-4h.09A1.7 1.7 0 0 0 4.7 8.9a1.7 1.7 0 0 0-.34-1.87l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.7 1.7 0 0 0 9 4.54a1.7 1.7 0 0 0 1.03-1.56V3a2 2 0 1 1 4 0v.09A1.7 1.7 0 0 0 15.1 4.7a1.7 1.7 0 0 0 1.87-.34l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.7 1.7 0 0 0 19.46 9c.14.36.42.66.78.84.18.1.38.16.59.16H21a2 2 0 1 1 0 4h-.09a1.7 1.7 0 0 0-1.51 1.03z"/>',
  plus: '<path d="M12 5v14"/><path d="M5 12h14"/>',
  x: '<path d="M18 6L6 18"/><path d="M6 6l12 12"/>',
  play: '<path d="M6 4l14 8-14 8z"/>',
  stop: '<rect x="6" y="6" width="12" height="12" rx="1"/>',
  refresh: '<path d="M21 12a9 9 0 0 1-15.5 6.2L3 16"/><path d="M3 21v-5h5"/><path d="M3 12a9 9 0 0 1 15.5-6.2L21 8"/><path d="M21 3v5h-5"/>',
  pause: '<path d="M8 5v14"/><path d="M16 5v14"/>',
  more: '<circle cx="12" cy="5" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="12" cy="19" r="1"/>',
  search: '<circle cx="11" cy="11" r="8"/><path d="M21 21l-4.3-4.3"/>',
  filter: '<path d="M3 6h18"/><path d="M7 12h10"/><path d="M10 18h4"/>',
  copy: '<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
  download: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="M7 10l5 5 5-5"/><path d="M12 15V3"/>',
  upload: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="M17 8l-5-5-5 5"/><path d="M12 3v12"/>',
  trash: '<path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v5"/><path d="M14 11v5"/>',
  edit: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
  chevronRight: '<path d="M9 18l6-6-6-6"/>',
  chevronDown: '<path d="M6 9l6 6 6-6"/>',
  arrowLeft: '<path d="M19 12H5"/><path d="M12 19l-7-7 7-7"/>',
  arrowDown: '<path d="M12 5v14"/><path d="M19 12l-7 7-7-7"/>',
  shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
  bell: '<path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/>',
  battery: '<rect x="2" y="7" width="16" height="10" rx="2"/><path d="M22 11v2"/><path d="M6 10l2 3-2 0 2-3"/>',
  cpu: '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4"/><path d="M15 2v4"/><path d="M9 18v4"/><path d="M15 18v4"/><path d="M2 9h4"/><path d="M2 15h4"/><path d="M18 9h4"/><path d="M18 15h4"/>',
  activity: '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
  box: '<path d="M21 8l-9-5-9 5v8l9 5 9-5z"/><path d="M3 8l9 5 9-5"/><path d="M12 13v8"/>',
  archive: '<rect x="2" y="3" width="20" height="5" rx="1"/><path d="M4 8v11a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8"/><path d="M10 12h4"/>',
  sparkles: '<path d="M12 3l1.7 5.3L19 10l-5.3 1.7L12 17l-1.7-5.3L5 10l5.3-1.7z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  check: '<path d="M20 6L9 17l-5-5"/>',
  alert: '<path d="M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
  lock: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
  eye: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  eyeOff: '<path d="M17.9 17.9A10.7 10.7 0 0 1 12 19c-6.5 0-10-7-10-7a18.3 18.3 0 0 1 5.1-5.9"/><path d="M9.9 4.2A10.7 10.7 0 0 1 12 5c6.5 0 10 7 10 7a18.3 18.3 0 0 1-2.2 3.2"/><path d="M14.1 14.1a3 3 0 0 1-4.2-4.2"/><path d="M2 2l20 20"/>',
  server: '<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 8h.01"/><path d="M7 17h.01"/>',
  star: '<path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8-6.2-3.2L5.8 21 7 14.2 2 9.3l6.9-1z"/>',
  starFill: '<path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8-6.2-3.2L5.8 21 7 14.2 2 9.3l6.9-1z"/>',
  list: '<path d="M8 6h13"/><path d="M8 12h13"/><path d="M8 18h13"/><path d="M3 6h.01"/><path d="M3 12h.01"/><path d="M3 18h.01"/>',
  external: '<path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><path d="M15 3h6v6"/><path d="M10 14L21 3"/>',
  save: '<path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><path d="M17 21v-8H7v8"/><path d="M7 3v5h8"/>',
  zap: '<path d="M13 2L3 14h8l-1 8 10-12h-8z"/>',
  target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
  sword: '<path d="M14.5 17.5L3 6V3h3l11.5 11.5"/><path d="M13 19l6-6"/><path d="M16 16l4 4"/><path d="M19 21l2-2"/>',
  map: '<path d="M1 6v16l7-4 8 4 7-4V2l-7 4-8-4z"/><path d="M8 2v16"/><path d="M16 6v16"/>',
  layers: '<path d="M12 2l10 5-10 5L2 7z"/><path d="M2 12l10 5 10-5"/><path d="M2 17l10 5 10-5"/>',
  wifi: '<path d="M5 12.5a10 10 0 0 1 14 0"/><path d="M8.5 16a5 5 0 0 1 7 0"/><path d="M12 20h.01"/><path d="M2 9a15 15 0 0 1 20 0"/>',
  power: '<path d="M18.4 6.6a9 9 0 1 1-12.8 0"/><path d="M12 2v10"/>',
  sliders: '<path d="M4 21v-7"/><path d="M4 10V3"/><path d="M12 21v-9"/><path d="M12 8V3"/><path d="M20 21v-5"/><path d="M20 12V3"/><path d="M1 14h6"/><path d="M9 8h6"/><path d="M17 16h6"/>',
  database: '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v6c0 1.7 4 3 9 3s9-1.3 9-3V5"/><path d="M3 11v6c0 1.7 4 3 9 3s9-1.3 9-3v-6"/>',
  share: '<path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><path d="M16 6l-4-4-4 4"/><path d="M12 2v13"/>',
  filePlus: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M12 18v-6"/><path d="M9 15h6"/>',
  moon: '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
  key: '<circle cx="7.5" cy="15.5" r="4.5"/><path d="M10.7 12.3L21 2"/><path d="M16 7l3 3"/><path d="M19 4l2 2"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a15 15 0 0 1 0 18"/><path d="M12 3a15 15 0 0 0 0 18"/>',
  git: '<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="9" r="3"/><path d="M6 9v6"/><path d="M15.5 10.5L8.5 16.5"/>',
  undo: '<path d="M9 14L4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',
  userPlus: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M19 8v6"/><path d="M22 11h-6"/>',
  folder: '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  bot: '<rect x="4" y="7" width="16" height="12" rx="3"/><path d="M12 3v4"/><circle cx="9" cy="13" r="1"/><circle cx="15" cy="13" r="1"/><path d="M9 17h6"/><path d="M2 12v2"/><path d="M22 12v2"/>',
  circle: '<circle cx="12" cy="12" r="9"/>',
  gavel: '<path d="M14 4l6 6"/><path d="M11 7l6 6"/><path d="M12 8l-8 8 4 4 8-8"/><path d="M3 21h9"/>',
  gift: '<rect x="3" y="8" width="18" height="4" rx="1"/><path d="M5 12v8a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-8"/><path d="M12 8v13"/><path d="M12 8c-2-4-6-4-6-1s4 1 6 1z"/><path d="M12 8c2-4 6-4 6-1s-4 1-6 1z"/>',
  window: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18"/>',
  dot: '<circle cx="12" cy="12" r="4"/>',
  filter2: '<path d="M22 3H2l8 9.5V19l4 2v-8.5z"/>'
};
const SERVERS_FALLBACK = ['Alteon', 'Twilly', 'Yorumi', 'Sirius', 'Cysero', 'Safiria', 'Hydra', 'Grimoire', 'Citadel', 'Battleon', 'Espada', 'Zorbak', 'Sepulchure', 'Frostval'];
const CLASS_SUGGESTIONS = ['Legion Revenant', 'Void HighLord', 'Lord of Order', 'ArchFiend', 'Chaos Avenger', 'LightCaster', 'Lich', 'Dragon of Time', 'Kathool Adept', 'Glacial Berserker', 'StoneCrusher', 'Shaman', 'Necromancer', 'Healer'];
const LOCKED_ZONE_DEFAULTS = ['ultraezrajal', 'ultrawarden', 'ultraengineer', 'doomvault', 'doomvaultb', 'championdrakath', 'tercessuinotlim', 'icestormunder'];
const AUTO_ZONE_OPTIONS = [['none', 'None'], ['astral_empyrean', 'Astral Empyrean'], ['dark_carnax', 'Dark Carnax'], ['ultra_dage', 'Ultra Dage'], ['queen_iona', 'Queen Iona'], ['vordred', 'Vordred']];
const LOG_LEVELS = ['all', 'info', 'warn', 'error', 'chat', 'debug'];

function savedGet(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    return raw === null ? fallback : raw;
  } catch (err) {
    return fallback;
  }
}

function savedSet(key, value) {
  try {
    localStorage.setItem(key, value);
  } catch (err) {}
}

function loadJson(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    return raw ? JSON.parse(raw) : fallback;
  } catch (err) {
    return fallback;
  }
}

function saveJson(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch (err) {}
}

function esc(value) {
  return String(value == null ? '' : value).replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
}

function icon(name, cls) {
  const path = ICON_PATHS[name] || ICON_PATHS.circle;
  return '<svg class="icon ' + (cls || '') + '" viewBox="0 0 24 24" aria-hidden="true">' + path + '</svg>';
}

function fmtInt(value) {
  const n = Number(value);
  return Number.isFinite(n) ? Math.round(n).toLocaleString('en-US') : '0';
}

function fmtDuration(totalSeconds) {
  const s = Math.max(0, Math.floor(Number(totalSeconds) || 0));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const sec = s % 60;
  return String(h).padStart(2, '0') + ':' + String(m).padStart(2, '0') + ':' + String(sec).padStart(2, '0');
}

function fmtCountdown(ms) {
  const s = Math.max(0, Math.ceil((Number(ms) || 0) / 1000));
  const m = Math.floor(s / 60);
  return m + ':' + String(s % 60).padStart(2, '0');
}

function relativeTime(ms) {
  const value = Number(ms) || 0;
  if (!value) return 'never';
  const diff = Math.max(0, Date.now() - value);
  const sec = Math.floor(diff / 1000);
  if (sec < 60) return sec <= 2 ? 'just now' : sec + 's ago';
  const min = Math.floor(sec / 60);
  if (min < 60) return min + 'm ago';
  const hr = Math.floor(min / 60);
  if (hr < 24) return hr + 'h ago';
  return Math.floor(hr / 24) + 'd ago';
}

function initials(name) {
  const text = String(name || '?').trim();
  return text ? text.slice(0, 1).toUpperCase() : '?';
}

function titleCase(text) {
  return String(text || '').replace(/(^|[\s_-])([a-z])/g, (m, a, b) => (a ? ' ' : '') + b.toUpperCase()).trim();
}

function clone(obj) {
  return JSON.parse(JSON.stringify(obj));
}

function getPath(obj, path) {
  return String(path || '').split('.').reduce((acc, part) => (acc == null ? undefined : acc[part]), obj);
}

function setPath(obj, path, value) {
  const parts = String(path || '').split('.');
  let target = obj;
  for (let i = 0; i < parts.length - 1; i += 1) {
    const part = parts[i];
    if (target[part] == null || typeof target[part] !== 'object') target[part] = {};
    target = target[part];
  }
  target[parts[parts.length - 1]] = value;
}

const state = {
  booted: false,
  data: null,
  error: '',
  nav: savedGet('aqw_view', 'tabs'),
  route: { name: 'tabs', params: {} },
  activeTabId: savedGet('aqw_active_tab', ''),
  activeGroupId: savedGet('aqw_active_group', ''),
  servers: loadJson('aqw_servers', SERVERS_FALLBACK.slice()),
  permissions: Object.assign({ notifications: true, battery: false, oem: true }, loadJson('aqw_permissions', {})),
  permissionsReturn: null,
  bannerDismissed: false,
  expandedPanels: {},
  monsterFilter: {},
  selectedSlaves: {},
  scripts: { scripts: [], categories: [], meta: {}, updateStatus: {} },
  scriptsLoaded: false,
  updateSeen: '',
  logs: { tabId: '', lines: [], lastSeq: 0, generation: 0, count: 0, truncated: false, reset: false, loading: false },
  logUi: { filter: 'all', search: '', searchOpen: false, filtersOpen: true, follow: true, tailPaused: false },
  toasts: [],
  nextToastId: 1,
  menu: null,
  modal: null,
  confirm: null,
  telemetry: null,
  tokenDraft: '',
  scriptQuery: '',
  scriptCategory: 'All',
  scriptSort: 'name',
  scriptPicker: { query: '', category: 'All' },
  profileQuery: '',
  wizard: null,
  editorProfile: null,
  editorGroup: null,
  editorSlave: null,
  chipDrafts: {},
  resetConfirmText: '',
  onboardingAccepted: false,
  onboardingScriptsSkipped: false,
  backgroundDismissed: false,
  lockScroll: false,
  scrollMemory: {},
  subpageScroll: 0
};

function currentView() {
  const route = state.route;
  if (route.name === 'onboarding' || route.name === 'permissions') return route.name;
  if (route.name === 'wizard') return 'wizard';
  if (route.name === 'profile-editor') return 'profile-editor';
  if (route.name === 'group-editor') return 'group-editor';
  if (route.name === 'slave-editor') return 'slave-editor';
  return state.nav;
}

function permissionsReady() {
  return Boolean(state.permissions.notifications && state.permissions.battery);
}

function permissionsLabel() {
  return permissionsReady() ? 'Ready' : 'Limited';
}

function toast(message, type) {
  const text = String(message || '');
  const now = Date.now();
  if (state.toasts.some(t => t.message === text && now - (t.at || 0) < 1800)) return;
  const id = state.nextToastId++;
  state.toasts.push({ id, message: text, type: type || 'info', at: now });
  if (state.toasts.length > 3) state.toasts = state.toasts.slice(-3);
  render();
  setTimeout(() => {
    state.toasts = state.toasts.filter(t => t.id !== id);
    render();
  }, type === 'error' ? 5200 : 3400);
}

function go(view) {
  state.nav = view;
  state.route = { name: view, params: {} };
  state.menu = null;
  state.modal = null;
  savedSet('aqw_view', view);
  if (view === 'tabs') {
    if (!state.activeTabId && state.data && state.data.tabs.length) state.activeTabId = state.data.tabs[0].id;
    loadLogsForActive(true);
  }
  if (view === 'slavery') initSelectedSlaves();
  render();
}

function goRoute(name, params) {
  state.route = { name, params: params || {} };
  state.menu = null;
  render();
}

function updatePermissions(patch) {
  state.permissions = Object.assign({}, state.permissions, patch);
  saveJson('aqw_permissions', state.permissions);
}

function applyTheme() {
  const theme = state.data && state.data.settings ? state.data.settings.theme : 'dark';
  let effective = theme;
  if (theme === 'system') {
    effective = window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
  }
  document.documentElement.setAttribute('data-theme', effective === 'light' ? 'light' : 'dark');
  document.documentElement.style.setProperty('scroll-behavior', state.data && state.data.settings && state.data.settings.reduceMotion ? 'auto' : '');
}

async function api(path, options) {
  const opts = Object.assign({ method: 'GET', headers: {} }, options || {});
  if (opts.body !== undefined && typeof opts.body !== 'string') {
    opts.headers['Content-Type'] = 'application/json';
    opts.body = JSON.stringify(opts.body);
  }
  let response;
  try {
    response = await fetch(path, opts);
  } catch (err) {
    const error = new Error('Cannot reach the local app server.');
    error.network = true;
    throw error;
  }
  let data = {};
  try {
    data = await response.json();
  } catch (err) {
    data = {};
  }
  if (!response.ok) {
    const error = new Error(data.error || ('Request failed (' + response.status + ')'));
    error.status = response.status;
    error.data = data;
    throw error;
  }
  return data;
}

function shouldDeferPollRender() {
  if (['wizard', 'profile-editor', 'group-editor', 'slave-editor'].includes(state.route.name)) return true;
  if (state.modal || state.confirm || state.menu) return true;
  const active = document.activeElement;
  if (active && root.contains(active)) {
    const tag = active.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || active.isContentEditable) return true;
  }
  return false;
}

function isFormFieldFocused() {
  const active = document.activeElement;
  if (!active || !root.contains(active)) return false;
  const tag = active.tagName;
  return tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || active.isContentEditable;
}

async function refreshState(options) {
  const poll = Boolean(options && options.poll);
  try {
    const data = await api('/api/state');
    state.data = data;
    state.error = '';
    if (data.nativePermissions) {
      const prevPerms = JSON.stringify(state.permissions);
      updatePermissions({
        notifications: Boolean(data.nativePermissions.notifications),
        battery: Boolean(data.nativePermissions.battery),
        oem: data.nativePermissions.oem == null ? state.permissions.oem : Boolean(data.nativePermissions.oem)
      });
      if (JSON.stringify(state.permissions) !== prevPerms && state.route.name === 'permissions') {
        setTimeout(() => { if (state.route.name === 'permissions') render(); }, 0);
      }
    }
    const tabs = data.tabs || [];
    const prevTabs = state.tabStatusNotified || {};
    const nextTabs = {};
    tabs.forEach(t => { nextTabs[t.id] = t.status; });
    if (data.app && data.app.native && data.settings && data.settings.notifyOnFinish) {
      tabs.forEach(t => {
        const prev = prevTabs[t.id];
        if (prev && prev !== t.status && (t.status === 'Completed' || t.status === 'Error')) {
          api('/api/native/notify', { method: 'POST', body: { title: 'AQW Bot - ' + (t.username || t.name || 'Tab'), text: t.status === 'Completed' ? 'Script finished.' : ('Stopped with error' + (t.error ? ': ' + t.error : '.')) } }).catch(() => {});
        }
      });
    }
    state.tabStatusNotified = nextTabs;
    if (data.settings && data.settings.theme) applyTheme();
    if (state.activeTabId && !tabs.some(t => t.id === state.activeTabId)) {
      state.activeTabId = '';
      savedSet('aqw_active_tab', '');
    }
    if (!state.activeTabId && tabs.length) {
      state.activeTabId = tabs[0].id;
      savedSet('aqw_active_tab', state.activeTabId);
    }
    const groups = data.slaveryGroups || [];
    if (state.activeGroupId && !groups.some(g => g.id === state.activeGroupId)) {
      state.activeGroupId = '';
      savedSet('aqw_active_group', '');
    }
    if (!state.activeGroupId && groups.length) {
      state.activeGroupId = groups[0].id;
      savedSet('aqw_active_group', state.activeGroupId);
    }
    const upd = data.updateStatus || { state: 'idle' };
    const sig = upd.state + '|' + (upd.commit || '') + '|' + (upd.error || '') + '|' + (upd.message || '');
    if (sig !== state.updateSeen) {
      const previous = state.updateSeen;
      state.updateSeen = sig;
      if (upd.state === 'done' || upd.state === 'error') {
        await refreshScripts();
        if (previous && upd.state === 'done' && previous.split('|')[0] !== 'done') toast(upd.message || 'Scripts updated', 'success');
        if (previous && upd.state === 'error' && previous.split('|')[0] !== 'error') toast('Update failed: ' + (upd.error || 'Unknown error'), 'error');
      }
    }
    if (!state.scriptsLoaded) await refreshScripts();
    if (state.modal && state.modal.type === 'script-detail') {
      const entry = state.scripts.scripts.find(s => s.id === state.modal.id);
      if (!entry && state.scriptsLoaded) state.modal = null;
    }
    if (state.route.name === 'tabs' && state.data.tabs.length) ensureLogs(false);
    if (!(poll && shouldDeferPollRender())) render();
  } catch (err) {
    state.error = err.message || 'Connection lost';
    if (!(poll && shouldDeferPollRender())) render();
  }
}

async function refreshScripts() {
  try {
    const data = await api('/api/scripts');
    state.scripts = {
      scripts: data.scripts || [],
      categories: data.categories || [],
      meta: data.meta || {},
      updateStatus: data.updateStatus || (state.data && state.data.updateStatus) || {}
    };
    state.scriptsLoaded = true;
    if (state.data) {
      state.data.scriptsMeta = state.scripts.meta;
      state.data.updateStatus = state.scripts.updateStatus;
    }
  } catch (err) {
    state.scriptsLoaded = true;
  }
}

function scriptById(id) {
  return (state.scripts.scripts || []).find(s => s.id === id) || null;
}

function scriptDisplayName(id) {
  const entry = scriptById(id);
  if (entry) return entry.name;
  if (id === 'bot.slavery.bot_slave') return 'Slavery Slave';
  if (!id) return 'No script';
  return String(id).split('.').pop().replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
}

function statusInfo(status) {
  const raw = String(status || 'Ready');
  const lower = raw.toLowerCase();
  let cls = 'ready';
  if (lower.indexOf('staff') >= 0) cls = 'staff';
  else if (lower.indexOf('error') >= 0) cls = 'error';
  else if (lower.indexOf('running') >= 0) cls = 'running';
  else if (lower.indexOf('pause') >= 0) cls = 'paused';
  else if (lower.indexOf('completed') >= 0) cls = 'completed';
  else if (lower.indexOf('stopped') >= 0 || lower.indexOf('stopping') >= 0) cls = 'stopped';
  else if (lower.indexOf('reconnect') >= 0 || lower.indexOf('restart') >= 0) cls = 'reconnecting';
  else if (lower.indexOf('start') >= 0 || lower.indexOf('log') >= 0 || lower.indexOf('loading') >= 0) cls = 'starting';
  return { label: raw, cls, dot: cls === 'reconnecting' || cls === 'staff' ? (cls === 'staff' ? 'error' : 'starting') : cls };
}

function isActiveStatus(status) {
  return ['Starting', 'Logging in', 'Loading character', 'Running', 'Reconnecting', 'Restarting', 'Stopping', 'Paused'].includes(status);
}

function isRunningStatus(status) {
  return ['Starting', 'Logging in', 'Loading character', 'Running', 'Reconnecting', 'Restarting', 'Paused'].includes(status);
}

function canStartStatus(status) {
  return ['Ready', 'Stopped', 'Completed', 'Error', 'Stopped: staff detected'].includes(status);
}

function findTab(id) {
  return state.data && state.data.tabs ? state.data.tabs.find(t => t.id === id) : null;
}

function findTabForSlave(groupId, slaveId) {
  return (state.data && state.data.tabs || []).find(t => t.slavery && t.slavery.groupId === groupId && t.slavery.slaveId === slaveId) || null;
}

function activeTab() {
  return findTab(state.activeTabId);
}

function activeGroup() {
  const groups = state.data ? state.data.slaveryGroups || [] : [];
  return groups.find(g => g.id === state.activeGroupId) || groups[0] || null;
}

function serverOptions() {
  return (Array.isArray(state.servers) && state.servers.length ? state.servers : SERVERS_FALLBACK).slice();
}

function captureFocus() {
  const active = document.activeElement;
  let focus = null;
  if (active && root.contains(active) && (active.tagName === 'INPUT' || active.tagName === 'TEXTAREA' || active.tagName === 'SELECT')) {
    const key = active.getAttribute('data-focus') || active.id;
    if (key) {
      focus = { key, start: null, end: null };
      try {
        if (typeof active.selectionStart === 'number') {
          focus.start = active.selectionStart;
          focus.end = active.selectionEnd;
        }
      } catch (err) {}
    }
  }
  const scrolls = {};
  root.querySelectorAll('[data-scroll-key]').forEach(el => {
    scrolls[el.getAttribute('data-scroll-key')] = el.scrollTop;
  });
  state.scrollMemory = scrolls;
  return { focus, windowY: window.scrollY };
}

function restoreFocus(snapshot) {
  if (!snapshot) return;
  if (snapshot.focus) {
    const el = Array.from(root.querySelectorAll('[data-focus], [id]')).find(node => (node.getAttribute('data-focus') || node.id) === snapshot.focus.key);
    if (el) {
      try {
        el.focus({ preventScroll: true });
        if (snapshot.focus.start !== null && typeof el.setSelectionRange === 'function') el.setSelectionRange(snapshot.focus.start, snapshot.focus.end);
      } catch (err) {}
    }
  }
  root.querySelectorAll('[data-scroll-key]').forEach(el => {
    const key = el.getAttribute('data-scroll-key');
    if (Object.prototype.hasOwnProperty.call(state.scrollMemory, key)) el.scrollTop = state.scrollMemory[key];
  });
  if (snapshot.windowY && state.route.name === 'tabs') window.scrollTo(0, snapshot.windowY);
}

function render() {
  const snapshot = captureFocus();
  root.innerHTML = buildApp();
  restoreFocus(snapshot);
}

function buildApp() {
  if (!state.booted && !state.data) {
    return '<div class="onboarding"><div class="loading-row"><span class="spinner"></span> Connecting to the local engine…</div></div>';
  }
  const view = currentView();
  const tail = renderDatalists() + renderOverlays();
  if (view === 'onboarding') return renderOnboarding() + tail;
  if (view === 'permissions') return renderPermissions() + tail;
  if (view === 'profile-editor') return renderProfileEditor() + tail;
  if (view === 'group-editor') return renderGroupEditor() + tail;
  if (view === 'slave-editor') return renderSlaveEditor() + tail;
  if (view === 'wizard') return renderWizard() + tail;
  let content = '';
  if (view === 'tabs') content = renderTabs();
  else if (view === 'slavery') content = renderSlavery();
  else if (view === 'scripts') content = renderScripts();
  else if (view === 'profiles') content = renderProfiles();
  else if (view === 'settings') content = renderSettings();
  else content = renderTabs();
  return '<div class="shell">' + renderSidebar() + '<div class="content-wrap">' + renderTopbar() + '<main class="screen">' + content + '</main></div></div>' + renderBottomNav() + tail;
}

function renderDatalists() {
  return '<datalist id="server-list">' + serverOptions().map(name => '<option value="' + esc(name) + '"></option>').join('') + '</datalist><datalist id="class-list">' + CLASS_SUGGESTIONS.map(name => '<option value="' + esc(name) + '"></option>').join('') + '</datalist>';
}

function navItems() {
  const tabs = state.data ? state.data.tabs || [] : [];
  const slaveActive = tabs.filter(t => t.slavery && isActiveStatus(t.status)).length;
  return [
    { id: 'tabs', label: 'Tabs', icon: 'terminal' },
    { id: 'slavery', label: 'Slavery', icon: 'users', badge: slaveActive },
    { id: 'scripts', label: 'Scripts', icon: 'file' },
    { id: 'profiles', label: 'Profiles', icon: 'user' },
    { id: 'settings', label: 'Settings', icon: 'settings' }
  ];
}

function renderSidebar() {
  const items = navItems().map(item => '<button class="nav-item ' + (state.nav === item.id ? 'active' : '') + '" data-action="nav" data-view="' + item.id + '">' + icon(item.icon) + '<span>' + item.label + '</span>' + (item.badge ? '<span class="badge primary">' + item.badge + '</span>' : '') + '</button>').join('');
  return '<aside class="sidebar"><span class="sidebar-logo">' + icon('bot', 'lg') + '</span><nav class="sidebar-nav">' + items + '</nav><div class="sidebar-spacer"></div><span class="status-dot ' + (state.error ? 'error' : 'running') + '" title="Local engine"></span></aside>';
}

function renderBottomNav() {
  const items = navItems().map(item => '<button class="nav-item ' + (state.nav === item.id ? 'active' : '') + '" data-action="nav" data-view="' + item.id + '">' + icon(item.icon) + '<span>' + item.label + (item.badge ? ' · ' + item.badge : '') + '</span></button>').join('');
  return '<nav class="bottom-nav">' + items + '</nav>';
}

function topbarTitle() {
  if (state.nav === 'tabs') return 'AQW Bot';
  if (state.nav === 'slavery') return 'Slavery';
  if (state.nav === 'scripts') return 'Scripts';
  if (state.nav === 'profiles') return 'Profiles';
  return 'Settings';
}

function renderTopbar() {
  const data = state.data || {};
  const resources = data.resources || {};
  const cpu = resources.cpu == null ? '—' : resources.cpu + '%';
  const ram = resources.ramMb == null ? '—' : resources.ramMb + ' MB';
  const meta = data.scriptsMeta || {};
  const installed = Boolean(meta.installed);
  const commit = meta.commitShort || (installed ? 'bundled' : 'none');
  const upd = data.updateStatus && ['checking', 'downloading', 'extracting', 'applying'].includes(data.updateStatus.state) ? data.updateStatus.state : '';
  const tabCount = (data.tabs || []).length;
  const contextual = state.nav === 'tabs' || state.nav === 'profiles' || state.nav === 'slavery';
  const contextAction = state.nav === 'tabs' ? 'tab-add' : (state.nav === 'profiles' ? 'profile-new' : 'group-new');
  return '<header class="topbar">' +
    '<div class="topbar-left"><span class="brand-mark">' + icon('bot') + '</span><h1 class="mobile-title">' + esc(topbarTitle()) + '</h1><h1 class="desktop-title">AQW Bot Console</h1><span class="pill outline d-none-mobile">' + tabCount + ' tab' + (tabCount === 1 ? '' : 's') + '</span></div>' +
    '<div class="topbar-right">' +
    '<button class="pill" data-action="open-resource" title="Total app resource usage">' + icon('cpu', 'sm') + '<span class="mono">' + esc(cpu + ' · ' + ram) + '</span></button>' +
    '<button class="pill ' + (installed ? 'success' : 'warn') + '" data-action="nav" data-view="scripts" title="Installed scripts">' + (upd ? '<span class="spinner"></span>' : '<span class="status-dot ' + (installed ? 'running' : 'error') + '"></span>') + '<span class="mono">' + esc(commit) + '</span></button>' +
    (contextual ? '<button class="icon-btn" data-action="' + contextAction + '" title="Add">' + icon('plus') + '</button>' : '') +
    '<button class="icon-btn" data-action="nav" data-view="settings" title="Settings">' + icon('settings') + '</button>' +
    '</div></header>';
}

function renderOverlays() {
  let html = '';
  if (state.menu) html += renderMenuModal();
  if (state.modal) html += renderModal();
  if (state.confirm) html += renderConfirm();
  html += renderToasts();
  return html;
}

function renderToasts() {
  if (!state.toasts.length) return '<div class="toast-wrap"></div>';
  const items = state.toasts.map(t => {
    const ic = t.type === 'error' ? 'alert' : (t.type === 'success' ? 'check' : (t.type === 'warn' ? 'alert' : 'info'));
    return '<div class="toast ' + esc(t.type) + '">' + icon(ic, 'sm') + '<span class="grow">' + esc(t.message) + '</span><button class="toast-close" data-action="toast-close" data-id="' + t.id + '">' + icon('x', 'sm') + '</button></div>';
  }).join('');
  return '<div class="toast-wrap">' + items + '</div>';
}

function renderMenuModal() {
  const menu = state.menu;
  let title = 'Actions';
  let items = [];
  if (menu.type === 'tab') {
    const tab = findTab(menu.id);
    if (!tab) return '';
    title = tab.username || tab.name || 'Tab';
    if (tab.slavery) {
      items = [
        ['menu-action', 'Open slavery group', 'users', 'open-group-from-tab', { groupId: tab.slavery.groupId }],
        ['menu-action', 'Edit slave config', 'edit', 'edit-slave-from-tab', { tabId: tab.id }],
        ['menu-action', 'Duplicate tab', 'copy', 'duplicate-tab', { tabId: tab.id }]
      ];
    } else {
      items = [
        ['menu-action', 'Edit profile', 'edit', 'edit-profile-from-tab', { tabId: tab.id }],
        ['menu-action', 'Duplicate tab', 'copy', 'duplicate-tab', { tabId: tab.id }],
        ['menu-action', 'Save as profile', 'save', 'save-tab-as-profile', { tabId: tab.id }]
      ];
    }
    items.push(['menu-action', 'Inventory', 'box', 'open-telemetry-for', { tabId: tab.id, kind: 'inventory' }]);
    items.push(['menu-action', 'Bank', 'archive', 'open-telemetry-for', { tabId: tab.id, kind: 'bank' }]);
    items.push(['menu-action', 'Temp inventory', 'gift', 'open-telemetry-for', { tabId: tab.id, kind: 'temp' }]);
    items.push(['menu-action', 'Auras', 'sparkles', 'open-telemetry-for', { tabId: tab.id, kind: 'auras' }]);
    items.push(['menu-action', 'Clear log', 'trash', 'clear-tab-log', { tabId: tab.id }]);
    items.push(['menu-action', 'Copy log', 'copy', 'copy-tab-log', { tabId: tab.id }]);
    items.push(['menu-action', 'Close tab', 'x', 'close-tab', { tabId: tab.id }, 'danger']);
  } else if (menu.type === 'group') {
    const group = activeGroup();
    if (!group) return '';
    title = group.name;
    items = [
      ['menu-action', 'Edit group', 'edit', 'group-edit', { groupId: group.id }],
      ['menu-action', 'Duplicate group', 'copy', 'group-duplicate', { groupId: group.id }],
      ['menu-action', 'Delete group', 'trash', 'group-delete', { groupId: group.id }, 'danger']
    ];
  } else if (menu.type === 'slave') {
    title = 'Slave actions';
    items = [
      ['menu-action', 'Edit slave', 'edit', 'slave-edit', { groupId: menu.groupId, slaveId: menu.slaveId }],
      ['menu-action', 'Open tab', 'external', 'open-slave-tab', { groupId: menu.groupId, slaveId: menu.slaveId }],
      ['menu-action', 'Remove from group', 'trash', 'slave-remove', { groupId: menu.groupId, slaveId: menu.slaveId }, 'danger']
    ];
  } else if (menu.type === 'profile') {
    const profile = (state.data.profiles || []).find(p => p.id === menu.id);
    if (!profile) return '';
    title = profile.name || profile.username || 'Profile';
    items = [
      ['menu-action', 'Open in new tab', 'play', 'profile-open-tab', { profileId: profile.id }],
      ['menu-action', 'Edit', 'edit', 'profile-edit', { profileId: profile.id }],
      ['menu-action', 'Duplicate', 'copy', 'profile-duplicate', { profileId: profile.id }],
      ['menu-action', 'Delete', 'trash', 'profile-delete', { profileId: profile.id }, 'danger']
    ];
  } else if (menu.type === 'script') {
    const entry = scriptById(menu.id);
    if (!entry) return '';
    title = entry.name;
    items = [];
    if (entry.slavery) items.push(['menu-action', 'Configure in Slavery', 'users', 'open-slavery-for-script']);
    else items.push(['menu-action', 'Use in new tab', 'play', 'use-script', { scriptId: entry.id }]);
    items.push(['menu-action', 'Copy module path', 'copy', 'copy-text', { text: entry.path || entry.id }]);
    items.push(['menu-action', 'Toggle favorite', 'star', 'script-favorite', { scriptId: entry.id }]);
  }
  if (!items.length) return '';
  const body = items.map(item => {
    const attrs = Object.keys(item[4] || {}).map(k => ' data-' + k.replace(/[A-Z]/g, m => '-' + m.toLowerCase()) + '="' + esc(item[4][k]) + '"').join('');
    return '<button class="' + (item[5] || '') + '" data-action="' + item[0] + '" data-menu-action="' + item[3] + '"' + attrs + '>' + icon(item[2] || item[1], 'sm') + '<span>' + esc(item[1]) + '</span></button>';
  }).join('');
  return '<div class="modal-backdrop" data-backdrop="true"><div class="modal sheet"><div class="modal-head"><h2>' + esc(title) + '</h2><button class="icon-btn" data-action="close-menu">' + icon('x') + '</button></div><div class="modal-body"><div class="action-menu">' + body + '</div></div></div></div>';
}

function renderConfirm() {
  const c = state.confirm;
  return '<div class="modal-backdrop" data-backdrop="true"><div class="modal small"><div class="modal-head"><h2>' + esc(c.title) + '</h2></div><div class="modal-body"><p class="muted pre-wrap">' + esc(c.message) + '</p></div><div class="modal-foot"><button class="btn ghost" data-action="confirm-no">' + esc(c.cancelLabel || 'Cancel') + '</button><button class="btn ' + (c.danger ? 'danger solid' : 'primary') + '" data-action="confirm-yes">' + esc(c.confirmLabel || 'Confirm') + '</button></div></div></div>';
}

function askConfirm(options) {
  state.confirm = {
    title: options.title || 'Confirm',
    message: options.message || '',
    confirmLabel: options.confirmLabel || 'Confirm',
    cancelLabel: options.cancelLabel || 'Cancel',
    danger: options.danger !== false,
    onConfirm: options.onConfirm || function () {}
  };
  render();
}

function tabStatusLabel(tab) {
  const info = statusInfo(tab.status);
  if (info.cls === 'reconnecting' && tab.detail) return info.label;
  return info.label;
}

function renderTabCard(tab) {
  const info = statusInfo(tab.status);
  const active = tab.id === state.activeTabId;
  const isSlave = Boolean(tab.slavery);
  return '<div class="tab-strip-card ' + (active ? 'active' : '') + '" data-action="tab-select" data-id="' + esc(tab.id) + '" role="button" tabindex="0">' +
    '<div class="row gap-xs"><span class="status-dot ' + info.dot + '"></span><span class="tab-name truncate">' + esc(tab.name || tab.username || 'Tab') + '</span></div>' +
    '<div class="tab-script truncate">' + esc(tab.scriptName || scriptDisplayName(tab.scriptId)) + (isSlave ? ' <span class="badge secondary">Slave</span>' : '') + '</div>' +
    '<div class="tab-status">' + esc(tabStatusLabel(tab) + (tab.elapsedSec && isActiveStatus(tab.status) ? ' · ' + fmtDuration(tab.elapsedSec) : '')) + '</div>' +
    '<button class="tab-close" data-action="tab-close" data-id="' + esc(tab.id) + '" title="Close tab">' + icon('x', 'sm') + '</button>' +
    '</div>';
}

function renderTabs() {
  const tabs = state.data.tabs || [];
  const active = activeTab();
  let side = '<div class="tabs-side-head"><h2>Tabs</h2><button class="btn sm soft" data-action="tab-add">' + icon('plus', 'sm') + 'New tab</button></div>' +
    '<div class="tab-strip">' + tabs.map(renderTabCard).join('') + '<button class="tab-add-card" data-action="tab-add" title="New tab">' + icon('plus', 'sm') + '<span>New</span></button></div>' +
    '<p class="helper d-none-mobile">' + tabs.length + ' open · limit ' + ((state.data.settings || {}).maxTabs || 4) + '</p>' +
    '<div class="row gap-sm d-none-mobile"><button class="btn sm secondary grow" data-action="tab-add">' + icon('plus', 'sm') + 'New tab</button></div>';
  let main = '';
  if (!active) {
    main = '<div class="empty-state"><span class="icon">' + icon('terminal') + '</span><h3>No bot tabs yet</h3><p>Create a tab to pick an account and script.</p><button class="btn primary" data-action="tab-add">' + icon('plus', 'sm') + 'New Tab</button></div>';
  } else {
    main = renderActiveTab(active);
  }
  return '<div class="tabs-layout"><aside class="tabs-side">' + side + '</aside><section class="tabs-main">' + main + '</section></div>';
}

function renderActiveTab(tab) {
  const tel = tab.telemetry || {};
  const info = statusInfo(tab.status);
  const isSlave = Boolean(tab.slavery);
  let limitedBanner = '';
  if (!permissionsReady() && !state.bannerDismissed) {
    limitedBanner = '<div class="banner warn">' + icon('battery', 'sm') + '<div class="grow">Background running is limited — bots may pause when the screen is off.</div><button class="btn sm soft" data-action="open-permissions" data-return="tabs">Fix</button><button class="icon-btn sm" data-action="dismiss-banner">' + icon('x', 'sm') + '</button></div>';
  }
  const startable = canStartStatus(tab.status);
  const activeStatus = isActiveStatus(tab.status);
  let controls = '';
  if (isSlave && tab.status === 'Paused') {
    controls += '<button class="btn primary" data-action="tab-action" data-op="resume" data-id="' + esc(tab.id) + '">' + icon('play', 'sm') + 'Resume</button>';
  } else if (startable) {
    controls += '<button class="btn primary" data-action="tab-action" data-op="start" data-id="' + esc(tab.id) + '">' + icon('play', 'sm') + 'Start</button>';
  }
  if (activeStatus) {
    controls += '<button class="btn danger" data-action="tab-action" data-op="stop" data-id="' + esc(tab.id) + '"' + (tab.status === 'Stopping' ? ' disabled' : '') + '>' + icon('stop', 'sm') + (tab.status === 'Stopping' ? 'Stopping…' : 'Stop') + '</button>';
  }
  if (!startable && tab.status !== 'Stopping') {
    controls += '<button class="btn secondary" data-action="tab-action" data-op="restart" data-id="' + esc(tab.id) + '">' + icon('refresh', 'sm') + 'Restart</button>';
  }
  if (isSlave && tab.status !== 'Paused' && isActiveStatus(tab.status) && tab.status !== 'Stopping') {
    controls += '<button class="btn secondary" data-action="tab-action" data-op="pause" data-id="' + esc(tab.id) + '">' + icon('pause', 'sm') + 'Pause</button>';
  }
  controls += '<button class="btn secondary" data-action="edit-config" data-id="' + esc(tab.id) + '">' + icon('sliders', 'sm') + (isSlave ? 'Edit slave' : 'Edit config') + '</button>';
  let errorLine = '';
  if (tab.status === 'Error' && tab.error) {
    errorLine = '<div class="field-error">' + esc(tab.error) + ' <button class="text-link" data-action="scroll-log">Open log</button></div>';
  }
  if (tab.slavery && tab.slavery.tauntError) {
    errorLine += '<div class="banner warn">' + icon('alert', 'sm') + '<span>Taunter needs Scroll of Enrage</span></div>';
  }
  if (tab.slavery && tab.slavery.paused) {
    errorLine += '<div class="banner warn">' + icon('pause', 'sm') + '<span>Paused — connection kept, combat and following are on hold until Resume.</span></div>';
  }
  const serverText = tab.server ? '@' + tab.server : '';
  const profile = tab.profile || {};
  const classLine = (profile.farmClass ? 'Farm: ' + profile.farmClass + ' · ' : '') + 'Room ' + (profile.room || '—');
  const slaveBadge = isSlave && tab.slavery ? '<span class="badge secondary">' + icon('users', 'sm') + 'Slave · ' + esc(tab.slavery.groupName || 'Slavery') + '</span>' : '';
  const restartBanner = tab.status === 'Restarting' && tab.detail ? '<div class="banner warn">' + icon('refresh', 'sm') + '<span>' + esc(tab.detail) + '</span></div>' : '';
  const reconnectBanner = tab.status === 'Reconnecting' && tab.detail ? '<div class="banner warn">' + icon('wifi', 'sm') + '<span>Connection lost — ' + esc(tab.detail) + '</span></div>' : '';
  return limitedBanner +
    '<div class="tabs-top-grid">' +
    '<div class="card tab-header-card">' +
    '<div class="row between top"><div class="tab-identity"><span class="avatar">' + esc(initials(tab.username || tab.name)) + '</span><div class="stack"><div class="row gap-sm wrap" style="align-items:baseline"><h2 class="card-title truncate">' + esc(tab.username || tab.name || 'Player') + '</h2><span class="muted">' + esc(serverText) + '</span></div><span class="helper truncate">' + esc(classLine) + '</span></div></div><span class="status-pill ' + info.cls + '"><span class="status-dot ' + info.dot + '"></span>' + esc(info.label) + '</span></div>' +
    '<div class="script-line"><span class="icon-box">' + icon('file') + '</span><div class="stack grow"><div class="row gap-sm wrap"><span style="font-weight:600">' + esc(tab.scriptName || scriptDisplayName(tab.scriptId)) + '</span>' + slaveBadge + '</div><span class="script-path">' + esc(tab.scriptId) + '</span></div><button class="icon-btn" data-action="tab-menu" data-id="' + esc(tab.id) + '" title="Tab actions">' + icon('more') + '</button></div>' +
    errorLine + '<div class="action-row">' + controls + '</div>' +
    '</div>' +
    '<div class="card card-stack">' +
    '<div class="row between"><h3 class="section-title">Telemetry</h3><span class="badge ' + (tel.online ? 'primary' : 'muted') + '">' + (tel.online ? 'Online' : 'Offline') + '</span></div>' +
    '<div class="hpmp-grid">' +
    renderMeter('HP', tel.hp, tel.maxHp, '', tel.online) +
    renderMeter('MP', tel.mp, tel.maxMp, 'mp', tel.online) +
    '</div>' +
    '<div class="stat-grid">' +
    statBox('Map', tel.online ? (tel.map || '—') : '—') +
    statBox('Cell / Pad', tel.online ? ((tel.cell || '—') + (tel.pad ? ' · ' + tel.pad : '')) : '—') +
    statBox('Deaths', tel.online ? fmtInt(tel.deaths) : '—') +
    statBox('Level', tel.online ? fmtInt(tel.level) : '—') +
    statBox('Gold', tel.online ? fmtInt(tel.gold) : '—') +
    statBox('Elapsed', fmtDuration(tab.elapsedSec)) +
    '</div>' +
    reconnectBanner + restartBanner +
    '</div>' +
    '</div>' +
    renderTelemetryPanels(tab) +
    renderTelemetryTiles(tab) +
    renderLogPanel(tab);
}

function renderMeter(label, value, max, cls, online) {
  const v = Number(value) || 0;
  const m = Number(max) || 0;
  const pct = m > 0 ? Math.max(0, Math.min(100, Math.round(v * 100 / m))) : 0;
  let fillCls = cls || '';
  if (label === 'HP' && pct <= 25) fillCls = 'danger';
  else if (label === 'HP' && pct <= 50) fillCls = 'warn';
  return '<div class="meter"><div class="meter-head"><span>' + label + '</span><span class="mono">' + (online ? fmtInt(v) + ' / ' + fmtInt(m) : '—') + '</span></div><div class="meter-track"><div class="meter-fill ' + fillCls + '" style="width:' + (online ? pct : 0) + '%"></div></div></div>';
}

function statBox(label, value) {
  return '<div class="stat"><div class="stat-label">' + esc(label) + '</div><div class="stat-value" title="' + esc(value) + '">' + esc(value) + '</div></div>';
}

function renderTelemetryPanels(tab) {
  const tel = tab.telemetry || {};
  const openPanel = state.expandedPanels[tab.id] || '';
  const equipment = tel.equipment || [];
  const classItem = equipment.find(e => String(e.slot).toLowerCase() === 'class');
  const gearSummary = classItem ? 'Class: ' + classItem.name + ' · ' + equipment.length + ' items' : (equipment.length ? equipment.length + ' items' : (tel.online ? 'No equipped items' : 'Offline'));
  const monsterSummary = tel.online ? ((tel.monsterTotal || 0) + ' in area') : 'Offline';
  const skills = tel.skills || { cdrPct: 0, manaMultiplier: 1, skills: [] };
  const skillsSummary = 'CDR ' + (Math.round((Number(skills.cdrPct) || 0) * 10) / 10) + '%';
  const panel = (id, ic, title, summary, cls, body) => {
    const open = openPanel === id;
    return '<div class="telemetry-panel ' + (open ? 'open' : '') + '"><button class="panel-toggle" data-action="toggle-panel" data-tab="' + esc(tab.id) + '" data-panel="' + id + '"><span class="icon-box ' + (cls || '') + '">' + icon(ic, 'sm') + '</span><span class="grow stack"><span class="panel-title">' + title + '</span><span class="panel-sub truncate">' + esc(summary) + '</span></span>' + icon('chevronRight', 'sm chev') + '</button><div class="panel-body">' + body + '</div></div>';
  };
  const equipmentBody = !tel.online ? '<p class="helper">Equip data appears after the character loads.</p>' : (equipment.length ? '<div class="detail-list">' + equipment.map(item => '<div class="detail-row"><div class="detail-main"><div class="detail-name">' + esc(item.name) + '</div><div class="detail-sub">' + esc(item.slot) + (item.enhancementLevel || item.rarity ? ' · Lv ' + (item.enhancementLevel || item.level || 0) + ' · R' + (item.rarity || 0) : '') + '</div></div><span class="badge ' + (item.enhancement ? 'secondary' : 'muted') + '">' + esc(item.enhancement || 'No enhancement') + '</span></div>').join('') + '</div>' : '<p class="helper">No equipped gear yet.</p>');
  const filter = state.monsterFilter[tab.id] || 'area';
  const monsters = (tel.monsters || []).filter(m => filter === 'alive' ? m.alive : true).sort((a, b) => (a.alive === b.alive ? 0 : (a.alive ? -1 : 1)) || ((a.hp || 0) - (b.hp || 0)));
  let monsterBody = '';
  if (!tel.online) monsterBody = '<p class="helper">Waiting for area data…</p>';
  else if (!monsters.length) monsterBody = '<p class="helper">No monsters in this area.</p>';
  else monsterBody = '<div class="row gap-sm" style="margin-bottom:8px"><div class="segmented"><button class="active" data-action="monster-filter" data-tab="' + esc(tab.id) + '" data-value="area">In area</button></div><span class="helper">' + monsters.length + ' monster' + (monsters.length === 1 ? '' : 's') + '</span></div><div class="detail-list panel-scroll" data-scroll-key="monsters-' + esc(tab.id) + '">' + monsters.map(m => {
    const pct = m.maxHp ? Math.max(0, Math.min(100, Math.round((m.hp || 0) * 100 / m.maxHp))) : 0;
    const hpCls = pct > 50 ? 'running' : (pct >= 20 ? 'starting' : 'error');
    const auraButton = m.auras ? '<button class="badge secondary" data-action="open-auras-monster" data-tab="' + esc(tab.id) + '" data-monster-id="' + esc(m.id) + '" data-monster-name="' + esc(m.name) + '">' + icon('sparkles', 'sm') + m.auras + ' aura' + (m.auras === 1 ? '' : 's') + '</button>' : '';
    return '<div class="monster-row" style="' + (m.alive ? '' : 'opacity:0.55') + ';' + (m.target ? 'border-color:var(--primary)' : '') + '"><div class="monster-head"><span class="grow row gap-xs wrap"><strong class="truncate">' + esc(m.name) + '</strong><span class="badge muted mono">id ' + esc(m.id || '—') + '</span>' + (m.cell ? '<span class="badge muted mono">' + esc(m.cell) + '</span>' : '') + (m.target ? '<span class="badge primary">Target</span>' : '') + '</span><span class="badge ' + (m.alive ? 'primary' : 'muted') + '">' + (m.alive ? 'Alive' : 'Dead') + '</span></div><div class="row gap-sm wrap">' + auraButton + '</div><div class="monster-hp"><span class="' + hpCls + '" style="width:' + pct + '%;background:var(--status-' + (pct > 50 ? 'running' : (pct >= 20 ? 'warning' : 'error')) + ')"></span></div><div class="row between helper mono"><span>' + fmtInt(m.hp) + ' / ' + fmtInt(m.maxHp) + '</span><span>' + pct + '%</span></div></div>';
  }).join('') + '</div>';
  const skillList = skills.skills || [];
  let skillsBody = '';
  if (!tel.online) skillsBody = '<p class="helper">Skill bar appears after the character loads.</p>';
  else if (!skillList.length) skillsBody = '<p class="helper">Skill bar appears after the character loads.</p>';
  else {
    const cdr = Number(skills.cdrPct) || 0;
    skillsBody = '<div class="row between wrap helper" style="margin-bottom:8px"><span>Cooldown Reduction ' + (Math.round(cdr * 10) / 10) + '% (cap 50%)</span><span class="mono">Mana x' + (Math.round((Number(skills.manaMultiplier) || 1) * 10) / 10) + '</span></div><div class="detail-list">' + skillList.map(s => {
      const rem = Math.max(0, Number(s.readyInMs) || 0);
      const eff = Math.max(0, Number(s.effectiveMs) || 0);
      const ready = Boolean(s.ready) || rem <= 0;
      const pct = ready ? 0 : (eff > 0 ? Math.min(100, Math.round(rem * 100 / eff)) : 100);
      const base = Number(s.cooldownMs) || 0;
      const sub = base > 0 ? (Math.round(base / 100) / 10) + 's → ' + (Math.round(eff / 100) / 10) + 's' : '';
      return '<div class="skill-row ' + (ready ? 'ready' : 'cooling') + '"><span class="skill-key">' + esc(s.slot) + '</span><div class="stack grow"><div class="row gap-xs wrap"><span style="font-weight:600;font-size:13px">' + esc(s.name || ('Slot ' + s.slot)) + '</span>' + (s.type ? '<span class="badge muted">' + esc(s.type) + '</span>' : '') + (s.target ? '<span class="badge muted">' + esc(s.target) + '</span>' : '') + (s.mana ? '<span class="badge muted mono">' + fmtInt(s.mana) + ' MP</span>' : '') + '</div>' + (ready ? '' : '<div class="progress-track" style="height:5px"><div class="progress-fill" style="width:' + pct + '%;background:var(--status-warning)"></div></div>') + (sub ? '<span class="helper mono">' + esc(sub) + '</span>' : '') + '</div><span class="skill-right ' + (ready ? 'muted' : '') + '" style="' + (ready ? 'color:var(--primary)' : 'color:var(--status-warning)') + '">' + (ready ? 'Ready' : (Math.round(rem / 100) / 10) + 's / ' + (Math.round(eff / 100) / 10) + 's') + '</span></div>';
    }).join('') + '</div>';
  }
  return '<section class="telemetry-panels">' +
    panel('equipment', 'shield', 'Equipped gear', gearSummary, 'primary', equipmentBody) +
    panel('monsters', 'target', 'Monster telemetry', monsterSummary, 'warn', monsterBody) +
    panel('skills', 'zap', 'Skills & cooldown', skillsSummary, 'primary', skillsBody) +
    '</section>';
}

function renderTelemetryTiles(tab) {
  const tel = tab.telemetry || {};
  const tile = (kind, ic, label, count) => '<button class="telemetry-tile" data-action="open-telemetry" data-kind="' + kind + '"><span class="icon-box ' + (kind === 'auras' ? 'warn' : (kind === 'bank' ? 'idle' : 'primary')) + '">' + icon(ic, 'sm') + '</span><span class="stack grow"><span class="tile-name">' + label + '</span><span class="tile-count">' + esc(count) + '</span></span>' + icon('chevronRight', 'sm') + '</button>';
  return '<section class="telemetry-tiles">' +
    tile('inventory', 'box', 'Inventory', (tel.online ? fmtInt(tel.inventoryCount) : '—') + ' items') +
    tile('bank', 'archive', 'Bank', (tel.online ? fmtInt(tel.bankCount) : '—') + ' items') +
    tile('temp', 'gift', 'Temp inventory', (tel.online ? fmtInt(tel.tempInventoryCount) : '—') + ' items') +
    tile('auras', 'sparkles', 'Auras', (tel.online ? fmtInt(tel.auraCount) : '—') + ' active') +
    '</section>';
}

function renderLogPanel(tab) {
  const ui = state.logUi;
  const lines = state.logs.tabId === tab.id ? state.logs.lines : [];
  const truncated = state.logs.tabId === tab.id ? state.logs.truncated : false;
  const query = String(ui.search || '').trim().toLowerCase();
  const filtered = lines.filter(line => {
    if (ui.filter !== 'all' && String(line.level || '').toLowerCase() !== ui.filter) return false;
    if (query && String(line.text || '').toLowerCase().indexOf(query) < 0) return false;
    return true;
  });
  const matchNote = query ? filtered.length + ' match' + (filtered.length === 1 ? '' : 'es') : '';
  let body = '';
  if (!lines.length) {
    body = '<div class="log-empty">' + icon('terminal', 'xl') + '<span>' + (tab.status === 'Ready' ? 'No logs yet. Press Start to run this script.' : 'No logs yet.') + '</span></div>';
  } else if (!filtered.length) {
    body = '<div class="log-empty">' + icon('search', 'xl') + '<span>No lines match the current filters.</span><button class="text-link" data-action="log-reset-filters">Clear filters</button></div>';
  } else {
    body = filtered.map(line => {
      const lvl = String(line.level || 'INFO').toLowerCase();
      const cls = ['warn', 'error', 'chat', 'debug', 'info'].includes(lvl) ? lvl : '';
      return '<div class="log-line ' + cls + '"><span class="log-time">' + esc(line.time || '') + '</span><span class="log-level">' + esc(String(line.level || 'INFO').toUpperCase()) + '</span><span class="log-text">' + esc(line.text || '') + '</span></div>';
    }).join('');
  }
  const chips = LOG_LEVELS.map(lvl => '<button class="chip-select ' + (ui.filter === lvl ? 'active' : '') + '" data-action="log-filter" data-level="' + lvl + '">' + lvl[0].toUpperCase() + lvl.slice(1) + '</button>').join('');
  const jump = (!ui.follow || ui.tailPaused) && filtered.length ? '<button class="log-jump" data-action="log-jump">' + icon('arrowDown', 'sm') + 'Jump to latest</button>' : '';
  const searchBar = ui.searchOpen ? '<div class="row gap-sm" style="margin-bottom:8px"><div class="input-wrap grow">' + icon('search', 'sm') + '<input class="input" id="log-search" data-focus="log-search" data-model="logUi.search" data-rerender="true" placeholder="Search log…" value="' + esc(ui.search) + '"></div><span class="helper mono" style="white-space:nowrap">' + esc(matchNote) + '</span><button class="icon-btn sm" data-action="clear-log-search">' + icon('x', 'sm') + '</button></div>' : '';
  const filterRow = ui.filtersOpen ? '<div class="chip-row">' + chips + '</div>' : '';
  return '<section class="log-card" id="log-shell">' +
    '<div class="log-head"><div class="log-head-title">' + icon('terminal', 'sm') + '<h3>Log</h3><span class="badge muted mono" id="log-count">' + lines.length + ' line' + (lines.length === 1 ? '' : 's') + '</span></div><div class="log-tools">' +
    '<button class="icon-btn sm" data-action="log-toggle-search" title="Search log">' + icon('search', 'sm') + '</button>' +
    '<button class="icon-btn sm" data-action="log-toggle-filters" title="Filter log">' + icon('filter', 'sm') + '</button>' +
    '<button class="icon-btn sm" data-action="log-toggle-tail" title="Pause tail" style="' + (ui.tailPaused ? 'color:var(--status-warning)' : '') + '">' + icon(ui.tailPaused ? 'play' : 'pause', 'sm') + '</button>' +
    '<button class="icon-btn sm" data-action="log-copy" title="Copy log">' + icon('copy', 'sm') + '</button>' +
    '<button class="icon-btn sm" data-action="log-export" title="Export log">' + icon('download', 'sm') + '</button>' +
    '<button class="icon-btn sm danger" data-action="log-clear" title="Clear log">' + icon('trash', 'sm') + '</button>' +
    '</div></div>' +
    (ui.searchOpen || ui.filtersOpen ? '<div class="log-filters open">' + searchBar + filterRow + '</div>' : '') +
    '<div class="log-viewport-wrap"><div class="log-viewport" data-scroll-key="log-' + esc(tab.id) + '" id="log-viewport">' + body + '</div>' + jump + '</div>' +
    (truncated ? '<div class="log-filter-note" style="padding:7px 10px;border-top:1px solid var(--outline-variant)">Showing last ' + lines.length + ' lines</div>' : '') +
    '</section>';
}

function ensureLogs(force) {
  const tab = activeTab();
  if (!tab) return;
  if (state.logs.tabId !== tab.id) {
    state.logs = { tabId: tab.id, lines: [], lastSeq: 0, generation: 0, count: 0, truncated: false, reset: false, loading: false };
    state.logUi = { filter: 'all', search: '', searchOpen: false, filtersOpen: true, follow: true, tailPaused: false };
    state.monsterFilter[tab.id] = state.monsterFilter[tab.id] || 'area';
    refreshLogs(true);
  } else if (force) {
    refreshLogs(true);
  }
}

function loadLogsForActive(force) {
  if (state.route.name === 'tabs' && state.nav === 'tabs') ensureLogs(Boolean(force));
}

let logFetchBusy = false;
async function refreshLogs(reset) {
  const tab = activeTab();
  if (!tab) return;
  if (logFetchBusy) return;
  logFetchBusy = true;
  try {
    const after = reset || state.logs.tabId !== tab.id ? 0 : state.logs.lastSeq;
    const data = await api('/api/logs?tab=' + encodeURIComponent(tab.id) + '&after=' + encodeURIComponent(after));
    const sameTab = state.logs.tabId === tab.id;
    let lines = sameTab && !reset && !data.reset ? state.logs.lines : [];
    if (data.reset || reset || !sameTab || data.generation !== state.logs.generation) lines = [];
    if (data.lines && data.lines.length) lines = lines.concat(data.lines);
    state.logs = {
      tabId: tab.id,
      lines,
      lastSeq: data.lastSeq || 0,
      generation: data.generation || 0,
      count: data.count || lines.length,
      truncated: Boolean(data.truncated),
      reset: Boolean(data.reset),
      loading: false
    };
    updateLogDom(tab);
  } catch (err) {
  } finally {
    logFetchBusy = false;
  }
}

function updateLogDom(tab) {
  if (state.route.name !== 'tabs' || state.nav !== 'tabs' || !tab) return;
  const shell = document.getElementById('log-shell');
  if (!shell) return;
  const active = document.activeElement;
  const searchFocused = active && active.id === 'log-search';
  if (searchFocused) return;
  const wrap = shell.querySelector('.log-viewport');
  const prevTop = wrap ? wrap.scrollTop : 0;
  const nearBottom = wrap ? (wrap.scrollHeight - wrap.scrollTop - wrap.clientHeight < 60) : true;
  shell.outerHTML = renderLogPanel(tab);
  const next = document.getElementById('log-viewport');
  if (next) {
    const ui = state.logUi;
    if (ui.follow && !ui.tailPaused && nearBottom) next.scrollTop = next.scrollHeight;
    else next.scrollTop = prevTop;
  }
}

function renderResourceModal() {
  const res = state.data.resources || {};
  const cpu = res.cpu == null ? '—' : res.cpu + '%';
  const ram = res.ramMb == null ? '—' : res.ramMb + ' MB';
  return '<div class="modal-backdrop" data-backdrop="true"><div class="modal sheet"><div class="modal-head"><div class="modal-title-wrap">' + icon('cpu') + '<h2>App resource usage</h2></div><button class="icon-btn" data-action="close-modal">' + icon('x') + '</button></div><div class="modal-body"><p class="helper">Total app usage (all tabs) · Updated 1s ago</p><div class="resource-sheet-grid"><div class="resource-stat"><div class="stat-label">Total CPU</div><div class="val">' + esc(cpu) + '</div></div><div class="resource-stat ram"><div class="stat-label">Total RAM</div><div class="val">' + esc(ram) + '</div></div></div><p class="helper">One aggregate reading for the whole app across every open tab.</p></div><div class="modal-foot"><button class="btn primary" data-action="close-modal">Close</button></div></div></div>';
}

const TELEMETRY_TITLES = { inventory: 'Inventory', bank: 'Bank', temp: 'Temp inventory', auras: 'Auras' };
const ITEM_PAGE_SIZE = 80;
const TELEMETRY_ICONS = { inventory: 'box', bank: 'archive', temp: 'gift', auras: 'sparkles' };

function openTelemetry(tabId, kind, options) {
  const tab = findTab(tabId);
  if (!tab) return;
  const opts = options || {};
  state.telemetry = {
    tabId,
    kind,
    data: null,
    loading: true,
    error: '',
    search: '',
    filter: 'All',
    sort: opts.sort || (kind === 'auras' ? 'expiring' : 'name'),
    expanded: {},
    scope: opts.scope || 'self',
    focusMonsterId: opts.monsterId || '',
    copied: false,
    signature: '',
    limit: ITEM_PAGE_SIZE,
    limitKey: ''
  };
  state.modal = { type: 'telemetry' };
  state.menu = null;
  fetchTelemetry(true);
  render();
  if (opts.monsterId) {
    setTimeout(() => {
      const el = document.querySelector('[data-monster-group="' + CSS.escape(opts.monsterId) + '"]');
      if (el && el.scrollIntoView) el.scrollIntoView({ block: 'start', behavior: 'smooth' });
    }, 80);
  }
}

let telemetryBusy = false;
function telemetrySignature(kind, data) {
  if (!data) return '';
  if (kind === 'auras') {
    const cleanAura = a => [a.name, a.rawName, a.type, a.duration, a.stacks, a.value, a.source, a.expiresAt, a.permanent];
    const clean = {
      online: data.online,
      selfCount: data.selfCount,
      monsterCount: data.monsterCount,
      self: (data.self || []).map(cleanAura),
      monsters: (data.monsters || []).map(g => [g.id, g.name, g.alive, g.hp, g.maxHp, (g.auras || []).map(cleanAura)])
    };
    return JSON.stringify(clean);
  }
  return JSON.stringify(data);
}

async function fetchTelemetry(force) {
  const t = state.telemetry;
  if (!t || telemetryBusy) return;
  if (!force && state.modal && state.modal.type !== 'telemetry') return;
  const tab = findTab(t.tabId);
  if (!tab) {
    if (state.modal && state.modal.type === 'telemetry') state.modal = null;
    state.telemetry = null;
    render();
    return;
  }
  telemetryBusy = true;
  try {
    const data = await api('/api/tabs/' + encodeURIComponent(t.tabId) + '/telemetry?kind=' + encodeURIComponent(t.kind));
    if (state.telemetry && state.telemetry.tabId === t.tabId && state.telemetry.kind === t.kind) {
      const sig = telemetrySignature(t.kind, data);
      const changed = force || sig !== state.telemetry.signature;
      state.telemetry.data = data;
      state.telemetry.loading = false;
      state.telemetry.error = '';
      state.telemetry.signature = sig;
      if (changed && state.modal && state.modal.type === 'telemetry' && !isFormFieldFocused()) render();
    }
  } catch (err) {
    if (state.telemetry && state.telemetry.tabId === t.tabId && state.telemetry.kind === t.kind) {
      const message = err.message || 'Telemetry unavailable';
      const changed = state.telemetry.error !== message;
      state.telemetry.loading = false;
      state.telemetry.error = message;
      if (changed && state.modal && state.modal.type === 'telemetry' && !isFormFieldFocused()) render();
    }
  } finally {
    telemetryBusy = false;
  }
}

function itemCategoryIcon(item) {
  if (item.category === 'classes') return 'sparkles';
  if (item.category === 'gear') return 'shield';
  if (item.category === 'items') return 'box';
  return 'folder';
}

function itemMetaLine(item) {
  const bits = [];
  if (item.enhancement) bits.push(item.enhancement + (item.enhancementLevel ? ' Lv ' + item.enhancementLevel : '') + (item.enhancementRarity ? ' · R' + item.enhancementRarity : ''));
  if (item.level) bits.push('Lv ' + item.level);
  if (item.rarity) bits.push('R' + item.rarity);
  if (item.dps) bits.push('DPS ' + fmtInt(item.dps));
  return bits.join(' · ');
}

function filterItems(items, kind, filter, query) {
  const q = String(query || '').trim().toLowerCase();
  return items.filter(item => {
    if (filter === 'Equipped' && !item.equipped) return false;
    if (['Gear', 'Classes', 'Items', 'Other'].includes(filter)) {
      const map = { Gear: 'gear', Classes: 'classes', Items: 'items', Other: 'other' };
      if (item.category !== map[filter]) return false;
    }
    if (!q) return true;
    return [item.name, item.description, item.id, item.typeLabel, item.enhancement].some(v => String(v || '').toLowerCase().indexOf(q) >= 0);
  });
}

function sortItems(items, sort) {
  const list = items.slice();
  if (sort === 'qty') list.sort((a, b) => (b.qty || 0) - (a.qty || 0) || String(a.name).localeCompare(String(b.name)));
  else if (sort === 'rarity') list.sort((a, b) => (b.rarity || 0) - (a.rarity || 0) || String(a.name).localeCompare(String(b.name)));
  else list.sort((a, b) => String(a.name || '').localeCompare(String(b.name || '')));
  return list;
}

function renderItemRow(item, kind, expanded, badge) {
  const key = String(kind) + ':' + String(item.id);
  const open = Boolean(expanded[key]);
  const meta = itemMetaLine(item);
  const flags = [];
  if (item.equipped && kind === 'inventory') flags.push('<span class="badge primary">Equipped</span>');
  if (item.temp || kind === 'temp') flags.push('<span class="badge warn">Temporary</span>');
  if (kind === 'bank') flags.push('<span class="badge muted">In bank</span>');
  const detailRows = [];
  if (item.description) detailRows.push('<div class="item-detail-desc">' + esc(item.description) + '</div>');
  const kv = [];
  const add = (k, v) => { if (v !== '' && v !== null && v !== undefined && v !== 0 && v !== false) kv.push('<div class="kv"><span class="k">' + esc(k) + '</span><span class="v">' + esc(v) + '</span></div>'); };
  add('Item ID', item.id);
  add('Type', item.typeLabel);
  add('Slot', item.slot);
  add('Level', item.level);
  add('Rarity', item.rarity ? 'R' + item.rarity : '');
  add('DPS', item.dps);
  add('Range', item.range);
  add('Element', item.element);
  add('Enhancement', item.enhancement);
  add('Enh level', item.enhancementLevel);
  add('Enh rarity', item.enhancementRarity ? 'R' + item.enhancementRarity : '');
  add('Enh DPS', item.enhancementDps);
  add('Max stack', item.maxStack > 1 ? item.maxStack : '');
  add('Cost', item.cost);
  if (item.upgrade) add('Upgrade required', 'Yes');
  if (item.acs) add('AC item', 'Yes');
  if (item.house) add('House item', 'Yes');
  if (item.stackable) add('Stackable', 'Yes');
  const chev = '<span class="item-side"><span class="qty">' + ((item.qty || 1) > 1 ? '×' + fmtInt(item.qty) : '') + '</span>' + icon('chevronRight', 'sm') + '</span>';
  return '<div class="item-row ' + (open ? 'open' : '') + '">' +
    '<button class="item-row-main" data-action="telemetry-toggle-row" data-key="' + esc(key) + '"><span class="item-icon ' + (item.equipped ? 'primary' : '') + '">' + icon(itemCategoryIcon(item), 'sm') + '</span><span class="item-main"><span class="item-name"><span class="name-text">' + esc(item.name || 'Unknown item') + '</span>' + flags.join('') + (item.typeLabel ? '<span class="badge muted">' + esc(item.typeLabel) + '</span>' : '') + (item.enhancement ? '<span class="badge secondary">' + esc(item.enhancement) + '</span>' : (item.category === 'gear' ? '<span class="badge muted">No enhancement</span>' : '')) + '</span><span class="item-sub">' + esc(meta || ('ID ' + (item.id || '—'))) + '</span></span>' + chev + '</button>' +
    (open ? '<div class="item-detail">' + detailRows.join('') + (kv.length ? '<div class="kv-grid">' + kv.join('') + '</div>' : '') + '</div>' : '') +
    '</div>';
}

function resetTelemetryLimit(t) {
  const key = [t.kind, t.filter, t.search, t.scope].join('|');
  if (t.limitKey !== key) {
    t.limitKey = key;
    t.limit = ITEM_PAGE_SIZE;
  }
}

function renderItemsTelemetry(t, tab) {
  resetTelemetryLimit(t);
  const kind = t.kind;
  const data = t.data || {};
  const title = TELEMETRY_TITLES[kind];
  if (t.loading && !t.data) {
    return telemetryShell(title, kind, '', '<div class="loading-row"><span class="spinner"></span>Loading ' + esc(title.toLowerCase()) + '…</div>');
  }
  if (t.error) {
    return telemetryShell(title, kind, '', '<div class="banner error">' + icon('alert', 'sm') + '<span>' + esc(t.error) + '</span></div><button class="btn secondary" data-action="telemetry-refresh">Try again</button>');
  }
  if (!data.online) {
    const msg = kind === 'inventory' ? 'Inventory appears after the character loads.' : (kind === 'bank' ? 'Bank appears after the character loads.' : 'Temporary inventory appears after the character loads.');
    return telemetryShell(title, kind, 'Offline', '<div class="empty-state">' + icon('wifi') + '<h3>Offline</h3><p>' + msg + '</p></div>');
  }
  const items = data.items || [];
  const present = new Set(items.map(i => i.category));
  const chips = [];
  if (kind === 'inventory' && items.some(i => i.equipped)) chips.push('Equipped');
  ['Gear', 'Classes', 'Items', 'Other'].forEach(label => {
    const cat = label.toLowerCase();
    if (present.has(cat)) chips.push(label);
  });
  const filter = t.filter === 'All' || chips.includes(t.filter) ? t.filter : 'All';
  const filtered = sortItems(filterItems(items, kind, filter, t.search), t.sort);
  let headerMeta = '';
  if (kind === 'inventory' && data.gold) headerMeta = 'Gold ' + fmtInt(data.gold);
  else if (kind === 'temp') headerMeta = 'Temporary items held by this character';
  const bankLoading = kind === 'bank' && !data.bankLoaded ? '<div class="loading-row"><span class="spinner"></span>Loading bank…</div>' : '';
  let listHtml = '';
  if (kind === 'bank' && !data.bankLoaded && !items.length) {
    listHtml = '<div class="empty-state"><span class="spinner"></span><h3>Loading bank…</h3><p>Bank items will appear as they load.</p></div>';
  } else if (!items.length) {
    const empty = kind === 'inventory' ? 'Inventory is empty.' : (kind === 'bank' ? 'Bank is empty.' : 'No temporary items.');
    listHtml = '<div class="empty-state">' + icon(TELEMETRY_ICONS[kind]) + '<h3>Empty</h3><p>' + empty + '</p></div>';
  } else if (!filtered.length) {
    listHtml = '<div class="empty-state">' + icon('search') + '<h3>No matches</h3><p>No items match your filters.</p><button class="btn secondary" data-action="telemetry-clear-filters">Clear filters</button></div>';
  } else {
    const limit = Number(t.limit) || ITEM_PAGE_SIZE;
    const visible = filtered.slice(0, limit);
    const remaining = filtered.length - visible.length;
    listHtml = visible.map(item => renderItemRow(item, kind, t.expanded)).join('') +
      '<div class="list-more"><div class="row between gap-sm wrap"><span class="helper mono">Showing ' + fmtInt(visible.length) + ' of ' + fmtInt(filtered.length) + '</span>' + (remaining > 0 ? '<button class="btn sm secondary" data-action="telemetry-show-more">Show ' + Math.min(100, remaining) + ' more' + (remaining > 100 ? ' (' + fmtInt(remaining) + ' left)' : '') + '</button>' : '<span class="helper">All shown</span>') + '</div></div>';
  }
  const toolbar = '<div class="telemetry-toolbar">' +
    '<div class="input-wrap">' + icon('search', 'sm') + '<input class="input" id="telemetry-search" data-focus="telemetry-search" data-model="telemetry.search" data-rerender="true" placeholder="Search items…" value="' + esc(t.search) + '">' + (t.search ? '<button class="icon-btn sm input-action" data-action="telemetry-clear-search">' + icon('x', 'sm') + '</button>' : '') + '</div>' +
    '<div class="row between gap-sm wrap"><div class="chip-row">' + ['All'].concat(chips).map(c => '<button class="chip-select ' + (filter === c ? 'active' : '') + '" data-action="telemetry-filter" data-value="' + esc(c) + '">' + esc(c) + '</button>').join('') + '</div>' +
    '<select class="select" style="width:auto;min-height:32px;padding:4px 8px;font-size:12px" data-model="telemetry.sort" data-rerender="true"><option value="name"' + (t.sort === 'name' ? ' selected' : '') + '>Name A–Z</option><option value="qty"' + (t.sort === 'qty' ? ' selected' : '') + '>Qty high → low</option><option value="rarity"' + (t.sort === 'rarity' ? ' selected' : '') + '>Rarity high → low</option></select></div>' +
    '<div class="filter-summary"><span>' + (t.search ? filtered.length + ' of ' + items.length + ' items' : items.length + ' item' + (items.length === 1 ? '' : 's')) + (headerMeta ? ' · ' + esc(headerMeta) : '') + '</span>' + (t.search || filter !== 'All' ? '<button class="text-link" data-action="telemetry-clear-filters">Reset</button>' : '') + '</div>' +
    bankLoading +
    '</div>';
  const countLabel = items.length + ' item' + (items.length === 1 ? '' : 's');
  const copyLabel = t.copied ? 'Copied' : 'Copy visible list';
  const shell = '<div class="modal-backdrop" data-backdrop="true"><div class="modal telemetry-modal"><div class="modal-head"><div class="modal-title-wrap">' + icon(TELEMETRY_ICONS[kind]) + '<h2>' + esc(title) + '</h2><span class="badge muted">' + esc(countLabel) + '</span></div><div class="row gap-xs"><button class="btn sm ghost" data-action="telemetry-copy">' + icon('copy', 'sm') + '<span class="d-none-mobile">' + copyLabel + '</span></button><button class="icon-btn" data-action="close-modal">' + icon('x') + '</button></div></div>' + toolbar + '<div class="telemetry-scroll" data-scroll-key="telemetry-scroll">' + listHtml + '<p class="helper" style="text-align:center">Read-only telemetry · updates live while open</p></div></div></div>';
  return shell;
}

function auraRow(aura, expanded, prefix) {
  const key = prefix + ':' + (aura.rawName || aura.name);
  const open = Boolean(expanded[key]);
  const permanent = Boolean(aura.permanent) || (!aura.expiresAt && (Number(aura.duration) || 0) <= 0);
  const remaining = permanent ? 0 : Math.max(0, (Number(aura.expiresAt) || 0) - Date.now());
  const timeText = permanent ? 'No expiry' : fmtCountdown(remaining || aura.expiresInMs || 0);
  const durationMs = (Number(aura.duration) || 0) * 1000;
  const pct = permanent || durationMs <= 0 ? 100 : Math.max(0, Math.min(100, Math.round((remaining || aura.expiresInMs || 0) * 100 / durationMs)));
  const badges = [];
  if ((aura.stacks || 1) !== 1) badges.push('<span class="badge muted mono">×' + fmtInt(aura.stacks) + '</span>');
  if ((aura.value || 0) > 0) badges.push('<span class="badge secondary">Value ' + fmtInt(aura.value) + '</span>');
  if (aura.source) badges.push('<span class="badge muted">' + esc(aura.source) + '</span>');
  if (aura.type) badges.push('<span class="badge muted">' + esc(aura.type) + '</span>');
  const kv = [];
  const add = (k, v) => { if (v !== '' && v !== null && v !== undefined) kv.push('<div class="kv"><span class="k">' + esc(k) + '</span><span class="v">' + esc(v) + '</span></div>'); };
  add('Source spell', aura.source || '—');
  add('Aura type', aura.type || '—');
  add('Duration', permanent ? 'Permanent' : fmtInt(aura.duration) + 's');
  add('Expiration', permanent ? 'No expiry' : new Date(Number(aura.expiresAt) || Date.now()).toLocaleTimeString());
  add('Stacks', fmtInt(aura.stacks || 1));
  add('Value', fmtInt(aura.value || 0));
  add('Full name', aura.rawName || aura.name || '—');
  return '<div class="item-row ' + (open ? 'open' : '') + '">' +
    '<button class="item-row-main" data-action="telemetry-toggle-row" data-key="' + esc(key) + '"><span class="item-icon warn">' + icon('sparkles', 'sm') + '</span><span class="item-main"><span class="item-name"><span class="name-text">' + esc(aura.name || aura.rawName || 'Aura') + '</span>' + badges.join('') + '</span>' + (permanent ? '' : '<div class="progress-track" style="height:4px;margin-top:4px"><div class="progress-fill" style="width:' + pct + '%;background:' + (pct <= 25 ? 'var(--status-warning)' : 'var(--log-chat)') + '"></div></div>') + '</span><span class="item-side"><span class="timer-chip" data-expires-at="' + (permanent ? '0' : esc(String(Number(aura.expiresAt) || 0))) + '" style="color:' + (permanent ? 'var(--on-surface-variant)' : 'var(--on-surface)') + '">' + esc(timeText) + '</span>' + icon('chevronRight', 'sm') + '</span></button>' +
    (open ? '<div class="item-detail"><div class="kv-grid">' + kv.join('') + '</div></div>' : '') +
    '</div>';
}

function filterAuras(list, query) {
  const q = String(query || '').trim().toLowerCase();
  if (!q) return list.slice();
  return list.filter(a => [a.name, a.rawName, a.type, a.source].some(v => String(v || '').toLowerCase().indexOf(q) >= 0));
}

function sortAuras(list, sort) {
  const arr = list.slice();
  if (sort === 'name') arr.sort((a, b) => String(a.name || '').localeCompare(String(b.name || '')));
  else arr.sort((a, b) => {
    const pa = a.permanent || !a.expiresAt ? Number.MAX_SAFE_INTEGER : (a.expiresAt - Date.now());
    const pb = b.permanent || !b.expiresAt ? Number.MAX_SAFE_INTEGER : (b.expiresAt - Date.now());
    return pa - pb;
  });
  return arr;
}

function renderAurasTelemetry(t, tab) {
  resetTelemetryLimit(t);
  const data = t.data || {};
  const title = 'Auras';
  if (t.loading && !t.data) return telemetryShell(title, 'auras', '', '<div class="loading-row"><span class="spinner"></span>Loading auras…</div>');
  if (t.error) return telemetryShell(title, 'auras', '', '<div class="banner error">' + icon('alert', 'sm') + '<span>' + esc(t.error) + '</span></div><button class="btn secondary" data-action="telemetry-refresh">Try again</button>');
  if (!data.online) {
    const offlineMsg = t.scope === 'self' ? 'Aura data appears after the character loads.' : 'Aura data appears after the area loads.';
    return telemetryShell(title, 'auras', 'Offline', '<div class="empty-state">' + icon('wifi') + '<h3>Offline</h3><p>' + offlineMsg + '</p></div>', t);
  }
  const scope = t.scope === 'monsters' ? 'monsters' : 'self';
  const selfAuras = sortAuras(filterAuras(data.self || [], t.search), t.sort);
  const searchQ = String(t.search || '').trim().toLowerCase();
  const monsterGroups = (data.monsters || []).map(group => {
    const auras = filterAuras(group.auras || [], t.search);
    if (searchQ) {
      const nameHit = String(group.name || '').toLowerCase().indexOf(searchQ) >= 0;
      if (!nameHit && !auras.length) return null;
      return Object.assign({}, group, { auras: nameHit && !auras.length ? (group.auras || []) : auras });
    }
    return Object.assign({}, group, { auras: sortAuras(auras, 'expiring') });
  }).filter(Boolean);
  let listHtml = '';
  if (scope === 'self') {
    if (!(data.self || []).length) listHtml = '<div class="empty-state">' + icon('sparkles') + '<h3>No active auras</h3><p>No active auras on this character.</p></div>';
    else if (!selfAuras.length) listHtml = '<div class="empty-state">' + icon('search') + '<h3>No matches</h3><p>No auras match your search.</p><button class="btn secondary" data-action="telemetry-clear-filters">Clear search</button></div>';
    else {
      const limit = Number(t.limit) || ITEM_PAGE_SIZE;
      const visible = selfAuras.slice(0, limit);
      const remaining = selfAuras.length - visible.length;
      listHtml = visible.map(a => auraRow(a, t.expanded, 'self')).join('') +
        (remaining > 0 || selfAuras.length > 20 ? '<div class="list-more"><div class="row between gap-sm wrap"><span class="helper mono">Showing ' + fmtInt(visible.length) + ' of ' + fmtInt(selfAuras.length) + '</span>' + (remaining > 0 ? '<button class="btn sm secondary" data-action="telemetry-show-more">Show ' + Math.min(100, remaining) + ' more</button>' : '<span class="helper">All shown</span>') + '</div></div>' : '');
    }
  } else {
    if (!monsterGroups.length) listHtml = '<div class="empty-state">' + icon('sparkles') + '<h3>No monster auras</h3><p>' + (searchQ ? 'No auras match your search.' : 'No monster auras in this area.') + '</p>' + (searchQ ? '<button class="btn secondary" data-action="telemetry-clear-filters">Clear search</button>' : '') + '</div>';
    else {
      const limit = Number(t.limit) || ITEM_PAGE_SIZE;
      const visibleGroups = monsterGroups.slice(0, limit);
      const remainingGroups = monsterGroups.length - visibleGroups.length;
      listHtml = visibleGroups.map(group => '<div class="aura-group" data-monster-group="' + esc(group.id) + '"><div class="aura-group-head"><span class="grow truncate">' + esc(group.name || 'Monster') + ' <span class="muted mono">id ' + esc(group.id) + ' · ' + (group.alive ? 'Alive' : 'Dead') + '</span></span><span class="badge ' + (group.alive ? 'primary' : 'muted') + '">' + (group.auras || []).length + ' aura' + ((group.auras || []).length === 1 ? '' : 's') + '</span></div><div class="aura-group-body">' + (group.auras || []).map(a => auraRow(a, t.expanded, 'monster:' + group.id)).join('') + '</div></div>').join('') + (remainingGroups > 0 || monsterGroups.length > 20 ? '<div class="list-more"><div class="row between gap-sm wrap"><span class="helper mono">Showing ' + fmtInt(visibleGroups.length) + ' of ' + fmtInt(monsterGroups.length) + ' monsters</span>' + (remainingGroups > 0 ? '<button class="btn sm secondary" data-action="telemetry-show-more">Show ' + Math.min(30, remainingGroups) + ' more monsters</button>' : '') + '</div></div>' : '');
    }
  }
  const count = scope === 'self' ? (data.selfCount || (data.self || []).length) : (data.monsterCount || 0);
  const filteredCount = scope === 'self' ? selfAuras.length : monsterGroups.reduce((sum, g) => sum + (g.auras || []).length, 0);
  const toolbar = '<div class="telemetry-toolbar">' +
    '<div class="row between gap-sm wrap"><div class="segmented"><button class="' + (scope === 'self' ? 'active' : '') + '" data-action="telemetry-scope" data-value="self">Self</button><button class="' + (scope === 'monsters' ? 'active' : '') + '" data-action="telemetry-scope" data-value="monsters">Monsters</button></div><span class="badge muted">' + (scope === 'self' ? count + ' active' : count + ' active') + '</span></div>' +
    '<div class="input-wrap">' + icon('search', 'sm') + '<input class="input" id="telemetry-search" data-focus="telemetry-search" data-model="telemetry.search" data-rerender="true" placeholder="Search auras…" value="' + esc(t.search) + '">' + (t.search ? '<button class="icon-btn sm input-action" data-action="telemetry-clear-search">' + icon('x', 'sm') + '</button>' : '') + '</div>' +
    '<div class="row between gap-sm wrap"><div class="chip-row">' + (scope === 'self' ? '<button class="chip-select ' + (t.sort === 'expiring' ? 'active' : '') + '" data-action="telemetry-aura-sort" data-value="expiring">Expiring soon</button><button class="chip-select ' + (t.sort === 'name' ? 'active' : '') + '" data-action="telemetry-aura-sort" data-value="name">Name A–Z</button>' : '<span class="helper">Grouped by monster</span>') + '</div><span class="helper mono">' + (t.search ? filteredCount + ' of ' + count + ' active' : '') + '</span></div>' +
    '</div>';
  return '<div class="modal-backdrop" data-backdrop="true"><div class="modal telemetry-modal"><div class="modal-head"><div class="modal-title-wrap">' + icon('sparkles') + '<h2>Auras</h2><span class="badge muted">' + count + ' active</span></div><div class="row gap-xs"><button class="btn sm ghost" data-action="telemetry-copy">' + icon('copy', 'sm') + '<span class="d-none-mobile">' + (t.copied ? 'Copied' : 'Copy visible list') + '</span></button><button class="icon-btn" data-action="close-modal">' + icon('x') + '</button></div></div>' + toolbar + '<div class="telemetry-scroll" data-scroll-key="telemetry-scroll">' + listHtml + '<p class="helper" style="text-align:center">Read-only telemetry · updates live while open</p></div></div></div>';
}

function telemetryShell(title, kind, badge, body, t) {
  const modal = t || state.telemetry || {};
  let scopeBar = '';
  if (kind === 'auras') {
    const scope = modal.scope === 'monsters' ? 'monsters' : 'self';
    scopeBar = '<div class="telemetry-toolbar"><div class="segmented"><button class="' + (scope === 'self' ? 'active' : '') + '" data-action="telemetry-scope" data-value="self">Self</button><button class="' + (scope === 'monsters' ? 'active' : '') + '" data-action="telemetry-scope" data-value="monsters">Monsters</button></div></div>';
  }
  return '<div class="modal-backdrop" data-backdrop="true"><div class="modal telemetry-modal"><div class="modal-head"><div class="modal-title-wrap">' + icon(TELEMETRY_ICONS[kind] || 'box') + '<h2>' + esc(title) + '</h2>' + (badge ? '<span class="badge muted">' + esc(badge) + '</span>' : '') + '</div><button class="icon-btn" data-action="close-modal">' + icon('x') + '</button></div>' + scopeBar + '<div class="telemetry-scroll" data-scroll-key="telemetry-scroll">' + body + '</div></div></div>';
}

function telemetryCopyText() {
  const t = state.telemetry;
  if (!t || !t.data) return '';
  const lines = [];
  const q = String(t.search || '').trim().toLowerCase();
  if (t.kind === 'auras') {
    if (t.scope === 'self') {
      filterAuras(t.data.self || [], t.search).forEach(a => lines.push(a.name + (a.permanent ? '' : ' (' + fmtCountdown((a.expiresAt || 0) - Date.now()) + ')')));
    } else {
      (t.data.monsters || []).forEach(g => (g.auras || []).forEach(a => {
        const hit = String(a.name || '').toLowerCase().indexOf(q) >= 0 || String(g.name || '').toLowerCase().indexOf(q) >= 0;
        if (hit) lines.push(g.name + ': ' + a.name);
      }));
    }
  } else {
    const data = t.data;
    let items = data.items || [];
    const present = new Set(items.map(i => i.category));
    const chips = [];
    if (t.kind === 'inventory' && items.some(i => i.equipped)) chips.push('Equipped');
    ['Gear', 'Classes', 'Items', 'Other'].forEach(label => { if (present.has(label.toLowerCase())) chips.push(label); });
    const filter = t.filter === 'All' || chips.includes(t.filter) ? t.filter : 'All';
    sortItems(filterItems(items, t.kind, filter, t.search), t.sort).forEach(item => lines.push((item.name || 'Unknown') + ' ×' + (item.qty || 1)));
  }
  return lines.join('\n');
}

function copyText(text) {
  const value = String(text || '');
  if (!value) {
    toast('Nothing to copy', 'warn');
    return;
  }
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(value).then(() => toast('Copied to clipboard', 'success')).catch(() => fallbackCopy(value));
  } else fallbackCopy(value);
}

function fallbackCopy(value) {
  const area = document.createElement('textarea');
  area.value = value;
  area.style.position = 'fixed';
  area.style.opacity = '0';
  document.body.appendChild(area);
  area.select();
  try {
    document.execCommand('copy');
    toast('Copied to clipboard', 'success');
  } catch (err) {
    toast('Copy failed', 'error');
  }
  document.body.removeChild(area);
}

function selectedSlaveIds(group) {
  if (!group) return [];
  const slaves = group.slaves || [];
  const existing = state.selectedSlaves[group.id];
  if (!Array.isArray(existing)) {
    const all = slaves.map(s => s.id);
    state.selectedSlaves[group.id] = all;
    return all;
  }
  const ids = new Set(slaves.map(s => s.id));
  const filtered = existing.filter(id => ids.has(id));
  state.selectedSlaves[group.id] = filtered;
  return filtered;
}

function initSelectedSlaves() {
  const groups = state.data ? state.data.slaveryGroups || [] : [];
  groups.forEach(group => {
    if (!Array.isArray(state.selectedSlaves[group.id])) state.selectedSlaves[group.id] = (group.slaves || []).map(s => s.id);
  });
}

function globalScriptsCatalog() {
  return state.scripts.scripts || [];
}

function slaveryScriptAvailable() {
  if (!state.scriptsLoaded) return true;
  return Boolean(scriptById('bot.slavery.bot_slave'));
}

function resolvedSlave(group, slave) {
  const overrides = slave.overrides || {};
  return {
    followPlayer: String(overrides.followPlayer || '').trim() || String(group.masterPlayer || '').trim(),
    server: String(overrides.server || '').trim() || String(group.server || '').trim(),
    room: String(overrides.room || '').trim() || String(group.room || ''),
    class: String(slave.charClass || '').trim()
  };
}

function hasSlaveOverride(group, slave) {
  const overrides = slave.overrides || {};
  return Boolean(String(overrides.followPlayer || '').trim() || String(overrides.server || '').trim() || String(overrides.room || '').trim());
}

function thresholdRule(operator, threshold, skills, label) {
  const n = Number(threshold) || 0;
  if (n <= 0) return '';
  return label + ' ' + (operator || '<') + ' ' + n + '%' + (skills ? ' → ' + skills : '');
}

function thresholdSummary(slave) {
  const parts = [];
  const hp = thresholdRule(slave.hpOperator, slave.hpThreshold, slave.hpSkills, 'HP');
  const mp = thresholdRule(slave.mpOperator, slave.mpThreshold, slave.mpSkills, 'MP');
  if (hp) parts.push(hp);
  if (mp) parts.push(mp);
  return parts.length ? parts.join(' · ') : 'No HP/MP rules';
}

function skillTokensValid(text) {
  const raw = String(text || '').trim();
  if (!raw) return true;
  return raw.split(',').map(x => x.trim()).every(token => /^[1-5]$/.test(token));
}

function normalizeSkillsText(text) {
  const tokens = String(text || '').split(',').map(x => x.trim()).filter(Boolean);
  const valid = tokens.every(token => /^[1-5]$/.test(token)) && tokens.length > 0;
  return valid ? tokens.join(',') : '1,2,3,4';
}

function validateSlaveDraft(slave, group) {
  const errors = {};
  const username = String(slave.username || '').trim();
  const password = String(slave.password || '').trim();
  if (!username) errors.username = 'Username is required.';
  if (!password) errors.password = 'Password is required.';
  if (!String(slave.charClass || '').trim()) errors.charClass = 'Farm class is required.';
  if (!skillTokensValid(slave.skills)) errors.skills = 'Use skill slots 1–5, separated by commas.';
  if (!skillTokensValid(slave.hpSkills)) errors.hpSkills = 'HP skills must be slots 1–5.';
  if (!skillTokensValid(slave.mpSkills)) errors.mpSkills = 'MP skills must be slots 1–5.';
  ['hpThreshold', 'mpThreshold'].forEach(key => {
    const n = Number(slave[key]);
    if (!Number.isFinite(n) || n < 0 || n > 100) errors[key] = 'Threshold must be between 0 and 100.';
  });
  if (username && group && String(group.masterPlayer || '').trim().toLowerCase() === username.toLowerCase()) {
    errors.username = 'Slave username must differ from master.';
  }
  if (username && group) {
    const dup = (group.slaves || []).some(other => other.id !== slave.id && String(other.username || '').trim().toLowerCase() === username.toLowerCase());
    if (dup) errors.username = 'Duplicate slave username in this group.';
  }
  return errors;
}

function validateGroupDraft(group) {
  const errors = {};
  if (!String(group.name || '').trim()) errors.name = 'Group name is required.';
  if (!String(group.masterPlayer || '').trim()) errors.masterPlayer = 'Master / follow player is required.';
  if (!String(group.server || '').trim()) errors.server = 'Server is required.';
  const room = Number(group.room);
  if (!Number.isFinite(room) || room <= 0) errors.room = 'Room must be a number greater than 0.';
  if (group.autoRestart) {
    const delay = Number(group.autoRestartDelay);
    if (!Number.isFinite(delay) || delay <= 0) errors.autoRestartDelay = 'Restart delay must be positive.';
    const max = Number(group.autoRestartMax);
    if (!Number.isFinite(max) || max < 0) errors.autoRestartMax = 'Max attempts must be 0 or more.';
  }
  (group.slaves || []).forEach(slave => {
    const slaveErrors = validateSlaveDraft(slave, group);
    Object.keys(slaveErrors).forEach(key => {
      errors['slave:' + slave.id + ':' + key] = (slave.username || 'Slave') + ': ' + slaveErrors[key];
    });
  });
  return errors;
}

function validateLaunch(group, slaveIds) {
  const errors = validateGroupDraft(group);
  const keys = Object.keys(errors);
  if (keys.length) return errors[keys[0]];
  const selected = (group.slaves || []).filter(s => slaveIds.includes(s.id));
  if (!selected.length) return 'Select at least one slave.';
  if (!slaveryScriptAvailable()) return 'Slavery script is missing from installed scripts. Update Scripts to restore bot.slavery.bot_slave.';
  return '';
}

function groupSlaveTabs(group) {
  if (!group) return [];
  return (state.data.tabs || []).filter(t => t.slavery && t.slavery.groupId === group.id);
}

function groupAggregateDot(group) {
  const tabs = groupSlaveTabs(group);
  if (!tabs.length) return 'idle';
  if (tabs.some(t => statusInfo(t.status).cls === 'error' || statusInfo(t.status).cls === 'staff')) return 'error';
  if (tabs.some(t => ['Paused', 'Reconnecting', 'Restarting', 'Starting', 'Logging in', 'Loading character'].includes(t.status))) return 'starting';
  if (tabs.some(t => t.status === 'Running')) return 'running';
  return 'stopped';
}

async function launchSlaves(groupId, slaveIds) {
  const group = (state.data.slaveryGroups || []).find(g => g.id === groupId);
  if (!group) return;
  const error = validateLaunch(group, slaveIds);
  if (error) {
    toast(error, 'error');
    return;
  }
  const maxTabs = Number((state.data.settings || {}).maxTabs) || 4;
  const openTabs = (state.data.tabs || []).length;
  let neededNew = 0;
  slaveIds.forEach(id => { if (!findTabForSlave(groupId, id)) neededNew += 1; });
  if (openTabs + neededNew > maxTabs) {
    const required = openTabs + neededNew;
    if (required > 8) {
      state.modal = { type: 'info', title: 'Too many tabs for Slavery', message: 'Slavery groups support up to 6 slave tabs (8 tabs incl. others). Close some tabs or select fewer slaves.', actionLabel: 'Open Settings', action: 'nav', actionData: 'settings' };
      render();
      return;
    }
    askConfirm({
      title: 'Not enough tab slots',
      message: 'Need ' + neededNew + ' new tab' + (neededNew === 1 ? '' : 's') + '; limit is ' + maxTabs + '. Raise the tab limit to continue?',
      confirmLabel: 'Raise limit',
      danger: false,
      onConfirm: async () => {
        const next = [2, 4, 6, 8].find(v => v >= required) || 8;
        try {
          await api('/api/settings', { method: 'PUT', body: { maxTabs: next } });
          await refreshState();
          toast('Tab limit raised to ' + next, 'success');
          launchSlaves(groupId, slaveIds);
        } catch (err) {
          toast(err.message, 'error');
        }
      }
    });
    return;
  }
  try {
    const res = await api('/api/slavery/groups/' + encodeURIComponent(groupId) + '/start', { method: 'POST', body: { slaveIds } });
    await refreshState();
    const count = (res.started || []).length;
    toast('Started ' + count + ' slave tab' + (count === 1 ? '' : 's'), 'success');
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function pauseAllSlaves(group) {
  const tabs = groupSlaveTabs(group).filter(t => t.status === 'Running' || t.status === 'Starting' || t.status === 'Logging in' || t.status === 'Loading character');
  let count = 0;
  for (const tab of tabs) {
    try {
      await api('/api/tabs/' + encodeURIComponent(tab.id) + '/pause', { method: 'POST' });
      count += 1;
    } catch (err) {}
  }
  await refreshState();
  if (count) toast('Slave tabs paused', 'success');
}

async function resumeAllSlaves(group) {
  const tabs = groupSlaveTabs(group).filter(t => t.status === 'Paused');
  let count = 0;
  for (const tab of tabs) {
    try {
      await api('/api/tabs/' + encodeURIComponent(tab.id) + '/resume', { method: 'POST' });
      count += 1;
    } catch (err) {}
  }
  await refreshState();
  if (count) toast('Slave tabs resumed', 'success');
}

function stopAllSlaves(group) {
  const tabs = groupSlaveTabs(group).filter(t => isRunningStatus(t.status) && t.status !== 'Paused');
  if (!tabs.length) return;
  askConfirm({
    title: 'Stop all slave tabs',
    message: 'Stop all ' + tabs.length + ' active slave tab' + (tabs.length === 1 ? '' : 's') + ' in "' + (group.name || 'Slavery group') + '"? Stopped tabs stay open.',
    confirmLabel: 'Stop All',
    danger: true,
    onConfirm: async () => {
      for (const tab of tabs) {
        try {
          await api('/api/tabs/' + encodeURIComponent(tab.id) + '/stop', { method: 'POST' });
        } catch (err) {}
      }
      await refreshState();
      toast('Slave tabs stopped', 'success');
    }
  });
}

function openGroupEditor(groupId) {
  let group;
  if (groupId) {
    const existing = (state.data.slaveryGroups || []).find(g => g.id === groupId);
    if (!existing) return;
    group = clone(existing);
  } else {
    const settings = state.data.settings || {};
    group = {
      id: '', name: 'My party', masterPlayer: '', server: settings.defaultServer || 'Alteon', room: settings.defaultRoom || 9099,
      targetsPriority: 'Defense Drone,Staff of Inversion', whitelist: ['Treasure Chest', 'Void Aura'],
      lockedZones: LOCKED_ZONE_DEFAULTS.slice(), copyWalk: true, autoZone: 'none', antiMod: true,
      autoRelogin: true, autoRestart: true, autoRestartDelay: 30, autoRestartMax: 3, slaves: []
    };
  }
  if (Array.isArray(group.targetsPriority)) group.targetsPriority = group.targetsPriority.join(', ');
  if (!Array.isArray(group.whitelist)) group.whitelist = String(group.whitelist || '').split(',').map(x => x.trim()).filter(Boolean);
  if (!Array.isArray(group.lockedZones)) group.lockedZones = String(group.lockedZones || '').split(',').map(x => x.trim()).filter(Boolean);
  state.editorGroup = {
    id: group.id || '', draft: group, original: clone(group), dirty: false, errors: {},
    showAdvanced: false, serverLoading: false, serverError: '', serverMessage: ''
  };
  goRoute('group-editor');
}

function openSlaveEditor(groupId, slaveId, context) {
  if (context === 'group' && state.editorGroup) {
    const group = state.editorGroup.draft;
    const idx = slaveId ? (group.slaves || []).findIndex(s => s.id === slaveId) : -1;
    const base = idx >= 0 ? clone(group.slaves[idx]) : { id: 'slv_' + Math.random().toString(36).slice(2, 12), username: '', password: '', charClass: '', skills: '1,2,3,4', taunter: false, hpOperator: '<', hpThreshold: 0, hpSkills: '', mpOperator: '<', mpThreshold: 0, mpSkills: '', overrides: { followPlayer: '', server: '', room: '' } };
    if (!base.overrides) base.overrides = { followPlayer: '', server: '', room: '' };
    state.editorSlave = { groupId: groupId || group.id, slaveIndex: idx, slaveId: base.id, draft: base, original: clone(base), dirty: false, errors: {}, overridesOpen: false, showPassword: false, context: 'group', groupDraft: null };
    goRoute('slave-editor');
    return;
  }
  const group = (state.data.slaveryGroups || []).find(g => g.id === groupId);
  if (!group) return;
  const idx = slaveId ? (group.slaves || []).findIndex(s => s.id === slaveId) : -1;
  const base = idx >= 0 ? clone(group.slaves[idx]) : { id: 'slv_' + Math.random().toString(36).slice(2, 12), username: '', password: '', charClass: '', skills: '1,2,3,4', taunter: false, hpOperator: '<', hpThreshold: 0, hpSkills: '', mpOperator: '<', mpThreshold: 0, mpSkills: '', overrides: { followPlayer: '', server: '', room: '' } };
  if (!base.overrides) base.overrides = { followPlayer: '', server: '', room: '' };
  state.editorSlave = { groupId, slaveIndex: idx, slaveId: base.id, draft: base, original: clone(base), dirty: false, errors: {}, overridesOpen: false, showPassword: false, context: 'standalone' };
  goRoute('slave-editor');
}

function renderSlavery() {
  const groups = state.data.slaveryGroups || [];
  if (!groups.length) {
    const missing = !slaveryScriptAvailable();
    return '<div class="page"><div class="empty-state">' + icon('users', 'xl') + '<h3>No slavery groups yet</h3><p>Create a group to run slave accounts following your master.</p><div class="inline-actions"><button class="btn primary" data-action="group-new">' + icon('plus', 'sm') + 'New group</button>' + (missing ? '<button class="btn secondary" data-action="nav" data-view="scripts">Open Scripts</button>' : '') + '</div></div></div>';
  }
  const group = activeGroup();
  if (!group) return '<div class="page"></div>';
  const selected = selectedSlaveIds(group);
  const tabs = groupSlaveTabs(group);
  const missingScript = !slaveryScriptAvailable();
  const launchError = validateLaunch(group, selected);
  const side = '<aside class="slavery-side"><div class="tabs-side-head"><h2>Groups</h2><button class="btn sm soft" data-action="group-new">' + icon('plus', 'sm') + 'New</button></div><div class="slavery-groups-scroll">' + groups.map(g => '<button class="slavery-group-chip ' + (g.id === group.id ? 'active' : '') + '" data-action="group-select" data-id="' + esc(g.id) + '"><span class="status-dot ' + groupAggregateDot(g) + '"></span><span class="truncate">' + esc(g.name || 'Slavery group') + '</span><span class="badge muted">' + (g.slaves || []).length + '</span></button>').join('') + '</div><p class="helper d-none-mobile">' + groups.length + ' saved group' + (groups.length === 1 ? '' : 's') + '</p></aside>';
  const activeTabs = tabs.filter(t => isRunningStatus(t.status));
  const pausedTabs = tabs.filter(t => t.status === 'Paused');
  const runningTabs = tabs.filter(t => ['Running', 'Starting', 'Logging in', 'Loading character'].includes(t.status));
  const masterProfile = (state.data.profiles || []).find(p => String(p.username || '').trim().toLowerCase() === String(group.masterPlayer || '').trim().toLowerCase());
  const masterOpen = masterProfile ? (state.data.tabs || []).some(t => t.profileId === masterProfile.id) : false;
  const masterName = masterProfile ? (masterProfile.name || masterProfile.username) : '';
  const tauntSlaves = (group.slaves || []).filter(s => s.taunter);
  let activeTaunter = '';
  tabs.forEach(t => { if (t.slavery && t.slavery.activeTaunter) activeTaunter = t.slavery.activeTaunter; });
  const tauntErrors = tabs.filter(t => t.slavery && t.slavery.tauntError);
  const counts = {};
  tabs.forEach(t => { const info = statusInfo(t.status); const key = info.cls === 'staff' ? 'Staff detected' : (t.status === 'Reconnecting' || t.status === 'Restarting' ? 'Reconnecting' : (t.status === 'Starting' || t.status === 'Logging in' || t.status === 'Loading character' ? 'Starting' : t.status)); counts[key] = (counts[key] || 0) + 1; });
  const countHtml = Object.keys(counts).length ? Object.keys(counts).map(k => '<span class="mini-dot"><span class="status-dot ' + statusInfo(k).dot + '"></span>' + esc(k) + ' ' + counts[k] + '</span>').join('') : '<span class="mini-dot"><span class="status-dot idle"></span>Not running</span>';
  const tauntHtml = tauntSlaves.length ? '<div class="card flat" style="padding:10px 12px"><div class="row between gap-sm wrap"><span style="font-size:12px;font-weight:600">' + icon('zap', 'sm') + ' Taunt rotation · ' + tauntSlaves.length + ' enrolled · ' + (activeTaunter ? 'Active: ' + esc(activeTaunter) : (tabs.length ? 'waiting for slave tabs' : 'waiting for slave tabs')) + '</span>' + (tauntErrors.length ? tauntErrors.map(t => '<span class="badge warn">No Scroll of Enrage: ' + esc(t.username) + '</span>').join('') : '') + '</div><p class="helper" style="margin-top:4px">Only the active taunter casts Scroll of Enrage (slot 5); skips while Elegy of Madness or Seed Planted is active.</p></div>' : '';
  const selectedAll = (group.slaves || []).length > 0 && selected.length === (group.slaves || []).length;
  const warnings = [];
  if (missingScript) warnings.push('<div class="banner error">' + icon('alert', 'sm') + '<div class="grow">Slavery script is missing from installed scripts. Update Scripts to restore <span class="mono">bot.slavery.bot_slave</span>.</div><button class="btn sm soft" data-action="scripts-update">Update Scripts</button></div>');
  if (launchError && !missingScript) warnings.push('<div class="banner warn">' + icon('alert', 'sm') + '<div class="grow">' + esc(launchError) + '</div><button class="btn sm ghost" data-action="group-edit" data-id="' + esc(group.id) + '">Edit group</button></div>');
  const overview = '<div class="card card-stack">' +
    '<div class="row between top"><div class="stack"><h2 class="card-title">' + esc(group.name || 'Slavery group') + '</h2><span class="helper">Master @' + esc(group.masterPlayer || '—') + ' · Server ' + esc(group.server || '—') + ' · Room ' + esc(group.room || '—') + ' · ' + (group.slaves || []).length + ' slaves</span></div><button class="icon-btn" data-action="group-menu">' + icon('more') + '</button></div>' +
    (masterProfile ? '<div class="row gap-xs wrap"><span class="badge secondary">Master profile: ' + esc(masterName) + '</span><span class="badge ' + (masterOpen ? 'primary' : 'muted') + '">' + (masterOpen ? 'tab open' : 'not open') + '</span></div>' : '') +
    (!masterOpen && group.masterPlayer ? '<div class="banner warn">' + icon('info', 'sm') + '<span>Master @' + esc(group.masterPlayer) + ' has no open local tab. Start it from Tabs before or after starting slaves.</span></div>' : '') +
    '<div class="mini-dot-row">' + countHtml + '</div>' + tauntHtml + warnings.join('') +
    '<div class="divider"></div>' +
    '<div class="row between wrap gap-sm"><div class="row gap-sm"><span class="badge primary">' + selected.length + ' selected</span><button class="text-link" data-action="select-all-slaves">' + (selectedAll ? 'Select all' : 'Select all') + '</button><button class="text-link" data-action="clear-slaves">Clear</button></div><span class="helper">' + (launchError && selected.length ? esc(launchError) : (selected.length ? 'Ready to launch' : 'Select at least one slave')) + '</span></div>' +
    '<div class="action-row"><button class="btn primary" data-action="start-selected" ' + (launchError ? 'disabled' : '') + '>' + icon('play', 'sm') + 'Start selected (' + selected.length + ')</button>' +
    (runningTabs.length ? '<button class="btn secondary" data-action="pause-all">' + icon('pause', 'sm') + 'Pause all</button>' : '') +
    (pausedTabs.length ? '<button class="btn secondary" data-action="resume-all">' + icon('play', 'sm') + 'Resume all</button>' : '') +
    (activeTabs.length ? '<button class="btn danger" data-action="stop-all-slaves">' + icon('stop', 'sm') + 'Stop all</button>' : '') +
    (tabs.length ? '<button class="btn secondary" data-action="open-first-slave-tab">' + icon('external', 'sm') + 'Open first slave tab</button>' : '') +
    '</div></div>';
  const slaveCards = (group.slaves || []).map(slave => renderSlaveCard(group, slave, selected, missingScript)).join('');
  const addRow = '<button class="btn secondary block" data-action="add-slave">' + icon('plus', 'sm') + 'Add slave</button>';
  const emptySlaves = (group.slaves || []).length ? '' : '<div class="empty-state"><span class="icon">' + icon('user') + '</span><h3>No slaves in this group yet.</h3><p>Add at least one slave to run this group.</p><button class="btn primary" data-action="add-slave">' + icon('plus', 'sm') + 'Add slave</button></div>';
  const main = '<main class="slavery-main">' + overview + '<div class="row between gap-sm wrap"><div class="section-title">Slaves <span class="meta">' + (group.slaves || []).length + ' configured</span></div><button class="btn sm secondary" data-action="add-slave">' + icon('plus', 'sm') + 'Add slave</button></div>' + emptySlaves + '<div class="list-stack">' + slaveCards + '</div>' + (emptySlaves ? '' : addRow) + '</main>';
  return '<div class="slavery-layout">' + side + main + '</div>';
}

function renderSlaveCard(group, slave, selected, missingScript) {
  const tab = findTabForSlave(group.id, slave.id);
  const checked = selected.includes(slave.id);
  const res = resolvedSlave(group, slave);
  const override = hasSlaveOverride(group, slave);
  const info = tab ? statusInfo(tab.status) : null;
  const disabledStart = missingScript || Boolean(validateSlaveDraft(slave, group)) && Object.keys(validateSlaveDraft(slave, group)).length > 0;
  let actions = '';
  if (tab) {
    if (tab.status === 'Paused') actions += '<button class="btn sm primary" data-action="slave-tab-op" data-op="resume" data-tab="' + esc(tab.id) + '">' + icon('play', 'sm') + 'Resume</button>';
    else if (tab.status === 'Running' || tab.status === 'Starting' || tab.status === 'Logging in' || tab.status === 'Loading character' || tab.status === 'Reconnecting' || tab.status === 'Restarting') actions += '<button class="btn sm danger" data-action="slave-tab-op" data-op="stop" data-tab="' + esc(tab.id) + '">' + icon('stop', 'sm') + 'Stop</button>';
    else actions += '<button class="btn sm primary" data-action="slave-tab-op" data-op="start" data-tab="' + esc(tab.id) + '" ' + (disabledStart ? 'disabled' : '') + '>' + icon('play', 'sm') + 'Start</button>';
    if (tab.status === 'Running') actions += '<button class="btn sm secondary" data-action="slave-tab-op" data-op="pause" data-tab="' + esc(tab.id) + '">' + icon('pause', 'sm') + 'Pause</button>';
    actions += '<button class="btn sm secondary" data-action="open-tab" data-id="' + esc(tab.id) + '">' + icon('external', 'sm') + 'Open tab</button>';
  } else {
    actions += '<button class="btn sm primary" data-action="start-slave" data-slave="' + esc(slave.id) + '" ' + (disabledStart ? 'disabled' : '') + '>' + icon('play', 'sm') + 'Start</button>';
    actions += '<button class="btn sm secondary" data-action="slave-edit" data-slave="' + esc(slave.id) + '">' + icon('edit', 'sm') + 'Edit</button>';
  }
  actions += '<button class="icon-btn sm" data-action="slave-menu" data-slave="' + esc(slave.id) + '">' + icon('more', 'sm') + '</button>';
  const badges = [];
  if (slave.taunter) badges.push('<span class="badge warn">' + icon('zap', 'sm') + 'Taunter</span>');
  if (override) badges.push('<span class="badge secondary">Override</span>');
  if (tab && info) badges.push('<span class="status-pill ' + info.cls + '"><span class="status-dot ' + info.dot + '"></span>' + esc(info.label) + '</span>');
  const followExtra = override && slave.overrides && slave.overrides.followPlayer ? ' · follow ' + slave.overrides.followPlayer : '';
  const cardCls = 'slave-card ' + (tab && tab.status === 'Paused' ? 'paused ' : '') + (checked ? 'selected' : '');
  return '<div class="' + cardCls + '">' +
    '<div class="slave-head"><button class="check-box ' + (checked ? 'checked' : '') + '" data-action="slave-select-toggle" data-slave="' + esc(slave.id) + '" aria-label="Select slave">' + icon('check', 'sm') + '</button><span class="avatar sm">' + esc(initials(slave.username || 'S')) + '</span><div class="stack grow"><div class="row gap-xs wrap"><strong class="truncate">' + esc(slave.username || 'Unnamed slave') + '</strong>' + badges.join('') + '</div><span class="helper truncate">@' + esc(res.server || '—') + ' · Class: ' + esc(slave.charClass || '—') + followExtra + '</span><span class="helper truncate">Skills ' + esc(slave.skills || '1,2,3,4') + ' · ' + esc(thresholdSummary(slave)) + '</span></div></div>' +
    '<div class="slave-actions">' + actions + '</div>' +
    '</div>';
}

function groupSelectHtml(field, value, onChangeAction) {
  return '<select class="select" data-focus="' + field + '" data-model="' + field + '" data-rerender="true">' + AUTO_ZONE_OPTIONS.map(opt => '<option value="' + opt[0] + '"' + (String(value) === opt[0] ? ' selected' : '') + '>' + esc(opt[1]) + '</option>').join('') + '</select>';
}

function renderChipInput(path, items, placeholder) {
  const list = Array.isArray(items) ? items : [];
  const tokens = list.map((item, idx) => '<span class="chip-token">' + esc(item) + '<button data-action="chip-remove" data-path="' + esc(path) + '" data-index="' + idx + '">' + icon('x', 'sm') + '</button></span>').join('');
  return '<div class="chip-input"><span data-chip-list="' + esc(path) + '" style="display:contents">' + tokens + '</span><input data-chip-input="' + esc(path) + '" data-focus="chip-' + esc(path) + '" value="' + esc(state.chipDrafts[path] || '') + '" placeholder="' + esc(placeholder || 'Add item and press Enter') + '"></div>';
}

function renderGroupEditor() {
  const editor = state.editorGroup;
  if (!editor) return '';
  const g = editor.draft;
  const errors = editor.errors;
  const fieldError = key => errors[key] ? '<span class="field-error">' + esc(errors[key]) + '</span>' : '';
  const slaveRows = (g.slaves || []).map((slave, idx) => {
    const res = resolvedSlave(g, slave);
    const override = hasSlaveOverride(g, slave);
    const errKeys = Object.keys(errors).filter(k => k.indexOf('slave:' + slave.id + ':') === 0);
    return '<div class="slave-card"><div class="row top gap-sm"><span class="avatar sm">' + esc(String(idx + 1)) + '</span><div class="stack grow"><div class="row gap-xs wrap"><strong>' + esc(slave.username || 'Unnamed slave') + '</strong>' + (slave.taunter ? '<span class="badge warn">Taunter</span>' : '') + (override ? '<span class="badge secondary">Override</span>' : '') + '</div><span class="helper truncate">@' + esc(res.server || '—') + ' · ' + esc(slave.charClass || 'No class') + (override ? ' · follow ' + esc(res.followPlayer || '—') : '') + '</span><span class="helper truncate">Skills ' + esc(slave.skills || '1,2,3,4') + ' · ' + esc(thresholdSummary(slave)) + '</span>' + (errKeys.length ? '<span class="field-error">' + esc(errors[errKeys[0]]) + '</span>' : '') + '</div></div><div class="inline-actions"><button class="btn sm secondary" data-action="group-slave-edit" data-slave="' + esc(slave.id) + '">Edit</button><button class="btn sm ghost" data-action="group-slave-up" data-index="' + idx + '" ' + (idx === 0 ? 'disabled' : '') + '>' + icon('arrowLeft', 'sm') + '</button><button class="btn sm ghost" data-action="group-slave-down" data-index="' + idx + '" ' + (idx === (g.slaves || []).length - 1 ? 'disabled' : '') + '>' + icon('chevronRight', 'sm') + '</button><button class="btn sm danger" data-action="group-slave-remove" data-index="' + idx + '">' + icon('trash', 'sm') + '</button></div></div>';
  }).join('');
  const body = '<div class="editor-grid">' +
    '<div class="stack" style="gap:18px">' +
    '<section class="form-section"><h2>Group &amp; master</h2><div class="card card-stack">' +
    '<div class="field"><label>Group name</label><input class="input" id="group-name" data-focus="group-name" data-model="editorGroup.draft.name" data-rerender="true" value="' + esc(g.name) + '" placeholder="My party">' + fieldError('name') + '</div>' +
    '<div class="field"><label>Master / follow player</label><input class="input" id="group-master" data-focus="group-master" data-model="editorGroup.draft.masterPlayer" data-rerender="true" value="' + esc(g.masterPlayer) + '" placeholder="Master AQW username" autocapitalize="off"><span class="helper">Slaves follow this character and copy its movement. Start the master account from Tabs.</span>' + fieldError('masterPlayer') + '</div>' +
    '<div class="field-row"><div class="field"><label>Server</label><div class="select-row"><input class="input" id="group-server" list="server-list" data-focus="group-server" data-model="editorGroup.draft.server" data-rerender="true" value="' + esc(g.server) + '" placeholder="Alteon"><button class="btn icon-only secondary" data-action="fetch-servers" data-context="group" title="Fetch servers" ' + (editor.serverLoading ? 'disabled' : '') + '>' + (editor.serverLoading ? '<span class="spinner"></span>' : icon('refresh')) + '</button></div>' + fieldError('server') + (editor.serverError ? '<span class="field-error">' + esc(editor.serverError) + '</span>' : '') + (editor.serverMessage ? '<span class="helper">' + esc(editor.serverMessage) + '</span>' : '') + '</div>' +
    '<div class="field"><label>Room number</label><input class="input" id="group-room" type="number" min="1" data-focus="group-room" data-model="editorGroup.draft.room" data-type="number" data-rerender="true" value="' + esc(g.room) + '">' + fieldError('room') + '<span class="helper">Private room used to check locked zones.</span></div></div>' +
    '<div class="field"><label>Target priority</label>' + renderChipListEditor('editorGroup.draft.targetsPriority', commaListToArray(g.targetsPriority), 'Add monster name') + '<span class="helper">Monster names in priority order; the first matching target is preferred.</span></div>' +
    '<div class="field"><label>Drop whitelist</label>' + renderChipInput('editorGroup.draft.whitelist', g.whitelist, 'Add item name and press Enter') + '<span class="helper">Items slaves may pick up; added to engine drop whitelist.</span></div>' +
    '<div class="field"><label>Locked zones</label>' + renderChipInput('editorGroup.draft.lockedZones', g.lockedZones, 'Add map name and press Enter') + '<div class="row between"><span class="helper">Maps checked at the group room number when the master is locked away.</span><button class="text-link" data-action="restore-locked-zones">Restore defaults</button></div></div>' +
    '</div></section>' +
    '<section class="form-section"><h2>Movement &amp; combat</h2><div class="card card-stack">' +
    '<div class="toggle-row"><div class="toggle-copy"><strong>Copy master movement</strong><span>Slaves copy the master\'s cell/pad/walk position updates.</span></div><button class="switch ' + (g.copyWalk ? 'on' : '') + '" data-action="toggle-group-field" data-field="copyWalk"></button></div>' +
    '<div class="field"><label>Auto-zone routing</label>' + groupSelectHtml('editorGroup.draft.autoZone', g.autoZone) + '<span class="helper">Automates zone A/B transitions for the selected boss when the room sends a zoneSet event.</span></div>' +
    '<div class="toggle-row"><div class="toggle-copy"><strong>Auto-relogin</strong><span>Reconnect automatically if a slave loses connection.</span></div><button class="switch ' + (g.autoRelogin ? 'on' : '') + '" data-action="toggle-group-field" data-field="autoRelogin"></button></div>' +
    '<div class="toggle-row"><div class="toggle-copy"><strong>Auto-restart</strong><span>Restart stopped or ended slave tabs automatically.</span></div><button class="switch ' + (g.autoRestart ? 'on' : '') + '" data-action="toggle-group-field" data-field="autoRestart"></button></div>' +
    (g.autoRestart ? '<div class="field-row"><div class="field"><label>Restart delay (seconds)</label><input class="input" id="group-delay" type="number" min="1" data-focus="group-delay" data-model="editorGroup.draft.autoRestartDelay" data-type="number" data-rerender="true" value="' + esc(g.autoRestartDelay) + '">' + fieldError('autoRestartDelay') + '</div><div class="field"><label>Max attempts</label><input class="input" id="group-max" type="number" min="0" data-focus="group-max" data-model="editorGroup.draft.autoRestartMax" data-type="number" data-rerender="true" value="' + esc(g.autoRestartMax) + '"><span class="helper">0 = unlimited</span>' + fieldError('autoRestartMax') + '</div></div>' : '') +
    '<div class="toggle-row"><div class="toggle-copy"><strong>Anti-mod</strong><span>Stop immediately if a staff member is detected.</span></div><button class="switch ' + (g.antiMod ? 'on' : '') + '" data-action="toggle-group-field" data-field="antiMod"></button></div>' +
    '</div></section></div>' +
    '<div class="stack" style="gap:18px">' +
    '<section class="form-section"><h2>Slaves</h2><div class="card card-stack">' + ((g.slaves || []).length ? '<div class="group-editor-slaves">' + slaveRows + '</div>' : '<div class="empty-state" style="padding:22px 14px">' + icon('user') + '<h3>No slaves yet</h3><p>Add at least one slave to run this group.</p></div>') + '<button class="btn secondary block" data-action="group-add-slave">' + icon('plus', 'sm') + 'Add slave</button></div></section>' +
    ((state.data.slaveryGroups || []).some(x => x.id === editor.id) ? '<div class="banner">' + icon('info', 'sm') + '<span>Changes apply to new slave tabs or after Restart. Running tabs keep their current settings.</span></div>' : '') +
    '</div></div>';
  return renderSubpage('Group editor', editor.id ? (g.name || 'Edit group') : 'New slavery group', body,
    '<button class="btn ghost" data-action="group-cancel">Cancel</button><button class="btn primary" data-action="group-save">' + icon('save', 'sm') + 'Save group</button>');
}

function commaListToArray(value) {
  if (Array.isArray(value)) return value;
  return String(value || '').split(',').map(x => x.trim()).filter(Boolean);
}

function renderChipListEditor(path, items, placeholder) {
  const tokens = (items || []).map((item, idx) => '<span class="chip-token">' + esc(item) + '<button data-action="chip-remove-list" data-path="' + esc(path) + '" data-index="' + idx + '">' + icon('x', 'sm') + '</button></span>').join('');
  return '<div class="chip-input" data-list-editor="' + esc(path) + '">' + tokens + '<input data-list-input="' + esc(path) + '" data-focus="list-' + esc(path) + '" value="' + esc(state.chipDrafts[path] || '') + '" placeholder="' + esc(placeholder || 'Add and press Enter') + '"></div>';
}

function renderSubpage(title, subtitle, body, footer) {
  return '<div class="subpage"><header class="subpage-header"><button class="icon-btn" data-action="route-back">' + icon('arrowLeft') + '</button><div class="head-title"><h1>' + esc(title) + '</h1>' + (subtitle ? '<div class="subtitle">' + esc(subtitle) + '</div>' : '') + '</div></header><div class="subpage-body" data-scroll-key="subpage-body">' + body + '</div>' + (footer ? '<footer class="subpage-footer">' + footer + '</footer>' : '') + '</div>';
}

function renderSlaveEditor() {
  const editor = state.editorSlave;
  if (!editor) return '';
  const s = editor.draft;
  const errors = editor.errors;
  const group = editor.context === 'group' && state.editorGroup ? state.editorGroup.draft : (state.data.slaveryGroups || []).find(g => g.id === editor.groupId);
  const res = group ? resolvedSlave(group, s) : { followPlayer: s.overrides && s.overrides.followPlayer || '', server: s.overrides && s.overrides.server || '', room: s.overrides && s.overrides.room || '', class: s.charClass || '' };
  const fieldError = key => errors[key] ? '<span class="field-error">' + esc(errors[key]) + '</span>' : '';
  const skillsPreview = normalizeSkillsText(s.skills) + (s.taunter && normalizeSkillsText(s.skills).split(',').indexOf('5') < 0 ? ',5' : '');
  const progress = 45;
  const body = '<div class="editor-grid">' +
    '<div class="stack" style="gap:18px">' +
    '<section class="form-section"><h2>Account &amp; class</h2><div class="card card-stack">' +
    '<div class="field"><label>Use saved profile</label><select class="select" id="slave-profile-pick" data-focus="slave-profile-pick" data-slave-profile-pick="true"><option value="">Choose from saved profiles (optional)</option>' + (state.data.profiles || []).map(p => '<option value="' + esc(p.id) + '">' + esc((p.name || p.username) + ' (@' + p.username + ')') + '</option>').join('') + '</select><span class="helper">Pick a saved profile to fill username, password, and farm class, or type them manually below.</span></div>' +
    '<div class="field"><label>Username</label><input class="input" id="slave-username" data-focus="slave-username" data-model="editorSlave.draft.username" data-rerender="true" value="' + esc(s.username) + '" placeholder="Slave AQW username" autocapitalize="off">' + fieldError('username') + '<span class="helper">AQW account for this slave.</span></div>' +
    '<div class="field"><label>Password</label><div class="input-wrap"><input class="input" id="slave-password" type="' + (editor.showPassword ? 'text' : 'password') + '" data-focus="slave-password" data-model="editorSlave.draft.password" data-rerender="true" value="' + esc(s.password) + '" placeholder="Password" autocomplete="off"><button class="icon-btn input-action" data-action="slave-toggle-password">' + icon(editor.showPassword ? 'eyeOff' : 'eye', 'sm') + '</button></div>' + fieldError('password') + '<span class="helper">Stored locally on this device; never logged.</span></div>' +
    '<div class="field"><label>Farm class</label><input class="input" id="slave-class" list="class-list" data-focus="slave-class" data-model="editorSlave.draft.charClass" data-rerender="true" value="' + esc(s.charClass) + '" placeholder="e.g. Legion Revenant">' + fieldError('charClass') + '<span class="helper">Class equipped when the slave starts.</span></div>' +
    '</div></section>' +
    '<section class="form-section"><h2>Skills &amp; thresholds</h2><div class="card card-stack">' +
    '<div class="field"><label>Skills rotation</label>' + renderChipListEditor('editorSlave.draft.skills', commaListToArray(s.skills), '1,2,3,4') + fieldError('skills') + '<span class="helper">Comma-separated slots 1–5 cast in order. Slot 0 auto-attack is automatic. Slot 5 = Scroll of Enrage when Taunter is ON.</span></div>' +
    '<div class="toggle-row"><div class="toggle-copy"><strong>Taunter (Scroll of Enrage)</strong><span>Joins the shared taunt rotation for this group. Requires Scroll of Enrage in inventory; auto-equips it and adds slot 5.</span></div><button class="switch ' + (s.taunter ? 'on' : '') + '" data-action="toggle-slave-field" data-field="taunter"></button></div>' +
    '<div class="divider"></div><div class="field-label">HP rule</div><div class="field-row"><div class="field"><label>Operator</label><select class="select" data-focus="hp-op" data-model="editorSlave.draft.hpOperator" data-rerender="true"><option value="<"' + (s.hpOperator === '<' ? ' selected' : '') + '>&lt; below</option><option value=">"' + (s.hpOperator === '>' ? ' selected' : '') + '>&gt; above</option></select></div><div class="field"><label>Threshold %</label><input class="input" id="hp-threshold" type="number" min="0" max="100" data-focus="hp-threshold" data-model="editorSlave.draft.hpThreshold" data-type="number" data-rerender="true" value="' + esc(s.hpThreshold) + '">' + fieldError('hpThreshold') + '</div></div><div class="field"><label>Skills</label><input class="input" id="hp-skills" data-focus="hp-skills" data-model="editorSlave.draft.hpSkills" data-rerender="true" value="' + esc(s.hpSkills) + '" placeholder="e.g. 2,3">' + fieldError('hpSkills') + '<span class="helper">Optional skills when HP condition matches; 0 disables rule.</span></div>' +
    '<div class="divider"></div><div class="field-label">MP rule</div><div class="field-row"><div class="field"><label>Operator</label><select class="select" data-focus="mp-op" data-model="editorSlave.draft.mpOperator" data-rerender="true"><option value="<"' + (s.mpOperator === '<' ? ' selected' : '') + '>&lt; below</option><option value=">"' + (s.mpOperator === '>' ? ' selected' : '') + '>&gt; above</option></select></div><div class="field"><label>Threshold %</label><input class="input" id="mp-threshold" type="number" min="0" max="100" data-focus="mp-threshold" data-model="editorSlave.draft.mpThreshold" data-type="number" data-rerender="true" value="' + esc(s.mpThreshold) + '">' + fieldError('mpThreshold') + '</div></div><div class="field"><label>Skills</label><input class="input" id="mp-skills" data-focus="mp-skills" data-model="editorSlave.draft.mpSkills" data-rerender="true" value="' + esc(s.mpSkills) + '" placeholder="e.g. 4">' + fieldError('mpSkills') + '<span class="helper">Optional skills when MP condition matches; 0 disables rule.</span></div>' +
    '</div></section></div>' +
    '<div class="stack" style="gap:18px">' +
    '<section class="form-section"><h2>Resolved preview</h2><div class="card card-stack primary-wash"><div class="row gap-sm wrap"><span class="badge primary">Preview</span><span class="badge muted">' + (s.taunter ? 'Taunter' : 'Follower') + '</span></div><p class="helper pre-wrap">Resolves to: follow ' + esc(res.followPlayer || '—') + ' @ ' + esc(res.server || '—') + ' · room ' + esc(res.room || '—') + ' · class ' + esc(s.charClass || '—') + ' · rotation ' + esc(skillsPreview) + ' · taunt ' + (s.taunter ? 'on' : 'off') + '</p><div class="progress-track"><div class="progress-fill" style="width:' + progress + '%"></div></div></div></section>' +
    '<section class="form-section"><button class="btn ghost block" data-action="slave-toggle-overrides" style="justify-content:space-between">' + icon('sliders', 'sm') + '<span class="grow" style="text-align:left">Overrides (optional)</span>' + icon(editor.overridesOpen ? 'chevronDown' : 'chevronRight', 'sm') + '</button>' +
    (editor.overridesOpen ? '<div class="card card-stack"><div class="field"><label>Follow player override</label><input class="input" id="slave-follow" data-focus="slave-follow" data-model="editorSlave.draft.overrides.followPlayer" data-rerender="true" value="' + esc((s.overrides || {}).followPlayer || '') + '" placeholder="Empty = group master"></div><div class="field"><label>Server override</label><input class="input" id="slave-server-override" list="server-list" data-focus="slave-server-override" data-model="editorSlave.draft.overrides.server" data-rerender="true" value="' + esc((s.overrides || {}).server || '') + '" placeholder="Empty = group server"></div><div class="field"><label>Room override</label><input class="input" id="slave-room-override" type="number" min="1" data-focus="slave-room-override" data-model="editorSlave.draft.overrides.room" data-rerender="true" value="' + esc((s.overrides || {}).room || '') + '" placeholder="Empty = group room"></div><span class="helper">Leave blank to use group values. Overrides apply only to this slave.</span></div>' : '') +
    '</section>' +
    (editor.context === 'standalone' && editor.slaveIndex >= 0 ? '<button class="btn danger block" data-action="slave-delete">' + icon('trash', 'sm') + 'Delete slave</button>' : '') +
    (editor.context === 'group' ? '' : '<div class="banner">' + icon('info', 'sm') + '<span>Changes apply to new slave tabs or after Restart. Running tabs keep their current settings.</span></div>') +
    '</div></div>';
  const title = editor.slaveIndex >= 0 ? 'Edit slave' : 'Add slave';
  const subtitle = group ? (group.name || 'Slavery group') : '';
  return renderSubpage(title, subtitle, body,
    '<button class="btn ghost" data-action="slave-cancel">Cancel</button><button class="btn primary" data-action="slave-save">' + icon('save', 'sm') + 'Save slave</button>');
}

function defaultProfileDraft() {
  const settings = state.data.settings || {};
  const now = Date.now();
  return {
    id: '', name: '', username: '', password: '', server: settings.defaultServer || 'Alteon', room: settings.defaultRoom || 9099,
    script: '', farmClass: settings.defaultFarmClass || '', soloClass: settings.defaultSoloClass || '', whitelist: [],
    autoRelogin: true, autoRestart: true, autoRestartDelay: 30, autoRestartMax: 3, restartOnAfk: true, antiMod: true,
    muteSpam: true, showChat: true, showDebug: false, showLog: true, followPlayer: '', slaves: [],
    respawnCell: '', respawnPad: '', cmdDelay: 1000, scriptConfig: '{}', createdAt: now, updatedAt: now
  };
}

function openProfileEditor(profileId, options) {
  const opts = options || {};
  let draft;
  let id = '';
  if (profileId) {
    const existing = (state.data.profiles || []).find(p => p.id === profileId);
    if (!existing) return;
    draft = clone(existing);
    id = existing.id;
  } else {
    draft = defaultProfileDraft();
  }
  if (!Array.isArray(draft.whitelist)) draft.whitelist = [];
  if (!Array.isArray(draft.slaves)) draft.slaves = [];
  if (draft.scriptConfig == null) draft.scriptConfig = '{}';
  if (typeof draft.scriptConfig !== 'string') draft.scriptConfig = JSON.stringify(draft.scriptConfig, null, 2);
  state.editorProfile = {
    id, draft, original: clone(draft), dirty: false, errors: {}, showPassword: false, showAdvanced: false,
    serversLoading: false, serversError: '', serversMessage: '', returnRoute: opts.returnRoute || state.nav,
    returnParams: opts.returnParams || {}, fromTabId: opts.fromTabId || ''
  };
  state.route = { name: 'profile-editor', params: {} };
  state.menu = null;
  render();
}

function profileFieldError(key) {
  const editor = state.editorProfile;
  return editor && editor.errors[key] ? '<span class="field-error">' + esc(editor.errors[key]) + '</span>' : '';
}

function renderProfileEditor() {
  const editor = state.editorProfile;
  if (!editor) return '';
  const p = editor.draft;
  const scriptEntry = scriptById(p.script);
  const sw = (field, title, desc) => '<div class="toggle-row"><div class="toggle-copy"><strong>' + title + '</strong><span>' + desc + '</span></div><button class="switch ' + (p[field] ? 'on' : '') + '" data-action="toggle-profile-field" data-field="' + field + '"></button></div>';
  const scriptLine = '<div class="script-line"><span class="icon-box primary">' + icon(p.script ? 'file' : 'filePlus') + '</span><div class="stack grow"><div class="row gap-sm wrap">' + (p.script ? '<span style="font-weight:600">' + esc(scriptEntry ? scriptEntry.name : scriptDisplayName(p.script)) + '</span>' : '<span class="muted">No script selected</span>') + (scriptEntry ? '<span class="badge muted">' + esc(scriptEntry.category || 'Script') + '</span>' : '') + (scriptEntry && scriptEntry.launcher ? '<span class="badge warn">Launcher</span>' : '') + '</div><span class="script-path">' + esc(p.script || 'Choose from installed scripts') + '</span></div><button class="btn sm secondary" data-action="profile-choose-script">' + (p.script ? 'Change' : 'Choose') + '</button></div>';
  const body = '<div class="editor-grid">' +
    '<div class="stack" style="gap:18px">' +
    '<section class="form-section"><h2>Profile</h2><div class="card card-stack">' +
    '<div class="field"><label>Profile name</label><input class="input" id="profile-name" data-focus="profile-name" data-model="editorProfile.draft.name" data-rerender="true" value="' + esc(p.name) + '" placeholder="Display name"><span class="helper">Defaults to username if left blank.</span>' + profileFieldError('name') + '</div>' +
    '<div class="field"><label>Username</label><input class="input" id="profile-username" data-focus="profile-username" data-model="editorProfile.draft.username" data-rerender="true" value="' + esc(p.username) + '" placeholder="AQW username" autocapitalize="off" autocomplete="off">' + profileFieldError('username') + '</div>' +
    '<div class="field"><label>Password</label><div class="input-wrap"><input class="input" id="profile-password" type="' + (editor.showPassword ? 'text' : 'password') + '" data-focus="profile-password" data-model="editorProfile.draft.password" data-rerender="true" value="' + esc(p.password) + '" placeholder="Password" autocomplete="off"><button class="icon-btn input-action" data-action="profile-toggle-password" title="Show password">' + icon(editor.showPassword ? 'eyeOff' : 'eye', 'sm') + '</button></div>' + profileFieldError('password') + '<span class="helper">Stored locally on this device; never logged.</span></div>' +
    '<div class="field-row"><div class="field"><label>Server</label><div class="select-row"><input class="input" id="profile-server" list="server-list" data-focus="profile-server" data-model="editorProfile.draft.server" data-rerender="true" value="' + esc(p.server) + '" placeholder="Alteon"><button class="btn icon-only secondary" data-action="profile-fetch-servers" title="Fetch servers" ' + (editor.serversLoading ? 'disabled' : '') + '>' + (editor.serversLoading ? '<span class="spinner"></span>' : icon('refresh')) + '</button></div>' + profileFieldError('server') + (editor.serversError ? '<span class="field-error">' + esc(editor.serversError) + '</span>' : '') + (editor.serversMessage ? '<span class="helper">' + esc(editor.serversMessage) + '</span>' : '') + '<span class="helper">Fetch servers uses the credentials above.</span></div>' +
    '<div class="field"><label>Room number</label><input class="input" id="profile-room" type="number" min="1" data-focus="profile-room" data-model="editorProfile.draft.room" data-type="number" data-rerender="true" value="' + esc(p.room) + '">' + profileFieldError('room') + '<span class="helper">Private room used to verify solo bosses.</span></div></div>' +
    '<div class="field"><label>Script</label>' + scriptLine + profileFieldError('script') + '</div>' +
    '</div></section>' +
    '<section class="form-section"><h2>Classes &amp; drops</h2><div class="card card-stack">' +
    '<div class="field-row"><div class="field"><label>Farm class</label><input class="input" id="profile-farm-class" list="class-list" data-focus="profile-farm-class" data-model="editorProfile.draft.farmClass" data-rerender="true" value="' + esc(p.farmClass) + '" placeholder="e.g. Legion Revenant"><span class="helper">Used for farming and party fights.</span></div>' +
    '<div class="field"><label>Solo class</label><input class="input" id="profile-solo-class" list="class-list" data-focus="profile-solo-class" data-model="editorProfile.draft.soloClass" data-rerender="true" value="' + esc(p.soloClass) + '" placeholder="e.g. Void HighLord"><span class="helper">Used when fighting alone.</span></div></div>' +
    '<div class="field"><label>Drop whitelist</label>' + renderChipInput('editorProfile.draft.whitelist', p.whitelist, 'Add item name and press Enter') + '<span class="helper">Items this character may pick up. Empty = accept all.</span></div>' +
    '</div></section>' +
    '<section class="form-section"><h2>Behaviour</h2><div class="card card-stack">' +
    sw('autoRelogin', 'Auto-relogin', 'Reconnect automatically when the connection drops.') +
    sw('autoRestart', 'Auto-restart', 'Restart the script automatically after it stops or errors.') +
    (p.autoRestart ? '<div class="field-row"><div class="field"><label>Restart delay (seconds)</label><input class="input" id="profile-restart-delay" type="number" min="1" data-focus="profile-restart-delay" data-model="editorProfile.draft.autoRestartDelay" data-type="number" data-rerender="true" value="' + esc(p.autoRestartDelay) + '">' + profileFieldError('autoRestartDelay') + '</div><div class="field"><label>Max attempts</label><input class="input" id="profile-restart-max" type="number" min="0" data-focus="profile-restart-max" data-model="editorProfile.draft.autoRestartMax" data-type="number" data-rerender="true" value="' + esc(p.autoRestartMax) + '"><span class="helper">0 = unlimited</span>' + profileFieldError('autoRestartMax') + '</div></div>' : '') +
    sw('restartOnAfk', 'Restart on AFK', 'Restart when the character is kicked for being AFK.') +
    sw('antiMod', 'Anti-mod', 'Stop the script when a staff member is detected.') +
    sw('muteSpam', 'Mute spam', 'Hide repeated system and combat spam from logs.') +
    sw('showChat', 'Show chat', 'Include chat messages in the log view.') +
    sw('showDebug', 'Show debug', 'Include debug lines in the log view.') +
    sw('showLog', 'Show log', 'Enable the live log panel for this tab.') +
    '</div></section>' +
    '</div>' +
    '<div class="stack" style="gap:18px">' +
    '<section class="form-section"><button class="btn ghost block" data-action="profile-toggle-advanced" style="justify-content:space-between">' + icon('sliders', 'sm') + '<span class="grow" style="text-align:left">Advanced</span>' + icon(editor.showAdvanced ? 'chevronDown' : 'chevronRight', 'sm') + '</button>' +
    (editor.showAdvanced ? '<div class="card card-stack" style="margin-top:10px">' +
    '<div class="field"><label>Follow player</label><input class="input" id="profile-follow" data-focus="profile-follow" data-model="editorProfile.draft.followPlayer" data-rerender="true" value="' + esc(p.followPlayer) + '" placeholder="Master username"></div>' +
    '<div class="field"><label>Party slaves</label>' + renderChipInput('editorProfile.draft.slaves', p.slaves, 'Add slave username and press Enter') + '<span class="helper">Usernames to follow this character in a party.</span></div>' +
    '<div class="field-row"><div class="field"><label>Respawn cell</label><input class="input" id="profile-respawn-cell" data-focus="profile-respawn-cell" data-model="editorProfile.draft.respawnCell" data-rerender="true" value="' + esc(p.respawnCell) + '" placeholder="Enter"></div><div class="field"><label>Respawn pad</label><input class="input" id="profile-respawn-pad" data-focus="profile-respawn-pad" data-model="editorProfile.draft.respawnPad" data-rerender="true" value="' + esc(p.respawnPad) + '" placeholder="Spawn"></div></div>' +
    '<div class="field"><label>Command delay (ms)</label><input class="input" id="profile-cmd-delay" type="number" min="100" data-focus="profile-cmd-delay" data-model="editorProfile.draft.cmdDelay" data-type="number" data-rerender="true" value="' + esc(p.cmdDelay) + '">' + profileFieldError('cmdDelay') + '<span class="helper">Minimum delay between engine commands.</span></div>' +
    '<div class="field"><label>Script config (JSON)</label><textarea class="textarea mono" id="profile-script-config" data-focus="profile-script-config" data-model="editorProfile.draft.scriptConfig" data-rerender="true" rows="7" spellcheck="false">' + esc(p.scriptConfig) + '</textarea>' + profileFieldError('scriptConfig') + '<span class="helper">Optional per-profile config object passed to the script.</span></div>' +
    '</div>' : '') +
    '</section>' +
    (editor.id ? '<div class="banner">' + icon('info', 'sm') + '<span>Profile changes apply to open tabs after the next Start or Restart.</span></div>' : '') +
    '</div></div>';
  return renderSubpage(editor.id ? 'Edit profile' : 'New profile', editor.id ? (p.name || p.username || 'Profile') : 'Save an account for quick starts', body,
    '<button class="btn ghost" data-action="profile-cancel">Cancel</button><button class="btn primary" data-action="profile-save">' + icon('save', 'sm') + 'Save profile</button>');
}

function renderScriptPickerModal() {
  const picker = state.scriptPicker;
  const query = String(picker.query || '').trim().toLowerCase();
  const favorites = state.data.favorites || [];
  const scripts = (state.scripts.scripts || []).filter(entry => !entry.slavery && !entry.launcher);
  const cats = ['All', 'Favorites'].concat(state.scripts.categories || []);
  const filtered = scripts.filter(entry => {
    if (picker.category === 'Favorites' && !favorites.includes(entry.id)) return false;
    if (picker.category !== 'All' && picker.category !== 'Favorites' && entry.category !== picker.category) return false;
    if (!query) return true;
    return [entry.name, entry.description, entry.path, entry.category].some(v => String(v || '').toLowerCase().indexOf(query) >= 0);
  }).sort((a, b) => {
    const fa = favorites.includes(a.id) ? 0 : 1;
    const fb = favorites.includes(b.id) ? 0 : 1;
    return fa - fb || String(a.name).localeCompare(String(b.name));
  });
  const current = state.editorProfile ? state.editorProfile.draft.script : '';
  const chips = cats.map(cat => '<button class="chip-select ' + (picker.category === cat ? 'active' : '') + '" data-action="picker-category" data-value="' + esc(cat) + '">' + esc(cat) + '</button>').join('');
  const rows = filtered.length ? filtered.map(entry => '<button class="script-option ' + (entry.id === current ? 'selected' : '') + '" data-action="picker-select" data-id="' + esc(entry.id) + '"><span class="icon-box ' + (favorites.includes(entry.id) ? 'warn' : 'primary') + '">' + icon(entry.launcher ? 'filePlus' : 'file', 'sm') + '</span><span class="stack grow"><span class="row gap-xs wrap"><strong>' + esc(entry.name) + '</strong>' + (favorites.includes(entry.id) ? '<span class="badge warn">Favorite</span>' : '') + (entry.launcher ? '<span class="badge warn">Launcher</span>' : '') + '</span><span class="helper truncate">' + esc(entry.path) + '</span><span class="helper">' + esc(entry.description) + '</span></span>' + (entry.id === current ? icon('check', 'sm') : '') + '</button>').join('') : '<div class="empty-state">' + icon('search') + '<h3>No matching scripts</h3><p>Try another search or category.</p></div>';
  return '<div class="modal-backdrop" data-backdrop="true"><div class="modal picker-modal"><div class="modal-head"><div class="modal-title-wrap">' + icon('file') + '<h2>Choose script</h2></div><button class="icon-btn" data-action="close-modal">' + icon('x') + '</button></div><div class="telemetry-toolbar" style="border-bottom:1px solid var(--outline-variant)"><div class="input-wrap">' + icon('search', 'sm') + '<input class="input" id="picker-search" data-focus="picker-search" data-model="scriptPicker.query" data-rerender="true" placeholder="Search scripts…" value="' + esc(picker.query) + '"></div><div class="chip-row">' + chips + '</div></div><div class="telemetry-scroll" data-scroll-key="picker-scroll"><div class="script-option-list">' + rows + '</div></div></div></div>';
}

function initWizard(profileId, scriptId) {
  state.wizard = {
    step: 1, profileId: profileId || '', scriptId: scriptId || '', searchProfile: '', searchScript: '', category: 'All',
    overrides: { farmClass: '', soloClass: '', server: '' }, startImmediately: true
  };
  state.route = { name: 'wizard', params: {} };
  state.menu = null;
  render();
}

function wizardEffective() {
  const w = state.wizard;
  const profile = (state.data.profiles || []).find(p => p.id === w.profileId) || {};
  const settings = state.data.settings || {};
  return {
    profile,
    scriptId: w.scriptId || profile.script || '',
    farmClass: String(w.overrides.farmClass || '').trim() || profile.farmClass || settings.defaultFarmClass || '',
    soloClass: String(w.overrides.soloClass || '').trim() || profile.soloClass || settings.defaultSoloClass || '',
    server: String(w.overrides.server || '').trim() || profile.server || settings.defaultServer || 'Alteon',
    room: profile.room || settings.defaultRoom || 9099
  };
}

function renderWizard() {
  const w = state.wizard;
  if (!w) {
    initWizard('', '');
    return '';
  }
  const eff = wizardEffective();
  const stepHeader = '<div class="step-bar">' + [['1', 'Choose player'], ['2', 'Choose script'], ['3', 'Review & start']].map((item, idx) => '<div class="step ' + (w.step === idx + 1 ? 'active ' : '') + (w.step > idx + 1 ? 'done' : '') + '"><span class="step-num">' + (w.step > idx + 1 ? icon('check', 'sm') : item[0]) + '</span><span>' + item[1] + '</span></div>').join('') + '</div>';
  let body = '';
  let footer = '';
  if (w.step === 1) {
    const profiles = state.data.profiles || [];
    const q = String(w.searchProfile || '').trim().toLowerCase();
    const filtered = profiles.filter(p => !q || [p.name, p.username, p.server, p.farmClass, p.soloClass].some(v => String(v || '').toLowerCase().indexOf(q) >= 0));
    const rows = filtered.length ? filtered.map(p => {
      const openTabs = (state.data.tabs || []).filter(t => t.profileId === p.id);
      const selected = w.profileId === p.id;
      return '<button class="choice-card ' + (selected ? 'selected' : '') + '" data-action="wizard-profile-select" data-id="' + esc(p.id) + '"><span class="avatar">' + esc(initials(p.name || p.username)) + '</span><span class="stack grow"><span class="row gap-xs wrap"><strong>' + esc(p.name || p.username) + '</strong>' + (openTabs.length ? '<span class="badge primary">tab open</span>' : '') + '</span><span class="helper truncate">@' + esc(p.username) + ' · ' + esc(p.server || 'Alteon') + ' · Room ' + esc(p.room || '—') + '</span><span class="helper truncate">Farm: ' + esc(p.farmClass || 'default') + ' · Solo: ' + esc(p.soloClass || 'default') + '</span></span><span class="choice-check">' + (selected ? icon('check', 'sm') : '') + '</span></button>';
    }).join('') : '<div class="empty-state">' + icon('user') + '<h3>' + (profiles.length ? 'No matching profiles' : 'No profiles yet') + '</h3><p>Create a saved account to start a tab.</p></div>';
    body = '<div class="section-title">Profile <span class="meta">' + profiles.length + ' saved</span></div>' +
      '<div class="input-wrap">' + icon('search', 'sm') + '<input class="input" id="wizard-profile-search" data-focus="wizard-profile-search" data-model="wizard.searchProfile" data-rerender="true" placeholder="Search profiles…" value="' + esc(w.searchProfile) + '"></div>' +
      '<div class="list-stack">' + rows + '</div>' +
      '<div class="inline-actions"><button class="btn secondary" data-action="wizard-new-profile">' + icon('userPlus', 'sm') + 'Create new profile</button><button class="btn ghost" data-action="wizard-manage-profiles">Manage profiles</button></div>';
    footer = '<button class="btn ghost" data-action="wizard-close">Cancel</button><button class="btn primary" data-action="wizard-next" ' + (!w.profileId ? 'disabled' : '') + '>Continue' + icon('chevronRight', 'sm') + '</button>';
  } else if (w.step === 2) {
    const favorites = state.data.favorites || [];
    const recent = state.data.recentScripts || [];
    const q = String(w.searchScript || '').trim().toLowerCase();
    const all = (state.scripts.scripts || []).filter(entry => !entry.slavery);
    const cats = ['All', 'Favorites', 'Recent'].concat(state.scripts.categories || []);
    const filterCat = w.category || 'All';
    const filtered = all.filter(entry => {
      if (filterCat === 'Favorites' && !favorites.includes(entry.id)) return false;
      if (filterCat === 'Recent' && !recent.includes(entry.id)) return false;
      if (filterCat !== 'All' && filterCat !== 'Favorites' && filterCat !== 'Recent' && entry.category !== filterCat) return false;
      if (!q) return true;
      return [entry.name, entry.description, entry.path, entry.category].some(v => String(v || '').toLowerCase().indexOf(q) >= 0);
    }).sort((a, b) => {
      const fa = favorites.includes(a.id) ? 0 : 1;
      const fb = favorites.includes(b.id) ? 0 : 1;
      const ra = recent.indexOf(a.id);
      const rb = recent.indexOf(b.id);
      const rr = (ra < 0 ? 999 : ra) - (rb < 0 ? 999 : rb);
      return fa - fb || rr || String(a.name).localeCompare(String(b.name));
    });
    const chips = cats.map(cat => '<button class="chip-select ' + (filterCat === cat ? 'active' : '') + '" data-action="wizard-script-category" data-value="' + esc(cat) + '">' + esc(cat) + '</button>').join('');
    const rows = !state.scriptsLoaded ? '<div class="loading-row"><span class="spinner"></span>Loading scripts…</div>' : (filtered.length ? filtered.map(entry => {
      const selected = w.scriptId === entry.id;
      const fav = favorites.includes(entry.id);
      return '<div class="choice-card script-choice ' + (selected ? 'selected' : '') + '" data-action="wizard-script-select" data-id="' + esc(entry.id) + '" role="button" tabindex="0"><span class="icon-box ' + (entry.launcher ? 'warn' : 'primary') + '">' + icon(entry.launcher ? 'filePlus' : 'file', 'sm') + '</span><span class="stack grow"><span class="row gap-xs wrap"><strong>' + esc(entry.name) + '</strong>' + (entry.launcher ? '<span class="badge warn">Launcher</span>' : '') + (entry.party && entry.party !== 'Solo' ? '<span class="badge secondary">' + esc(entry.party) + '</span>' : '') + '</span><span class="script-path truncate">' + esc(entry.path) + '</span><span class="helper">' + esc(entry.description) + '</span><span class="row gap-xs wrap"><span class="badge muted">' + esc(entry.category) + '</span>' + (entry.needsConfig ? '<span class="badge muted">Needs config</span>' : '') + '</span></span><span class="row gap-xs"><button class="icon-btn sm ' + (fav ? 'favorite' : '') + '" data-action="script-favorite" data-id="' + esc(entry.id) + '" title="Favorite">' + icon('star', 'sm') + '</button><button class="icon-btn sm" data-action="script-detail" data-id="' + esc(entry.id) + '" title="Details">' + icon('info', 'sm') + '</button><span class="choice-check">' + (selected ? icon('check', 'sm') : '') + '</span></span></div>';
    }).join('') : '<div class="empty-state">' + icon('search') + '<h3>' + (all.length ? 'No matching scripts' : 'No scripts installed') + '</h3><p>' + (all.length ? 'Try another search or category.' : 'Update scripts from GitHub to get the latest catalog.') + '</p>' + (!all.length ? '<button class="btn primary" data-action="scripts-update">' + icon('download', 'sm') + 'Update Scripts</button>' : '') + '</div>');
    const updateBanner = w.updateNotice ? '<div class="banner warn">' + icon('info', 'sm') + '<span>' + esc(w.updateNotice) + '</span></div>' : '';
    body = updateBanner + '<div class="section-title">Script <span class="meta">' + all.length + ' available</span></div>' +
      '<div class="input-wrap">' + icon('search', 'sm') + '<input class="input" id="wizard-script-search" data-focus="wizard-script-search" data-model="wizard.searchScript" data-rerender="true" placeholder="Search scripts…" value="' + esc(w.searchScript) + '"></div>' +
      '<div class="chip-row">' + chips + '</div>' +
      '<div class="list-stack">' + rows + '</div>';
    footer = '<button class="btn ghost" data-action="wizard-back">' + icon('arrowLeft', 'sm') + 'Back</button><button class="btn primary" data-action="wizard-next" ' + (!w.scriptId ? 'disabled' : '') + '>Continue' + icon('chevronRight', 'sm') + '</button>';
  } else {
    const profile = eff.profile;
    const script = scriptById(eff.scriptId);
    const tauntErrors = [];
    const summary = '<div class="review-card card card-stack">' +
      '<div class="review-line"><span class="review-label">Player</span><span class="review-value"><strong>' + esc(profile.username || '—') + '</strong><span class="helper">@' + esc(profile.server || 'Alteon') + ' · Room ' + esc(eff.room) + '</span></span></div>' +
      '<div class="review-line"><span class="review-label">Script</span><span class="review-value"><strong>' + esc(script ? script.name : scriptDisplayName(eff.scriptId)) + '</strong><span class="helper mono">' + esc(eff.scriptId || 'No script selected') + '</span></span></div>' +
      '<div class="review-line"><span class="review-label">Farm class</span><span class="review-value">' + esc(eff.farmClass || 'Default') + '</span></div>' +
      '<div class="review-line"><span class="review-label">Solo class</span><span class="review-value">' + esc(eff.soloClass || 'Default') + '</span></div>' +
      '<div class="review-line"><span class="review-label">Server</span><span class="review-value">' + esc(eff.server) + '</span></div>' +
      '<div class="review-line"><span class="review-label">Behaviour</span><span class="review-value">Auto-relogin ' + (profile.autoRelogin ? 'on' : 'off') + ' · Auto-restart ' + (profile.autoRestart ? 'on' : 'off') + ' · Anti-mod ' + (profile.antiMod ? 'on' : 'off') + '</span></div>' +
      (script && script.launcher ? '<div class="banner warn">' + icon('alert', 'sm') + '<span>Needs config: this script is a launcher. You can start it now and choose its sub-script in the running tab.</span></div>' : '') +
      '</div>';
    const overrides = '<section class="form-section"><h2>Overrides</h2><div class="card card-stack">' +
      '<div class="field"><label>Farm class override</label><input class="input" id="wizard-farm-class" list="class-list" data-focus="wizard-farm-class" data-model="wizard.overrides.farmClass" data-rerender="true" value="' + esc(w.overrides.farmClass) + '" placeholder="' + esc(profile.farmClass || 'Profile default') + '"></div>' +
      '<div class="field"><label>Solo class override</label><input class="input" id="wizard-solo-class" list="class-list" data-focus="wizard-solo-class" data-model="wizard.overrides.soloClass" data-rerender="true" value="' + esc(w.overrides.soloClass) + '" placeholder="' + esc(profile.soloClass || 'Profile default') + '"></div>' +
      '<div class="field"><label>Server override</label><input class="input" id="wizard-server" list="server-list" data-focus="wizard-server" data-model="wizard.overrides.server" data-rerender="true" value="' + esc(w.overrides.server) + '" placeholder="' + esc(eff.server) + '"></div>' +
      '<div class="toggle-row"><div class="toggle-copy"><strong>Start immediately</strong><span>Launch the script as soon as the tab is created.</span></div><button class="switch ' + (w.startImmediately ? 'on' : '') + '" data-action="wizard-toggle-start"></button></div>' +
      '</div></section>';
    body = '<div class="card card-stack"><div class="row gap-sm wrap"><span class="badge primary">' + icon('user', 'sm') + esc(profile.username || 'No profile') + '</span><span class="badge secondary">' + icon('file', 'sm') + esc(script ? script.name : scriptDisplayName(eff.scriptId)) + '</span><span class="badge muted">Room ' + esc(eff.room) + '</span></div><p class="helper">Review the defaults and overrides before creating the tab.</p></div>' + summary + overrides;
    footer = '<button class="btn ghost" data-action="wizard-back">' + icon('arrowLeft', 'sm') + 'Back</button><button class="btn primary" data-action="wizard-create">' + icon('play', 'sm') + (w.startImmediately ? 'Create & Start' : 'Create tab') + '</button>';
  }
  return renderSubpage('New tab', 'Step ' + w.step + ' of 3', '<div class="wizard">' + stepHeader + body + '</div>', footer);
}

function renderScripts() {
  const meta = state.scripts.meta || {};
  const upd = state.scripts.updateStatus || (state.data && state.data.updateStatus) || { state: 'idle' };
  const running = ['checking', 'downloading', 'extracting', 'applying'].includes(upd.state);
  const installed = Boolean(meta.installed);
  const favorites = (state.data && state.data.favorites) || [];
  const raw = state.scripts.scripts || [];
  const query = String(state.scriptQuery || '').trim().toLowerCase();
  const cats = ['All', 'Favorites'].concat(state.scripts.categories || []);
  const activeCat = state.scriptCategory || 'All';
  let list = raw.filter(entry => {
    if (activeCat === 'Favorites' && !favorites.includes(entry.id)) return false;
    if (activeCat !== 'All' && activeCat !== 'Favorites' && entry.category !== activeCat) return false;
    if (!query) return true;
    return [entry.name, entry.description, entry.path, entry.category, entry.party].some(v => String(v || '').toLowerCase().indexOf(query) >= 0);
  });
  if (state.scriptSort === 'category') list = list.slice().sort((a, b) => String(a.category).localeCompare(String(b.category)) || String(a.name).localeCompare(String(b.name)));
  else if (state.scriptSort === 'recent') {
    const recent = (state.data && state.data.recentScripts) || [];
    list = list.slice().sort((a, b) => {
      const ra = recent.indexOf(a.id);
      const rb = recent.indexOf(b.id);
      return (ra < 0 ? 999 : ra) - (rb < 0 ? 999 : rb) || String(a.name).localeCompare(String(b.name));
    });
  } else list = list.slice().sort((a, b) => String(a.name).localeCompare(String(b.name)));
  let updateState = '';
  if (upd.state && upd.state !== 'idle') {
    const cls = upd.state === 'error' ? 'error' : (upd.state === 'done' ? 'success' : '');
    updateState = '<div class="row between gap-sm wrap" style="margin-top:8px"><span class="helper">' + esc(upd.message || upd.state) + '</span><span class="helper mono">' + (upd.progress != null ? Math.round(upd.progress) + '%' : '') + '</span></div>' + (running ? '<div class="progress-track" style="margin-top:6px"><div class="progress-fill" style="width:' + Math.max(4, Math.min(100, Number(upd.progress) || 8)) + '%"></div></div>' : '') + (upd.error ? '<div class="field-error" style="margin-top:6px">' + esc(upd.error) + '</div>' : '');
  }
  const source = '<div class="row between gap-sm wrap"><span class="helper truncate">Source: <span class="mono">' + esc((state.data.settings || {}).repo || '—') + '@' + esc((state.data.settings || {}).ref || '—') + '</span></span><button class="text-link" data-action="nav" data-view="settings">Change source</button></div>';
  const updateCard = '<section class="card card-stack">' +
    '<div class="row between top gap-sm wrap"><div class="stack"><h2 class="card-title">Script library</h2><span class="helper">' + (installed ? esc(String(meta.count || raw.length)) + ' scripts installed · ' + (meta.bundled ? 'bundled source' : 'GitHub ' + (meta.commitShort || 'unknown')) + ' · updated ' + relativeTime(meta.updated_at) : 'No downloaded scripts installed yet') + '</span></div><div class="row gap-sm"><button class="btn primary" data-action="scripts-update" ' + (running ? 'disabled' : '') + '>' + (running ? '<span class="spinner"></span>Updating…' : icon('download', 'sm') + 'Update Scripts') + '</button></div></div>' +
    source + updateState +
    '<div class="inline-actions"><button class="btn sm secondary" data-action="scripts-rollback" ' + (!meta.hasPrevious || running ? 'disabled' : '') + '>' + icon('undo', 'sm') + 'Rollback to previous</button><button class="btn sm ghost danger" data-action="scripts-clear" ' + (!installed || running ? 'disabled' : '') + '>' + icon('trash', 'sm') + 'Delete downloaded scripts</button></div>' +
    '<p class="helper">Fetches bot/**/*.py (including the Slavery script) and reloads the catalog. Each update keeps the previous copy for rollback.</p>' +
    '</section>';
  const searchBar = '<div class="input-wrap">' + icon('search', 'sm') + '<input class="input" id="script-search" data-focus="script-search" data-model="scriptQuery" data-rerender="true" placeholder="Search scripts, categories, paths…" value="' + esc(state.scriptQuery) + '"></div>';
  const chips = cats.map(cat => '<button class="chip-select ' + (activeCat === cat ? 'active' : '') + '" data-action="script-category" data-value="' + esc(cat) + '">' + esc(cat) + (cat === 'Favorites' ? ' · ' + favorites.length : '') + '</button>').join('');
  const sortSelect = '<div class="row between gap-sm wrap"><div class="chip-row">' + chips + '</div><select class="select" style="width:auto;min-height:34px;padding:5px 10px;font-size:12px" data-model="scriptSort" data-rerender="true"><option value="name"' + (state.scriptSort === 'name' ? ' selected' : '') + '>Name A–Z</option><option value="category"' + (state.scriptSort === 'category' ? ' selected' : '') + '>Category</option><option value="recent"' + (state.scriptSort === 'recent' ? ' selected' : '') + '>Recently used</option></select></div>';
  let cards = '';
  if (!state.scriptsLoaded) cards = '<div class="loading-row"><span class="spinner"></span>Loading scripts…</div>';
  else if (!raw.length) cards = '<div class="empty-state">' + icon('file') + '<h3>No scripts yet</h3><p>Fetch the latest scripts from GitHub to start building tabs.</p><button class="btn primary" data-action="scripts-update">' + icon('download', 'sm') + 'Update Scripts</button></div>';
  else if (!list.length) cards = '<div class="empty-state">' + icon('search') + '<h3>No matching scripts</h3><p>Try another search or filter.</p><button class="btn secondary" data-action="script-reset-filters">Clear filters</button></div>';
  else cards = '<div class="card-grid">' + list.map(entry => {
    const fav = favorites.includes(entry.id);
    return '<div class="script-card" data-action="script-detail" data-id="' + esc(entry.id) + '" role="button" tabindex="0">' +
      '<div class="row between top gap-sm wrap"><div class="row gap-xs wrap"><span class="badge muted">' + esc(entry.category || 'Other') + '</span>' + (entry.party && entry.party !== 'Solo' ? '<span class="badge secondary">' + esc(entry.party) + '</span>' : '') + (entry.launcher ? '<span class="badge warn">Launcher</span>' : '') + (entry.slavery ? '<span class="badge secondary">Slavery</span>' : '') + '</div><div class="row gap-xs"><button class="icon-btn sm ' + (fav ? 'favorite' : '') + '" data-action="script-favorite" data-id="' + esc(entry.id) + '" title="Favorite">' + icon('star', 'sm') + '</button><button class="icon-btn sm" data-action="script-menu" data-id="' + esc(entry.id) + '" title="Actions">' + icon('more', 'sm') + '</button></div></div>' +
      '<div class="stack" style="gap:3px"><h3 class="card-title">' + esc(entry.name) + '</h3><span class="script-path truncate">' + esc(entry.path) + '</span></div>' +
      '<p class="helper" style="min-height:34px">' + esc(entry.description) + '</p>' +
      '<div class="row between gap-sm wrap"><span class="helper">' + (entry.slavery ? 'Managed from Slavery workspace' : 'Run in a bot tab') + '</span><button class="btn sm ' + (entry.slavery ? 'soft' : 'primary') + '" data-action="' + (entry.slavery ? 'use-script' : 'use-script') + '" data-id="' + esc(entry.id) + '">' + icon(entry.slavery ? 'users' : 'play', 'sm') + (entry.slavery ? 'Open Slavery' : 'Use') + '</button></div>' +
      '</div>';
  }).join('') + '</div>';
  return '<div class="page"><div class="page-head d-none-mobile"><div><h1>Script Library</h1><p>Scripts are fetched from GitHub and run in isolated tabs.</p></div><button class="btn primary" data-action="scripts-update" ' + (running ? 'disabled' : '') + '>' + (running ? '<span class="spinner"></span>Updating…' : icon('download', 'sm') + 'Update Scripts') + '</button></div>' +
    updateCard + '<div class="stack" style="gap:10px">' + searchBar + sortSelect + '</div>' + cards + '</div>';
}

function renderProfiles() {
  const profiles = state.data.profiles || [];
  const query = String(state.profileQuery || '').trim().toLowerCase();
  const filtered = profiles.filter(p => !query || [p.name, p.username, p.server, p.farmClass, p.soloClass].some(v => String(v || '').toLowerCase().indexOf(query) >= 0));
  const search = '<div class="input-wrap">' + icon('search', 'sm') + '<input class="input" id="profile-search" data-focus="profile-search" data-model="profileQuery" data-rerender="true" placeholder="Search saved profiles…" value="' + esc(state.profileQuery) + '"></div>';
  let list = '';
  if (!profiles.length) list = '<div class="empty-state">' + icon('user') + '<h3>No saved profiles</h3><p>Save an account to start bot tabs faster.</p><button class="btn primary" data-action="profile-new">' + icon('plus', 'sm') + 'New profile</button></div>';
  else if (!filtered.length) list = '<div class="empty-state">' + icon('search') + '<h3>No matching profiles</h3><p>Try another name, username, or server.</p></div>';
  else list = '<div class="list-stack">' + filtered.map(p => {
    const openTabs = (state.data.tabs || []).filter(t => t.profileId === p.id);
    const scriptName = scriptDisplayName(p.script);
    return '<div class="list-card profile-card" data-action="profile-edit" data-id="' + esc(p.id) + '" role="button" tabindex="0">' +
      '<div class="row top gap-sm"><span class="avatar">' + esc(initials(p.name || p.username)) + '</span><div class="stack grow" style="min-width:0"><div class="row gap-xs wrap"><strong class="truncate">' + esc(p.name || p.username) + '</strong><span class="badge ' + (openTabs.length ? 'primary' : 'muted') + '">' + (openTabs.length ? openTabs.length + ' tab open' : 'no tabs') + '</span></div><span class="helper truncate">@' + esc(p.username) + ' · ' + esc(p.server || 'Alteon') + ' · Room ' + esc(p.room || '—') + '</span><div class="row gap-xs wrap"><span class="badge muted">' + esc(scriptName) + '</span><span class="badge muted">Farm: ' + esc(p.farmClass || 'Default') + '</span><span class="badge muted">Solo: ' + esc(p.soloClass || 'Default') + '</span></div></div><div class="row gap-xs"><button class="btn sm primary" data-action="profile-open-tab" data-id="' + esc(p.id) + '">' + icon('play', 'sm') + 'Open tab</button><button class="icon-btn sm" data-action="profile-menu" data-id="' + esc(p.id) + '">' + icon('more', 'sm') + '</button></div></div>' +
      '<div class="mini-dot-row"><span class="mini-dot">Auto-relogin ' + (p.autoRelogin ? 'on' : 'off') + '</span><span class="mini-dot">Auto-restart ' + (p.autoRestart ? 'on' : 'off') + '</span><span class="mini-dot">Anti-mod ' + (p.antiMod ? 'on' : 'off') + '</span>' + (p.whitelist && p.whitelist.length ? '<span class="mini-dot">' + p.whitelist.length + ' whitelisted</span>' : '') + '</div>' +
      '</div>';
  }).join('') + '</div>';
  return '<div class="page"><div class="page-head d-none-mobile"><div><h1>Profiles</h1><p>Saved accounts, classes, drops, and runner behaviour.</p></div><button class="btn primary" data-action="profile-new">' + icon('plus', 'sm') + 'New profile</button></div>' + search + list + '</div>';
}

function renderSettings() {
  const s = state.data.settings || {};
  const res = state.data.resources || {};
  const meta = state.data.scriptsMeta || {};
  const upd = state.data.updateStatus || { state: 'idle' };
  const running = ['checking', 'downloading', 'extracting', 'applying'].includes(upd.state);
  const ready = permissionsReady();
  const toggleRow = (key, title, desc) => '<div class="toggle-row"><div class="toggle-copy"><strong>' + title + '</strong><span>' + desc + '</span></div><button class="switch ' + (s[key] ? 'on' : '') + '" data-action="setting-toggle" data-setting="' + key + '"></button></div>';
  const permRow = (key, ic, title, allowed, desc) => '<div class="row gap-sm" style="align-items:flex-start"><span class="icon-box ' + (allowed ? 'primary' : 'warn') + ' sm">' + icon(ic, 'sm') + '</span><div class="stack grow" style="gap:1px"><strong style="font-size:12px">' + title + ' <span class="badge ' + (allowed ? 'primary' : 'warn') + '">' + (allowed ? 'Allowed' : (key === 'battery' ? 'Optimized' : 'Limited')) + '</span></strong><span class="helper">' + desc + '</span></div>' + (allowed ? '' : '<button class="btn sm ghost" data-action="open-permissions" data-return="settings">Review</button>') + '</div>';
  const sourceGroup = '<section class="settings-group"><h2>' + icon('git', 'sm') + 'Script source</h2><div class="card card-stack">' +
    '<div class="field-row"><div class="field"><label>GitHub repository</label><input class="input" id="setting-repo" data-focus="setting-repo" data-setting="repo" value="' + esc(s.repo || '') + '" placeholder="owner/repo" autocapitalize="off" spellcheck="false"><span class="helper">Public repo needs no token.</span></div><div class="field"><label>Branch or ref</label><input class="input" id="setting-ref" data-focus="setting-ref" data-setting="ref" value="' + esc(s.ref || '') + '" placeholder="main" autocapitalize="off" spellcheck="false"></div></div>' +
    '<div class="field"><label>GitHub token (optional)</label><div class="row gap-sm"><div class="input-wrap grow"><input class="input" id="setting-token" type="password" data-focus="setting-token" data-token-input="true" value="' + esc(state.tokenDraft) + '" placeholder="' + (s.hasToken ? 'Token saved — enter new to replace' : 'Only needed for private repos') + '" autocomplete="off"><button class="icon-btn input-action" data-action="token-toggle-eye" title="Show token">' + icon(state.tokenShow ? 'eyeOff' : 'eye', 'sm') + '</button></div><button class="btn sm primary" data-action="save-token">Save token</button>' + (s.hasToken ? '<button class="btn sm ghost danger" data-action="remove-token">Remove</button>' : '') + '</div><span class="helper">' + (s.hasToken ? 'Token saved · ' : '') + 'Stored locally, never shown again. Used as Bearer token for updates.</span></div>' +
    '<div class="row between gap-sm wrap"><span class="helper">' + (meta.installed ? esc(String(meta.count || 0)) + ' scripts · ' + esc(meta.commitShort || 'bundled') + ' · updated ' + relativeTime(meta.updated_at) : 'No downloaded scripts') + '</span><span class="badge ' + (running ? 'warn' : 'muted') + '">' + esc(upd.state && upd.state !== 'idle' ? (upd.message || upd.state) : 'Idle') + '</span></div>' +
    (running ? '<div class="progress-track"><div class="progress-fill" style="width:' + Math.max(4, Math.min(100, Number(upd.progress) || 8)) + '%"></div></div>' : '') +
    toggleRow('checkOnLaunch', 'Check for updates on launch', 'Fetch the latest script catalog when the app starts.') +
    '<div class="inline-actions"><button class="btn sm primary" data-action="scripts-update" ' + (running ? 'disabled' : '') + '>' + (running ? '<span class="spinner"></span>Updating…' : icon('download', 'sm') + 'Update Scripts') + '</button><button class="btn sm secondary" data-action="scripts-rollback" ' + (!meta.hasPrevious || running ? 'disabled' : '') + '>' + icon('undo', 'sm') + 'Rollback</button><button class="btn sm ghost danger" data-action="scripts-clear" ' + (!meta.installed || running ? 'disabled' : '') + '>' + icon('trash', 'sm') + 'Delete scripts</button></div>' +
    '</div></section>';
  const defaultsGroup = '<section class="settings-group"><h2>' + icon('sliders', 'sm') + 'Defaults</h2><div class="card card-stack">' +
    '<div class="field-row"><div class="field"><label>Default server</label><input class="input" id="setting-default-server" list="server-list" data-focus="setting-default-server" data-setting="defaultServer" value="' + esc(s.defaultServer || 'Alteon') + '"></div><div class="field"><label>Default room</label><input class="input" id="setting-default-room" type="number" min="1" data-focus="setting-default-room" data-type="number" data-setting="defaultRoom" value="' + esc(s.defaultRoom || 9099) + '"></div></div>' +
    '<div class="field"><label>Maximum open tabs</label><div class="segmented" style="align-self:flex-start">' + [2, 4, 6, 8].map(n => '<button class="' + (Number(s.maxTabs) === n ? 'active' : '') + '" data-action="setting-choice" data-setting="maxTabs" data-value="' + n + '">' + n + '</button>').join('') + '</div><span class="helper">Total tabs across normal and Slavery sessions.</span></div>' +
    '<div class="field-row"><div class="field"><label>Default farm class</label><input class="input" id="setting-farm-class" list="class-list" data-focus="setting-farm-class" data-setting="defaultFarmClass" value="' + esc(s.defaultFarmClass || '') + '" placeholder="Used when profile has none"></div><div class="field"><label>Default solo class</label><input class="input" id="setting-solo-class" list="class-list" data-focus="setting-solo-class" data-setting="defaultSoloClass" value="' + esc(s.defaultSoloClass || '') + '" placeholder="Used when profile has none"></div></div>' +
    '</div></section>';
  const runtimeGroup = '<section class="settings-group"><h2>' + icon('battery', 'sm') + 'Runtime &amp; Android background</h2><div class="card card-stack">' +
    '<div class="row between gap-sm wrap"><div class="stack"><strong>Background running</strong><span class="helper">' + (ready ? 'Notifications and unrestricted battery are set.' : 'Some limits are still active. Bots may pause when the screen is off.') + '</span></div><span class="permission-state ' + (ready ? 'ok' : 'warn') + '">' + (ready ? 'Ready' : 'Limited') + '</span></div>' +
    permRow('notifications', 'bell', 'Notifications', state.permissions.notifications, 'Shows the ongoing running notification and finish/error alerts.') +
    permRow('battery', 'battery', 'Battery optimization', state.permissions.battery, 'Stops Android from pausing the bot in the background.') +
    '<button class="btn secondary block" data-action="open-permissions" data-return="settings">' + icon('shield', 'sm') + 'Review background permissions</button>' +
    toggleRow('keepRunning', 'Keep running in background', 'Continue tabs while the app is not on screen.') +
    toggleRow('keepScreenOn', 'Keep screen on', 'Prevent the display from sleeping while tabs run.') +
    toggleRow('notifyOnFinish', 'Notify on finish', 'Send a notification when a tab completes or errors.') +
    '<div class="banner">' + icon('info', 'sm') + '<span>On Android, notification permission and battery exemption are requested through system settings.</span></div>' +
    '</div></section>';
  const displayGroup = '<section class="settings-group"><h2>' + icon('sliders', 'sm') + 'Logs &amp; display</h2><div class="card card-stack">' +
    '<div class="field-row"><div class="field"><label>Log lines kept per tab</label><select class="select" data-focus="setting-log-lines" data-setting="logLines" data-type="number">' + [500, 1000, 2000, 5000].map(n => '<option value="' + n + '"' + (Number(s.logLines) === n ? ' selected' : '') + '>' + fmtInt(n) + ' lines</option>').join('') + '</select></div>' +
    '<div class="field"><label>Appearance</label><select class="select" data-focus="setting-theme" data-setting="theme">' + [['system', 'System'], ['dark', 'Dark'], ['light', 'Light']].map(opt => '<option value="' + opt[0] + '"' + (s.theme === opt[0] ? ' selected' : '') + '>' + opt[1] + '</option>').join('') + '</select></div></div>' +
    toggleRow('reduceMotion', 'Reduce motion', 'Disable non-essential transitions and animations.') +
    '</div></section>';
  const dataGroup = '<section class="settings-group"><h2>' + icon('database', 'sm') + 'Data &amp; about</h2><div class="card card-stack">' +
    '<div class="field"><label>Configuration backup</label><div class="inline-actions"><button class="btn sm secondary" data-action="export-config">' + icon('download', 'sm') + 'Export config</button><button class="btn sm secondary" data-action="import-config">' + icon('upload', 'sm') + 'Import config</button></div><span class="helper">Export includes profiles, settings, groups, and favorites. Passwords are excluded. Import merges by default.</span></div>' +
    '<div class="divider"></div>' +
    '<div class="field"><label>Logs</label><button class="btn sm secondary" data-action="clear-all-logs">' + icon('trash', 'sm') + 'Clear logs on all tabs</button></div>' +
    '<div class="field"><label>Danger zone</label><button class="btn sm danger" data-action="reset-app">' + icon('alert', 'sm') + 'Reset app</button><span class="helper">Clears profiles, settings, Slavery groups, preferences, and downloaded scripts.</span></div>' +
    '<div class="divider"></div>' +
    '<div class="row between gap-sm wrap"><div class="stack"><strong>AQW Bot Console</strong><span class="helper">Version ' + esc((state.data.app || {}).version || '1.0.0') + ' · Python ' + esc((state.data.app || {}).python || '—') + ' · ' + esc((state.data.app || {}).platform || '—') + '</span><span class="helper">CPU ' + (res.cpu == null ? '—' : res.cpu + '%') + ' · RAM ' + (res.ramMb == null ? '—' : res.ramMb + ' MB') + ' · ' + ((state.data.tabs || []).length) + ' open tab(s)</span></div><button class="btn sm ghost" data-action="open-licenses">Licenses</button></div>' +
    '<p class="helper">Not affiliated with Artix Entertainment. Automating gameplay is at your own risk and may violate AQW Terms of Service.</p>' +
    '</div></section>';
  return '<div class="page"><div class="page-head d-none-mobile"><div><h1>Settings</h1><p>Scripts, defaults, Android background, logs, and data.</p></div></div>' + sourceGroup + defaultsGroup + runtimeGroup + displayGroup + dataGroup + '<p class="helper" style="text-align:center">AQW Bot Console ' + esc((state.data.app || {}).version || '1.0.0') + '</p></div>';
}

function renderOnboarding() {
  const meta = state.scripts.meta || {};
  const upd = state.scripts.updateStatus || (state.data && state.data.updateStatus) || { state: 'idle' };
  const running = ['checking', 'downloading', 'extracting', 'applying'].includes(upd.state);
  const bgReady = permissionsReady();
  const bgSkipped = Boolean(state.backgroundDismissed);
  const scriptsReady = Boolean(meta.installed);
  const scriptsSkipped = Boolean(state.onboardingScriptsSkipped);
  const profiles = state.data.profiles || [];
  const repo = (state.data.settings || {}).repo || 'letsssgoo/aqw-python-new';
  const ref = (state.data.settings || {}).ref || 'apps';
  const progress = running ? '<div class="row between gap-sm wrap" style="margin-top:6px"><span class="helper">' + esc(upd.message || 'Updating…') + '</span><span class="helper mono">' + (upd.progress != null ? Math.round(upd.progress) + '%' : '') + '</span></div><div class="progress-track" style="margin-top:5px"><div class="progress-fill" style="width:' + Math.max(4, Math.min(100, Number(upd.progress) || 8)) + '%"></div></div>' : '';
  const updateErr = upd.state === 'error' ? '<div class="field-error" style="margin-top:5px">' + esc(upd.error || 'Download failed') + '</div>' : '';
  return '<div class="onboarding"><div class="onboarding-body">' +
    '<header><div class="hero-logo">' + icon('terminal') + '</div><h1>AQW Bot Console</h1><p class="lead">Run multiple bot sessions on Android with live logs and GitHub script updates.</p></header>' +
    '<section class="card card-stack"><div class="row gap-sm"><span class="icon-box warn">' + icon('gavel') + '</span><h2 class="card-title">Before you start</h2></div><p class="helper">This tool automates gameplay. Use at your own risk and follow AQW&#39;s Terms of Service. Credentials stay on this device.</p><button class="check-line ' + (state.onboardingAccepted ? 'checked' : '') + '" data-action="onboarding-toggle-disclaimer"><span class="check-box ' + (state.onboardingAccepted ? 'checked' : '') + '">' + icon('check', 'sm') + '</span><span>I understand</span></button></section>' +
    '<section class="card card-stack"><div class="row between gap-sm"><div class="row gap-sm"><span class="icon-box warn">' + icon('battery') + '</span><h2 class="card-title">Run in background</h2></div><span class="badge ' + (bgReady ? 'primary' : (bgSkipped ? 'muted' : 'warn')) + '">' + (bgReady ? 'Ready' : (bgSkipped ? 'Skipped' : 'Limited')) + '</span></div><p class="helper">Allow notifications and unrestricted battery so bots stay online when the screen is off.</p><div class="row gap-xs wrap"><button class="btn primary grow" data-action="onboarding-background">Set up background running</button><button class="btn ghost" data-action="onboarding-skip-background" ' + (bgSkipped ? 'disabled' : '') + '>' + (bgSkipped ? 'Skipped' : 'Skip for now') + '</button></div></section>' +
    '<section class="card card-stack"><div class="row between gap-sm"><div class="row gap-sm"><span class="icon-box ' + (scriptsReady ? 'primary' : 'secondary') + '">' + icon('download') + '</span><h2 class="card-title">Scripts</h2></div><span class="badge ' + (scriptsReady ? 'primary' : (scriptsSkipped ? 'muted' : 'warn')) + '">' + (scriptsReady ? (meta.count || 0) + ' installed' : (scriptsSkipped ? 'Skipped' : 'Not downloaded')) + '</span></div><p class="helper">Fetch the latest bot scripts from ' + esc(repo) + ' @ ' + esc(ref) + '.</p>' + progress + updateErr + '<div class="row gap-xs wrap"><button class="btn ' + (scriptsReady ? 'secondary' : 'primary') + ' grow" data-action="onboarding-download" ' + (running ? 'disabled' : '') + '>' + (running ? '<span class="spinner"></span>Downloading…' : icon('download', 'sm') + (scriptsReady ? 'Update Scripts' : 'Download Scripts')) + '</button>' + (!scriptsReady ? '<button class="btn ghost" data-action="onboarding-skip-scripts" ' + (scriptsSkipped ? 'disabled' : '') + '>' + (scriptsSkipped ? 'Skipped' : 'Skip for now') + '</button>' : '') + '</div></section>' +
    '<section class="card"><div class="row between gap-sm wrap"><div class="row gap-sm"><span class="icon-box primary">' + icon('userPlus') + '</span><div class="stack" style="gap:1px"><strong>Account</strong><span class="helper">' + (profiles.length ? profiles.length + ' profile' + (profiles.length === 1 ? '' : 's') + ' saved' : 'Add your first player profile') + '</span></div></div><button class="btn secondary" data-action="onboarding-add-account">' + (profiles.length ? 'Add another' : 'Add account') + '</button></div></section>' +
    '</div><footer class="onboarding-footer"><div class="inner"><button class="btn primary block" data-action="onboarding-continue" ' + (!state.onboardingAccepted ? 'disabled' : '') + '>Continue to Tabs</button>' + (!state.onboardingAccepted ? '<p class="helper" style="text-align:center;margin-top:6px">Check “I understand” to continue.</p>' : '') + '</div></footer></div>';
}

function renderPermissions() {
  const perms = state.permissions;
  const ready = permissionsReady();
  const item = (key, ic, title, allowed, desc, actionLabel) => '<div class="permission-card ' + (allowed ? 'granted' : 'limited') + '"><div class="permission-main"><span class="icon-box ' + (allowed ? 'primary' : 'warn') + '">' + icon(ic) + '</span><div class="stack grow" style="gap:4px"><div class="row gap-xs wrap"><strong>' + title + '</strong><span class="badge ' + (allowed ? 'primary' : 'warn') + '">' + (allowed ? 'Allowed' : (key === 'battery' ? 'Optimized' : 'Limited')) + '</span></div><span class="helper">' + desc + '</span></div></div><button class="btn ' + (key === 'battery' && !allowed ? 'primary' : 'secondary') + ' sm" data-action="perm-allow" data-perm="' + key + '">' + (allowed ? actionLabel : (key === 'battery' ? 'Allow' : (key === 'notifications' ? 'Grant' : 'Open settings'))) + '</button></div>';
  return '<div class="permissions-screen"><header class="subpage-header"><button class="icon-btn" data-action="perm-back">' + icon('arrowLeft') + '</button><div class="head-title"><h1>Run bots in the background</h1></div><span class="permission-state ' + (ready ? 'ok' : 'warn') + '">' + (ready ? 'Ready' : 'Limited') + '</span></header><div class="permissions-body">' +
    '<section class="card card-stack"><div class="row gap-sm"><span class="icon-box warn">' + icon('battery') + '</span><div class="stack"><h2 class="card-title">Keep bots running when you&#39;re away</h2></div></div><p class="helper">Android pauses apps in the background to save battery. Allow AQW Bot to keep running so your tabs stay online when the screen is off or you switch to another app.</p></section>' +
    '<div class="permission-list">' +
    item('notifications', 'bell', 'Notifications', perms.notifications, 'Shows the ongoing “AQW Bot is running” notification and alerts when a tab finishes or errors.', 'Granted') +
    item('battery', 'battery', 'Battery optimization', perms.battery, 'Stops Android from pausing the bot in the background.', 'Unrestricted') +
    item('oem', 'sliders', 'Background app activity', perms.oem, 'Extra limit added by your phone maker.', 'Open settings') +
    '</div>' +
    '<div class="banner">' + icon('info', 'sm') + '<span>You can change these later in Settings → Background. AQW Bot only keeps a notification while tabs are running.</span></div>' +
    '</div><footer class="subpage-footer permissions-footer"><p class="helper" style="color:' + (ready ? 'var(--primary)' : 'var(--status-warning)') + ';text-align:center">' + (ready ? 'Background running is ready. Bots can stay online with the screen off.' : 'Some limits are still active. Bots may pause when the screen is off.') + '</p><div class="row gap-sm"><button class="btn secondary grow" data-action="perm-recheck">Try again</button><button class="btn primary grow-2" data-action="perm-continue">' + (ready ? 'Continue' : 'Continue anyway') + '</button></div></footer></div>';
}

function closeModal() {
  const modal = state.modal;
  if (modal && modal.type === 'telemetry') state.telemetry = null;
  state.modal = null;
  render();
}

function renderScriptDetailModal(id) {
  const entry = scriptById(id);
  if (!entry) return '';
  const favorites = (state.data && state.data.favorites) || [];
  const fav = favorites.includes(entry.id);
  const row = (k, v) => '<div class="kv"><span class="k">' + esc(k) + '</span><span class="v">' + esc(v) + '</span></div>';
  return '<div class="modal-backdrop" data-backdrop="true"><div class="modal sheet script-detail-modal"><div class="modal-head"><div class="modal-title-wrap"><span class="icon-box primary">' + icon('file') + '</span><div class="stack" style="gap:1px"><h2>' + esc(entry.name) + '</h2><span class="script-path">' + esc(entry.path) + '</span></div></div><button class="icon-btn" data-action="close-modal">' + icon('x') + '</button></div><div class="modal-body stack" style="gap:14px"><div class="row gap-xs wrap"><span class="badge muted">' + esc(entry.category) + '</span><span class="badge secondary">' + esc(entry.party || 'Solo') + '</span>' + (entry.launcher ? '<span class="badge warn">Launcher</span>' : '') + (entry.needsConfig ? '<span class="badge muted">Needs config</span>' : '') + (entry.slavery ? '<span class="badge secondary">Slavery managed</span>' : '') + (fav ? '<span class="badge warn">Favorite</span>' : '') + '</div><p class="pre-wrap">' + esc(entry.description) + '</p><div class="kv-grid">' + row('Module', entry.id) + row('Category', entry.category) + row('Party', entry.party || 'Solo') + row('Config', entry.needsConfig ? 'Required' : 'Not required') + '</div>' + (entry.slavery ? '<div class="banner">' + icon('info', 'sm') + '<span>Slavery Slave is configured and launched only from the Slavery workspace.</span></div>' : '') + '</div><div class="modal-foot"><button class="btn ghost" data-action="script-favorite" data-id="' + esc(entry.id) + '">' + icon('star', 'sm') + (fav ? 'Unfavorite' : 'Favorite') + '</button><button class="btn secondary" data-action="copy-text" data-text="' + esc(entry.path || entry.id) + '">' + icon('copy', 'sm') + 'Copy path</button><button class="btn primary" data-action="use-script" data-id="' + esc(entry.id) + '">' + icon(entry.slavery ? 'users' : 'play', 'sm') + (entry.slavery ? 'Open Slavery' : 'Use in new tab') + '</button></div></div></div>';
}

function renderInfoModal(modal) {
  return '<div class="modal-backdrop" data-backdrop="true"><div class="modal small"><div class="modal-head"><div class="modal-title-wrap">' + icon(modal.icon || 'info') + '<h2>' + esc(modal.title || 'Notice') + '</h2></div></div><div class="modal-body"><p class="muted pre-wrap">' + esc(modal.message || '') + '</p></div><div class="modal-foot"><button class="btn ghost" data-action="close-modal">Close</button>' + (modal.actionLabel ? '<button class="btn primary" data-action="modal-info-action" data-nav="' + esc(modal.actionData || '') + '">' + esc(modal.actionLabel) + '</button>' : '') + '</div></div></div>';
}

function renderResetModal() {
  const ok = String(state.resetConfirmText || '').trim().toUpperCase() === 'RESET';
  return '<div class="modal-backdrop" data-backdrop="true"><div class="modal small"><div class="modal-head"><div class="modal-title-wrap">' + icon('alert') + '<h2>Reset app</h2></div><button class="icon-btn" data-action="close-modal">' + icon('x') + '</button></div><div class="modal-body stack" style="gap:12px"><p class="muted">This clears all profiles, settings, Slavery groups, favorites, local preferences, and downloaded scripts. This cannot be undone.</p><div class="field"><label>Type RESET to confirm</label><input class="input" id="reset-confirm-text" data-focus="reset-confirm-text" data-model="resetConfirmText" data-rerender="true" value="' + esc(state.resetConfirmText) + '" placeholder="RESET" autocapitalize="characters" autocomplete="off"></div></div><div class="modal-foot"><button class="btn ghost" data-action="close-modal">Cancel</button><button class="btn danger solid" data-action="reset-confirm" ' + (ok ? '' : 'disabled') + '>Reset app</button></div></div></div>';
}

function renderLicensesModal() {
  return '<div class="modal-backdrop" data-backdrop="true"><div class="modal small"><div class="modal-head"><div class="modal-title-wrap">' + icon('file') + '<h2>Licenses &amp; notices</h2></div><button class="icon-btn" data-action="close-modal">' + icon('x') + '</button></div><div class="modal-body stack" style="gap:10px"><p class="helper">AQW Bot Console is an unofficial client for the AQW Python engine. Not affiliated with or endorsed by Artix Entertainment.</p><p class="helper">The bundled UI is plain HTML, CSS, and JavaScript with no external fonts, CDNs, or frameworks.</p><p class="helper">Third-party Python packages already required by the engine: colorama, requests, bottle, Pillow. Scripts fetched from GitHub remain subject to their repository license.</p></div><div class="modal-foot"><button class="btn primary" data-action="close-modal">Close</button></div></div></div>';
}

function renderModal() {
  const modal = state.modal;
  if (!modal) return '';
  if (modal.type === 'resource') return renderResourceModal();
  if (modal.type === 'telemetry') {
    if (!state.telemetry) return '';
    return state.telemetry.kind === 'auras' ? renderAurasTelemetry(state.telemetry, findTab(state.telemetry.tabId)) : renderItemsTelemetry(state.telemetry, findTab(state.telemetry.tabId));
  }
  if (modal.type === 'script-picker') return renderScriptPickerModal();
  if (modal.type === 'script-detail') return renderScriptDetailModal(modal.id);
  if (modal.type === 'info') return renderInfoModal(modal);
  if (modal.type === 'reset') return renderResetModal();
  if (modal.type === 'licenses') return renderLicensesModal();
  return '';
}

function markDirtyForPath(path) {
  const p = String(path || '');
  if (p.indexOf('editorProfile.draft') === 0 && state.editorProfile) state.editorProfile.dirty = JSON.stringify(state.editorProfile.draft) !== JSON.stringify(state.editorProfile.original);
  if (p.indexOf('editorGroup.draft') === 0 && state.editorGroup) state.editorGroup.dirty = JSON.stringify(state.editorGroup.draft) !== JSON.stringify(state.editorGroup.original);
  if (p.indexOf('editorSlave.draft') === 0 && state.editorSlave) state.editorSlave.dirty = JSON.stringify(state.editorSlave.draft) !== JSON.stringify(state.editorSlave.original);
}

function addChipValue(path, raw) {
  const values = String(raw || '').split(',').map(v => v.trim()).filter(Boolean);
  if (!values.length) return;
  const isSkills = path.endsWith('.skills');
  if (isSkills && values.some(v => !/^[1-5]$/.test(v))) {
    toast('Skill slots must be numbers 1–5.', 'error');
    return;
  }
  const cur = getPath(state, path);
  const arr = Array.isArray(cur) ? cur.slice() : String(cur || '').split(',').map(v => v.trim()).filter(Boolean);
  values.forEach(v => { if (!arr.includes(v)) arr.push(v); });
  if (Array.isArray(cur)) setPath(state, path, arr);
  else setPath(state, path, arr.join(isSkills ? ',' : ', '));
  state.chipDrafts[path] = '';
  markDirtyForPath(path);
  render();
}

function removeChipValue(path, index) {
  const cur = getPath(state, path);
  const arr = Array.isArray(cur) ? cur.slice() : String(cur || '').split(',').map(v => v.trim()).filter(Boolean);
  arr.splice(index, 1);
  const isSkills = path.endsWith('.skills');
  if (Array.isArray(cur)) setPath(state, path, arr);
  else setPath(state, path, arr.join(isSkills ? ',' : ', '));
  markDirtyForPath(path);
  render();
}

function downloadFile(name, text, type) {
  const blob = new Blob([String(text || '')], { type: type || 'text/plain;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = name;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

async function updateSetting(key, value) {
  try {
    const res = await api('/api/settings', { method: 'PUT', body: { [key]: value } });
    if (res && res.settings && state.data) state.data.settings = res.settings;
    await refreshState();
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function tabAction(id, op) {
  try {
    await api('/api/tabs/' + encodeURIComponent(id) + '/' + op, { method: 'POST' });
    await refreshState();
    const labels = { start: 'Tab starting', stop: 'Stopping tab', restart: 'Restarting tab', pause: 'Tab paused', resume: 'Tab resumed' };
    if (labels[op]) toast(labels[op], 'success');
  } catch (err) {
    toast(err.message, 'error');
  }
}

function closeTab(id) {
  const tab = findTab(id);
  if (!tab) return;
  const doClose = async () => {
    try {
      await api('/api/tabs/' + encodeURIComponent(id), { method: 'DELETE' });
      if (state.activeTabId === id) {
        state.activeTabId = '';
        savedSet('aqw_active_tab', '');
      }
      if (state.logs.tabId === id) state.logs = { tabId: '', lines: [], lastSeq: 0, generation: 0, count: 0, truncated: false, reset: false, loading: false };
      await refreshState();
      toast('Tab closed', 'success');
    } catch (err) {
      toast(err.message, 'error');
    }
  };
  if (isActiveStatus(tab.status)) {
    askConfirm({
      title: 'Close active tab?',
      message: 'Stop “' + (tab.username || tab.name || 'this tab') + '” and close it?',
      confirmLabel: 'Stop & Close',
      danger: true,
      onConfirm: doClose
    });
  } else {
    doClose();
  }
}

async function clearTabLog(id) {
  try {
    await api('/api/tabs/' + encodeURIComponent(id) + '/clear-log', { method: 'POST' });
    if (state.logs.tabId === id) {
      state.logs.lines = [];
      state.logs.lastSeq = 0;
      state.logs.count = 0;
      state.logs.truncated = false;
    }
    if (id === state.activeTabId && state.route.name === 'tabs') await refreshLogs(true);
    render();
    toast('Log cleared', 'success');
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function fetchLogText(tabId) {
  try {
    const data = await api('/api/logs?tab=' + encodeURIComponent(tabId) + '&after=0');
    return (data.lines || []).map(line => line.time + ' ' + String(line.level || 'INFO').toUpperCase() + ' ' + line.text).join('\n');
  } catch (err) {
    return '';
  }
}

async function syncNativePermissions(forceRender) {
  if (!state.data || !state.data.app || !state.data.app.native) return false;
  try {
    const res = await api('/api/native/permissions');
    if (res.native && res.permissions) {
      updatePermissions({
        notifications: Boolean(res.permissions.notifications),
        battery: Boolean(res.permissions.battery),
        oem: res.permissions.oem == null ? state.permissions.oem : Boolean(res.permissions.oem)
      });
      if (forceRender) render();
      return true;
    }
  } catch (err) {}
  return false;
}

function openPermissions(returnView) {
  state.permissionsReturn = { type: 'return', returnView: returnView || (state.route.name === 'tabs' || state.nav === 'tabs' ? 'tabs' : state.nav) };
  state.route = { name: 'permissions', params: {} };
  state.menu = null;
  render();
  syncNativePermissions(true);
}

function returnFromPermissions() {
  const ret = state.permissionsReturn;
  state.permissionsReturn = null;
  if (ret && ret.type === 'onboarding') {
    state.route = { name: 'onboarding', params: {} };
    state.nav = 'onboarding';
    render();
    return;
  }
  const view = ret && ret.returnView ? ret.returnView : (state.nav === 'onboarding' ? 'tabs' : state.nav);
  state.nav = view === 'permissions' ? 'tabs' : view;
  state.route = { name: state.nav, params: {} };
  render();
}

function closeProfileEditor() {
  const editor = state.editorProfile;
  const rr = editor ? editor.returnRoute : 'profiles';
  state.editorProfile = null;
  if (rr === 'onboarding') {
    state.route = { name: 'onboarding', params: {} };
    state.nav = 'onboarding';
  } else if (rr === 'wizard') {
    state.route = { name: 'wizard', params: {} };
  } else {
    state.nav = rr || 'profiles';
    state.route = { name: state.nav, params: {} };
  }
  render();
}

function closeGroupEditor() {
  state.editorGroup = null;
  state.editorSlave = null;
  state.nav = 'slavery';
  state.route = { name: 'slavery', params: {} };
  render();
}

function closeSlaveEditor() {
  const editor = state.editorSlave;
  const context = editor ? editor.context : 'standalone';
  state.editorSlave = null;
  if (context === 'group' && state.editorGroup) {
    state.route = { name: 'group-editor', params: {} };
    render();
  } else {
    state.nav = 'slavery';
    state.route = { name: 'slavery', params: {} };
    render();
  }
}

function requestCloseProfileEditor() {
  const editor = state.editorProfile;
  if (!editor) return;
  if (editor.dirty) {
    askConfirm({ title: 'Discard changes?', message: 'Unsaved profile changes will be lost.', confirmLabel: 'Discard', danger: true, onConfirm: closeProfileEditor });
  } else closeProfileEditor();
}

function requestCloseGroupEditor() {
  const editor = state.editorGroup;
  if (!editor) return;
  if (editor.dirty) {
    askConfirm({ title: 'Discard changes?', message: 'Unsaved slavery group changes will be lost.', confirmLabel: 'Discard', danger: true, onConfirm: closeGroupEditor });
  } else closeGroupEditor();
}

function requestCloseSlaveEditor() {
  const editor = state.editorSlave;
  if (!editor) return;
  if (editor.dirty) {
    askConfirm({ title: 'Discard changes?', message: 'Unsaved slave changes will be lost.', confirmLabel: 'Discard', danger: true, onConfirm: closeSlaveEditor });
  } else closeSlaveEditor();
}

async function saveProfileEditor() {
  const editor = state.editorProfile;
  if (!editor) return;
  const d = editor.draft;
  const errors = {};
  if (!String(d.username || '').trim()) errors.username = 'Username is required.';
  if (!String(d.password || '')) errors.password = 'Password is required.';
  if (!String(d.server || '').trim()) errors.server = 'Server is required.';
  const room = Number(d.room);
  if (!Number.isFinite(room) || room <= 0) errors.room = 'Room must be a number greater than 0.';
  if (!String(d.script || '').trim()) errors.script = 'Choose a script.';
  if (d.autoRestart) {
    const delay = Number(d.autoRestartDelay);
    if (!Number.isFinite(delay) || delay <= 0) errors.autoRestartDelay = 'Restart delay must be positive.';
    const max = Number(d.autoRestartMax);
    if (!Number.isFinite(max) || max < 0) errors.autoRestartMax = 'Max attempts must be 0 or more.';
  }
  const delayVal = Number(d.cmdDelay);
  if (!Number.isFinite(delayVal) || delayVal < 100) errors.cmdDelay = 'Command delay must be at least 100 ms.';
  let parsedConfig = {};
  try {
    parsedConfig = JSON.parse(String(d.scriptConfig || '{}'));
    if (!parsedConfig || typeof parsedConfig !== 'object' || Array.isArray(parsedConfig)) throw new Error('not object');
  } catch (err) {
    errors.scriptConfig = 'Enter a valid JSON object.';
  }
  if (Object.keys(errors).length) {
    editor.errors = errors;
    toast(Object.values(errors)[0], 'error');
    render();
    return;
  }
  const body = clone(d);
  delete body.id;
  if (!String(body.name || '').trim()) body.name = String(body.username).trim();
  body.room = room;
  body.autoRestartDelay = Number(body.autoRestartDelay);
  body.autoRestartMax = Number(body.autoRestartMax);
  body.cmdDelay = delayVal;
  body.scriptConfig = JSON.stringify(parsedConfig, null, 2);
  body.whitelist = Array.isArray(body.whitelist) ? body.whitelist : [];
  body.slaves = Array.isArray(body.slaves) ? body.slaves : [];
  try {
    const res = editor.id ? await api('/api/profiles/' + encodeURIComponent(editor.id), { method: 'PUT', body }) : await api('/api/profiles', { method: 'POST', body });
    const savedId = (res.profile && res.profile.id) || editor.id;
    const rr = editor.returnRoute;
    const saved = res.profile || body;
    const fromTabId = editor.fromTabId;
    if (fromTabId && saved.script) {
      try {
        await api('/api/tabs/' + encodeURIComponent(fromTabId) + '/config', { method: 'PUT', body: { scriptId: saved.script, profile: saved } });
      } catch (tabErr) {
        toast('Profile saved, but tab update failed: ' + tabErr.message, 'warn');
      }
    }
    await refreshState();
    state.editorProfile = null;
    if (rr === 'onboarding') {
      state.route = { name: 'onboarding', params: {} };
      state.nav = 'onboarding';
    } else if (rr === 'wizard') {
      state.route = { name: 'wizard', params: {} };
      if (state.wizard) {
        if (!state.wizard.profileId) state.wizard.profileId = savedId;
        if (!state.wizard.scriptId && saved.script) state.wizard.scriptId = saved.script;
      }
    } else {
      state.nav = rr || 'profiles';
      state.route = { name: state.nav, params: {} };
    }
    toast('Profile saved', 'success');
    render();
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function saveGroupEditor() {
  const editor = state.editorGroup;
  if (!editor) return;
  const g = editor.draft;
  const errors = validateGroupDraft(g);
  if (Object.keys(errors).length) {
    editor.errors = errors;
    toast(Object.values(errors)[0], 'error');
    render();
    return;
  }
  const body = clone(g);
  delete body.id;
  body.room = Number(body.room);
  body.autoRestartDelay = Number(body.autoRestartDelay);
  body.autoRestartMax = Number(body.autoRestartMax);
  body.targetsPriority = Array.isArray(body.targetsPriority) ? body.targetsPriority.join(', ') : String(body.targetsPriority || '');
  body.whitelist = Array.isArray(body.whitelist) ? body.whitelist : [];
  body.lockedZones = Array.isArray(body.lockedZones) ? body.lockedZones : [];
  body.slaves = (body.slaves || []).map(s => Object.assign({}, s, { hpThreshold: Number(s.hpThreshold) || 0, mpThreshold: Number(s.mpThreshold) || 0 }));
  try {
    const res = editor.id ? await api('/api/slavery/groups/' + encodeURIComponent(editor.id), { method: 'PUT', body }) : await api('/api/slavery/groups', { method: 'POST', body });
    const savedId = (res.group && res.group.id) || editor.id;
    state.editorGroup = null;
    state.activeGroupId = savedId;
    savedSet('aqw_active_group', savedId);
    await refreshState();
    initSelectedSlaves();
    toast('Slavery group saved', 'success');
    state.nav = 'slavery';
    state.route = { name: 'slavery', params: {} };
    render();
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function saveSlaveEditor() {
  const editor = state.editorSlave;
  if (!editor) return;
  const s = editor.draft;
  let group;
  if (editor.context === 'group' && state.editorGroup) group = state.editorGroup.draft;
  else group = (state.data.slaveryGroups || []).find(g => g.id === editor.groupId);
  if (!group) {
    toast('Slavery group not found', 'error');
    return;
  }
  if (!s.overrides) s.overrides = { followPlayer: '', server: '', room: '' };
  const errors = validateSlaveDraft(s, group);
  if (Object.keys(errors).length) {
    editor.errors = errors;
    toast(Object.values(errors)[0], 'error');
    render();
    return;
  }
  const cleaned = clone(s);
  cleaned.hpThreshold = Number(cleaned.hpThreshold) || 0;
  cleaned.mpThreshold = Number(cleaned.mpThreshold) || 0;
  cleaned.skills = String(cleaned.skills || '1,2,3,4');
  cleaned.overrides = {
    followPlayer: String((cleaned.overrides || {}).followPlayer || '').trim(),
    server: String((cleaned.overrides || {}).server || '').trim(),
    room: String((cleaned.overrides || {}).room || '').trim()
  };
  if (editor.context === 'group' && state.editorGroup) {
    const draft = state.editorGroup.draft;
    if (!Array.isArray(draft.slaves)) draft.slaves = [];
    if (editor.slaveIndex >= 0 && draft.slaves[editor.slaveIndex]) draft.slaves[editor.slaveIndex] = cleaned;
    else draft.slaves.push(cleaned);
    state.editorGroup.dirty = JSON.stringify(draft) !== JSON.stringify(state.editorGroup.original);
    state.editorSlave = null;
    state.route = { name: 'group-editor', params: {} };
    render();
    return;
  }
  const body = clone(group);
  delete body.id;
  if (Array.isArray(body.targetsPriority)) body.targetsPriority = body.targetsPriority.join(', ');
  if (!Array.isArray(body.whitelist)) body.whitelist = [];
  if (!Array.isArray(body.lockedZones)) body.lockedZones = [];
  const slaves = Array.isArray(body.slaves) ? body.slaves.slice() : [];
  const idx = slaves.findIndex(x => x.id === cleaned.id);
  if (idx >= 0) slaves[idx] = cleaned;
  else slaves.push(cleaned);
  body.slaves = slaves;
  body.room = Number(body.room);
  try {
    await api('/api/slavery/groups/' + encodeURIComponent(group.id), { method: 'PUT', body });
    state.editorSlave = null;
    state.activeGroupId = group.id;
    savedSet('aqw_active_group', group.id);
    await refreshState();
    initSelectedSlaves();
    state.nav = 'slavery';
    state.route = { name: 'slavery', params: {} };
    toast('Slave saved', 'success');
    render();
  } catch (err) {
    toast(err.message, 'error');
  }
}

function deleteStandaloneSlave() {
  const editor = state.editorSlave;
  if (!editor) return;
  const group = (state.data.slaveryGroups || []).find(g => g.id === editor.groupId);
  if (!group) return;
  askConfirm({
    title: 'Delete slave?',
    message: 'Remove “' + (editor.draft.username || 'this slave') + '” from “' + (group.name || 'group') + '”? Any open tab for this slave will be closed.',
    confirmLabel: 'Delete slave',
    danger: true,
    onConfirm: async () => {
      const body = clone(group);
      delete body.id;
      if (Array.isArray(body.targetsPriority)) body.targetsPriority = body.targetsPriority.join(', ');
      body.slaves = (body.slaves || []).filter(x => x.id !== editor.slaveId);
      try {
        await api('/api/slavery/groups/' + encodeURIComponent(group.id), { method: 'PUT', body });
        state.editorSlave = null;
        await refreshState();
        state.nav = 'slavery';
        state.route = { name: 'slavery', params: {} };
        toast('Slave removed', 'success');
        render();
      } catch (err) {
        toast(err.message, 'error');
      }
    }
  });
}

async function performReset() {
  try {
    await api('/api/reset', { method: 'POST' });
    ['aqw_onboarded', 'aqw_permissions', 'aqw_view', 'aqw_active_tab', 'aqw_active_group', 'aqw_servers'].forEach(key => {
      try { localStorage.removeItem(key); } catch (err) {}
    });
    state.activeTabId = '';
    state.activeGroupId = '';
    state.selectedSlaves = {};
    state.expandedPanels = {};
    state.logs = { tabId: '', lines: [], lastSeq: 0, generation: 0, count: 0, truncated: false, reset: false, loading: false };
    state.modal = null;
    state.menu = null;
    state.confirm = null;
    state.telemetry = null;
    state.editorProfile = null;
    state.editorGroup = null;
    state.editorSlave = null;
    state.wizard = null;
    state.resetConfirmText = '';
    state.nav = 'onboarding';
    state.route = { name: 'onboarding', params: {} };
    state.scriptsLoaded = false;
    state.updateSeen = '';
    state.permissions = { notifications: true, battery: false, oem: true };
    state.onboardingAccepted = false;
    state.onboardingScriptsSkipped = false;
    state.backgroundDismissed = false;
    await refreshState();
    toast('App data reset', 'success');
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function handleAction(action, el, event) {
  if (!action) return;
  const data = el.dataset || {};
  if (action === 'menu-action') {
    const actual = data.menuAction;
    state.menu = null;
    if (actual) return handleAction(actual, el, event);
    render();
    return;
  }
  switch (action) {
    case 'nav':
      go(data.view || 'tabs');
      break;
    case 'route-back':
      if (state.route.name === 'wizard') {
        if (state.wizard && state.wizard.step > 1) {
          state.wizard.step -= 1;
          render();
        } else {
          state.wizard = null;
          go('tabs');
        }
      } else if (state.route.name === 'profile-editor') requestCloseProfileEditor();
      else if (state.route.name === 'group-editor') requestCloseGroupEditor();
      else if (state.route.name === 'slave-editor') requestCloseSlaveEditor();
      else go(state.nav);
      break;
    case 'close-modal':
      closeModal();
      break;
    case 'close-menu':
      state.menu = null;
      render();
      break;
    case 'toast-close':
      state.toasts = state.toasts.filter(t => String(t.id) !== String(data.id));
      render();
      break;
    case 'confirm-yes': {
      const c = state.confirm;
      state.confirm = null;
      render();
      if (c && typeof c.onConfirm === 'function') {
        try {
          await c.onConfirm();
        } catch (err) {
          toast(err.message, 'error');
        }
      }
      break;
    }
    case 'confirm-no':
      state.confirm = null;
      render();
      break;
    case 'open-resource':
      state.modal = { type: 'resource' };
      render();
      break;
    case 'tab-add':
      initWizard('', '');
      break;
    case 'tab-select':
      state.activeTabId = data.id;
      savedSet('aqw_active_tab', state.activeTabId);
      state.logUi = { filter: 'all', search: '', searchOpen: false, filtersOpen: true, follow: true, tailPaused: false };
      render();
      ensureLogs(true);
      break;
    case 'tab-close':
      closeTab(data.id);
      break;
    case 'tab-action':
      await tabAction(data.id, data.op);
      break;
    case 'tab-menu':
      state.menu = { type: 'tab', id: data.id };
      render();
      break;
    case 'close-tab':
    case 'close-tab-menu':
      closeTab(data.tabId || data.id);
      break;
    case 'duplicate-tab': {
      const tab = findTab(data.tabId);
      state.menu = null;
      if (!tab) break;
      if (tab.slavery) {
        toast('Slavery tabs are launched from the Slavery workspace.', 'warn');
        render();
        break;
      }
      try {
        const res = await api('/api/tabs', { method: 'POST', body: { profileId: tab.profileId, scriptId: tab.scriptId, overrides: { server: (tab.profile || {}).server, room: (tab.profile || {}).room, farmClass: (tab.profile || {}).farmClass, soloClass: (tab.profile || {}).soloClass }, start: false } });
        await refreshState();
        if (res.tab) {
          state.activeTabId = res.tab.id;
          savedSet('aqw_active_tab', state.activeTabId);
        }
        toast('Tab duplicated', 'success');
        render();
      } catch (err) {
        toast(err.message, 'error');
      }
      break;
    }
    case 'save-tab-as-profile': {
      const tab = findTab(data.tabId);
      state.menu = null;
      if (!tab) break;
      const body = clone(tab.profile || {});
      delete body.id;
      body.name = ((body.name || body.username || tab.username || 'Profile') + ' copy').trim();
      try {
        await api('/api/profiles', { method: 'POST', body });
        await refreshState();
        toast('Saved as profile', 'success');
      } catch (err) {
        toast(err.message, 'error');
      }
      break;
    }
    case 'edit-profile-from-tab': {
      const tab = findTab(data.tabId);
      state.menu = null;
      if (tab) openProfileEditor(tab.profileId, { returnRoute: state.nav, fromTabId: tab.id });
      break;
    }
    case 'edit-slave-from-tab': {
      const tab = findTab(data.tabId);
      state.menu = null;
      if (tab && tab.slavery) openSlaveEditor(tab.slavery.groupId, tab.slavery.slaveId, 'standalone');
      break;
    }
    case 'open-group-from-tab': {
      state.menu = null;
      if (data.groupId) {
        state.activeGroupId = data.groupId;
        savedSet('aqw_active_group', data.groupId);
      }
      go('slavery');
      break;
    }
    case 'edit-config': {
      const tab = findTab(data.id);
      if (!tab) break;
      if (tab.slavery) openSlaveEditor(tab.slavery.groupId, tab.slavery.slaveId, 'standalone');
      else openProfileEditor(tab.profileId, { returnRoute: state.nav, fromTabId: tab.id });
      break;
    }
    case 'open-tab': {
      const tab = findTab(data.id);
      if (!tab) break;
      state.activeTabId = tab.id;
      savedSet('aqw_active_tab', tab.id);
      go('tabs');
      break;
    }
    case 'dismiss-banner':
      state.bannerDismissed = true;
      render();
      break;
    case 'open-permissions':
      openPermissions(data.return || state.nav);
      break;
    case 'scroll-log': {
      state.logUi.follow = true;
      state.logUi.tailPaused = false;
      render();
      setTimeout(() => {
        const shell = document.getElementById('log-shell');
        if (shell && shell.scrollIntoView) shell.scrollIntoView({ behavior: 'smooth', block: 'start' });
        const vp = document.getElementById('log-viewport');
        if (vp) vp.scrollTop = vp.scrollHeight;
      }, 50);
      break;
    }
    case 'toggle-panel': {
      const tabId = data.tab;
      const panel = data.panel;
      state.expandedPanels[tabId] = state.expandedPanels[tabId] === panel ? '' : panel;
      render();
      break;
    }
    case 'monster-filter':
      state.monsterFilter[data.tab] = data.value;
      render();
      break;
    case 'open-telemetry':
      if (state.activeTabId) openTelemetry(state.activeTabId, data.kind);
      break;
    case 'open-telemetry-for':
      openTelemetry(data.tabId, data.kind);
      break;
    case 'open-auras-monster':
      openTelemetry(data.tab, 'auras', { scope: 'monsters', monsterId: data.monsterId });
      break;
    case 'telemetry-toggle-row':
      if (state.telemetry) {
        state.telemetry.expanded[data.key] = !state.telemetry.expanded[data.key];
        render();
      }
      break;
    case 'telemetry-filter':
      if (state.telemetry) {
        state.telemetry.filter = data.value || 'All';
        render();
      }
      break;
    case 'telemetry-scope':
      if (state.telemetry) {
        state.telemetry.scope = data.value === 'monsters' ? 'monsters' : 'self';
        state.telemetry.sort = state.telemetry.scope === 'self' ? 'expiring' : 'name';
        render();
      }
      break;
    case 'telemetry-aura-sort':
      if (state.telemetry) {
        state.telemetry.sort = data.value || 'expiring';
        render();
      }
      break;
    case 'telemetry-clear-search':
      if (state.telemetry) {
        state.telemetry.search = '';
        render();
        setTimeout(() => { const input = document.getElementById('telemetry-search'); if (input) input.focus(); }, 20);
      }
      break;
    case 'telemetry-clear-filters':
      if (state.telemetry) {
        state.telemetry.search = '';
        state.telemetry.filter = 'All';
        render();
      }
      break;
    case 'telemetry-refresh':
      fetchTelemetry(true);
      break;
    case 'telemetry-show-more':
      if (state.telemetry) {
        state.telemetry.limit = (Number(state.telemetry.limit) || ITEM_PAGE_SIZE) + (state.telemetry.kind === 'auras' && state.telemetry.scope === 'monsters' ? 30 : 100);
        render();
      }
      break;
    case 'telemetry-copy': {
      const text = telemetryCopyText();
      if (!text) {
        toast('No visible items to copy', 'warn');
        break;
      }
      copyText(text);
      if (state.telemetry) state.telemetry.copied = true;
      break;
    }
    case 'log-toggle-search': {
      state.logUi.searchOpen = !state.logUi.searchOpen;
      render();
      if (state.logUi.searchOpen) setTimeout(() => { const input = document.getElementById('log-search'); if (input) input.focus(); }, 20);
      break;
    }
    case 'log-toggle-filters':
      state.logUi.filtersOpen = !state.logUi.filtersOpen;
      render();
      break;
    case 'log-toggle-tail':
      state.logUi.tailPaused = !state.logUi.tailPaused;
      if (!state.logUi.tailPaused) state.logUi.follow = true;
      render();
      if (!state.logUi.tailPaused) {
        const vp = document.getElementById('log-viewport');
        if (vp) vp.scrollTop = vp.scrollHeight;
      }
      break;
    case 'log-filter':
      state.logUi.filter = data.level || 'all';
      render();
      break;
    case 'clear-log-search':
      state.logUi.search = '';
      render();
      setTimeout(() => { const input = document.getElementById('log-search'); if (input) input.focus(); }, 20);
      break;
    case 'log-reset-filters':
      state.logUi.filter = 'all';
      state.logUi.search = '';
      render();
      break;
    case 'log-jump': {
      state.logUi.follow = true;
      state.logUi.tailPaused = false;
      render();
      const vp = document.getElementById('log-viewport');
      if (vp) vp.scrollTop = vp.scrollHeight;
      break;
    }
    case 'log-copy': {
      const text = (state.logs.lines || []).map(line => line.time + ' ' + String(line.level || 'INFO').toUpperCase() + ' ' + line.text).join('\n');
      copyText(text || 'No log lines yet.');
      break;
    }
    case 'log-export': {
      const tab = activeTab();
      const text = (state.logs.lines || []).map(line => line.time + ' ' + String(line.level || 'INFO').toUpperCase() + ' ' + line.text).join('\n');
      downloadFile((tab ? (tab.username || 'tab') : 'tab') + '-log.txt', text || '');
      toast('Log exported', 'success');
      break;
    }
    case 'log-clear':
      if (state.activeTabId) clearTabLog(state.activeTabId);
      break;
    case 'clear-tab-log':
      clearTabLog(data.tabId);
      break;
    case 'copy-tab-log': {
      fetchLogText(data.tabId).then(text => copyText(text || 'No log lines yet.'));
      break;
    }
    case 'copy-text':
      copyText(data.text || '');
      break;
    case 'group-new':
      openGroupEditor('');
      break;
    case 'group-select':
      state.activeGroupId = data.id;
      savedSet('aqw_active_group', data.id);
      render();
      break;
    case 'group-menu':
      if (activeGroup()) {
        state.menu = { type: 'group', id: activeGroup().id };
        render();
      }
      break;
    case 'group-edit':
      openGroupEditor(data.id || data.groupId || (activeGroup() ? activeGroup().id : ''));
      break;
    case 'group-duplicate': {
      state.menu = null;
      const group = (state.data.slaveryGroups || []).find(g => g.id === data.groupId) || activeGroup();
      if (!group) break;
      const body = clone(group);
      delete body.id;
      body.name = ((body.name || 'Slavery group') + ' copy').trim();
      try {
        const res = await api('/api/slavery/groups', { method: 'POST', body });
        if (res.group) {
          state.activeGroupId = res.group.id;
          savedSet('aqw_active_group', res.group.id);
        }
        await refreshState();
        initSelectedSlaves();
        toast('Group duplicated', 'success');
        render();
      } catch (err) {
        toast(err.message, 'error');
      }
      break;
    }
    case 'group-delete': {
      state.menu = null;
      const group = (state.data.slaveryGroups || []).find(g => g.id === data.groupId) || activeGroup();
      if (!group) break;
      askConfirm({
        title: 'Delete slavery group?',
        message: 'Delete “' + (group.name || 'Slavery group') + '” and close any open slave tabs for it? Profiles are not deleted.',
        confirmLabel: 'Delete group',
        danger: true,
        onConfirm: async () => {
          try {
            await api('/api/slavery/groups/' + encodeURIComponent(group.id), { method: 'DELETE' });
            if (state.activeGroupId === group.id) {
              state.activeGroupId = '';
              savedSet('aqw_active_group', '');
            }
            await refreshState();
            toast('Slavery group deleted', 'success');
          } catch (err) {
            toast(err.message, 'error');
          }
        }
      });
      break;
    }
    case 'group-cancel':
      requestCloseGroupEditor();
      break;
    case 'group-save':
      await saveGroupEditor();
      break;
    case 'group-add-slave':
      if (state.editorGroup) openSlaveEditor(state.editorGroup.id || '', '', 'group');
      break;
    case 'group-slave-edit':
      if (state.editorGroup) openSlaveEditor(state.editorGroup.id || '', data.slave, 'group');
      break;
    case 'group-slave-remove': {
      if (!state.editorGroup) break;
      const idx = Number(data.index);
      const removed = state.editorGroup.draft.slaves.splice(idx, 1);
      state.editorGroup.dirty = JSON.stringify(state.editorGroup.draft) !== JSON.stringify(state.editorGroup.original);
      state.editorGroup.errors = {};
      render();
      if (removed && removed[0]) toast('Slave removed from draft', 'info');
      break;
    }
    case 'group-slave-up': {
      if (!state.editorGroup) break;
      const idx = Number(data.index);
      const arr = state.editorGroup.draft.slaves;
      if (idx > 0) {
        const tmp = arr[idx - 1];
        arr[idx - 1] = arr[idx];
        arr[idx] = tmp;
        state.editorGroup.dirty = true;
        render();
      }
      break;
    }
    case 'group-slave-down': {
      if (!state.editorGroup) break;
      const idx = Number(data.index);
      const arr = state.editorGroup.draft.slaves;
      if (idx >= 0 && idx < arr.length - 1) {
        const tmp = arr[idx + 1];
        arr[idx + 1] = arr[idx];
        arr[idx] = tmp;
        state.editorGroup.dirty = true;
        render();
      }
      break;
    }
    case 'restore-locked-zones':
      if (state.editorGroup) {
        state.editorGroup.draft.lockedZones = LOCKED_ZONE_DEFAULTS.slice();
        state.editorGroup.dirty = true;
        state.editorGroup.errors = {};
        render();
      }
      break;
    case 'toggle-group-field':
      if (state.editorGroup) {
        const field = data.field;
        state.editorGroup.draft[field] = !state.editorGroup.draft[field];
        state.editorGroup.dirty = true;
        state.editorGroup.errors = {};
        render();
      }
      break;
    case 'fetch-servers': {
      if (!state.editorGroup) break;
      const editor = state.editorGroup;
      const masterUsername = String(editor.draft.masterPlayer || '').trim();
      const profile = (state.data.profiles || []).find(p => String(p.username || '').trim().toLowerCase() === masterUsername.toLowerCase());
      if (!profile) {
        editor.serverError = 'Add a saved profile for the master account to fetch servers.';
        editor.serverMessage = '';
        render();
        break;
      }
      editor.serverLoading = true;
      editor.serverError = '';
      editor.serverMessage = '';
      render();
      try {
        const res = await api('/api/servers', { method: 'POST', body: { username: profile.username, password: profile.password } });
        const servers = res.servers || [];
        if (servers.length) {
          state.servers = servers;
          saveJson('aqw_servers', servers);
        }
        state.editorGroup.serverMessage = 'Fetched ' + servers.length + ' servers';
        state.editorGroup.serverLoading = false;
        render();
      } catch (err) {
        if (state.editorGroup) {
          state.editorGroup.serverLoading = false;
          state.editorGroup.serverError = err.message;
          render();
        }
      }
      break;
    }
    case 'slave-select-toggle': {
      const group = activeGroup();
      if (!group) break;
      const ids = selectedSlaveIds(group).slice();
      const idx = ids.indexOf(data.slave);
      if (idx >= 0) ids.splice(idx, 1);
      else ids.push(data.slave);
      state.selectedSlaves[group.id] = ids;
      render();
      break;
    }
    case 'select-all-slaves': {
      const group = activeGroup();
      if (group) {
        state.selectedSlaves[group.id] = (group.slaves || []).map(s => s.id);
        render();
      }
      break;
    }
    case 'clear-slaves':
      if (activeGroup()) {
        state.selectedSlaves[activeGroup().id] = [];
        render();
      }
      break;
    case 'start-selected': {
      const group = activeGroup();
      if (group) await launchSlaves(group.id, selectedSlaveIds(group).slice());
      break;
    }
    case 'start-slave': {
      const group = activeGroup();
      if (group) await launchSlaves(group.id, [data.slave]);
      break;
    }
    case 'pause-all':
      if (activeGroup()) await pauseAllSlaves(activeGroup());
      break;
    case 'resume-all':
      if (activeGroup()) await resumeAllSlaves(activeGroup());
      break;
    case 'stop-all-slaves':
      if (activeGroup()) stopAllSlaves(activeGroup());
      break;
    case 'open-first-slave-tab': {
      const group = activeGroup();
      if (!group) break;
      const tabs = groupSlaveTabs(group);
      if (!tabs.length) {
        toast('No slave tabs open for this group', 'warn');
        break;
      }
      state.activeTabId = tabs[0].id;
      savedSet('aqw_active_tab', tabs[0].id);
      go('tabs');
      break;
    }
    case 'open-slave-tab': {
      const tab = findTabForSlave(data.groupId, data.slaveId);
      state.menu = null;
      if (!tab) {
        toast('No open tab for this slave', 'warn');
        render();
        break;
      }
      state.activeTabId = tab.id;
      savedSet('aqw_active_tab', tab.id);
      go('tabs');
      break;
    }
    case 'slave-tab-op':
      await tabAction(data.tab, data.op);
      break;
    case 'slave-menu': {
      const group = activeGroup();
      state.menu = { type: 'slave', groupId: group ? group.id : '', slaveId: data.slave };
      render();
      break;
    }
    case 'slave-edit': {
      const group = activeGroup();
      if (group) openSlaveEditor(group.id, data.slave, 'standalone');
      break;
    }
    case 'add-slave': {
      const group = activeGroup();
      if (group) openSlaveEditor(group.id, '', 'standalone');
      break;
    }
    case 'slave-remove': {
      state.menu = null;
      const group = (state.data.slaveryGroups || []).find(g => g.id === data.groupId);
      if (!group) break;
      const slave = (group.slaves || []).find(s => s.id === data.slaveId);
      askConfirm({
        title: 'Remove slave?',
        message: 'Remove “' + ((slave && slave.username) || 'this slave') + '” from “' + (group.name || 'group') + '”? Any open tab for this slave will be closed.',
        confirmLabel: 'Remove slave',
        danger: true,
        onConfirm: async () => {
          const body = clone(group);
          delete body.id;
          if (Array.isArray(body.targetsPriority)) body.targetsPriority = body.targetsPriority.join(', ');
          body.slaves = (body.slaves || []).filter(s => s.id !== data.slaveId);
          try {
            await api('/api/slavery/groups/' + encodeURIComponent(group.id), { method: 'PUT', body });
            await refreshState();
            initSelectedSlaves();
            toast('Slave removed', 'success');
          } catch (err) {
            toast(err.message, 'error');
          }
        }
      });
      break;
    }
    case 'slave-toggle-password':
      if (state.editorSlave) {
        state.editorSlave.showPassword = !state.editorSlave.showPassword;
        render();
      }
      break;
    case 'slave-toggle-overrides':
      if (state.editorSlave) {
        state.editorSlave.overridesOpen = !state.editorSlave.overridesOpen;
        render();
      }
      break;
    case 'toggle-slave-field':
      if (state.editorSlave) {
        state.editorSlave.draft[data.field] = !state.editorSlave.draft[data.field];
        state.editorSlave.dirty = JSON.stringify(state.editorSlave.draft) !== JSON.stringify(state.editorSlave.original);
        state.editorSlave.errors = {};
        render();
      }
      break;
    case 'slave-cancel':
      requestCloseSlaveEditor();
      break;
    case 'slave-save':
      await saveSlaveEditor();
      break;
    case 'slave-delete':
      deleteStandaloneSlave();
      break;
    case 'profile-new':
      openProfileEditor('', { returnRoute: state.nav === 'onboarding' ? 'onboarding' : state.nav });
      break;
    case 'profile-edit': {
      const pid = data.id || data.profileId;
      if (pid) openProfileEditor(pid, { returnRoute: state.nav });
      break;
    }
    case 'profile-open-tab': {
      const pid = data.id || data.profileId;
      const profile = (state.data.profiles || []).find(p => p.id === pid);
      if (!profile) break;
      initWizard(profile.id, profile.script || '');
      if (state.wizard) {
        state.wizard.step = profile.script ? 3 : 2;
        render();
      }
      break;
    }
    case 'profile-menu':
      state.menu = { type: 'profile', id: data.id || data.profileId };
      render();
      break;
    case 'profile-duplicate': {
      state.menu = null;
      const profile = (state.data.profiles || []).find(p => p.id === (data.profileId || data.id));
      if (!profile) break;
      const body = clone(profile);
      delete body.id;
      body.name = ((body.name || body.username || 'Profile') + ' copy').trim();
      try {
        await api('/api/profiles', { method: 'POST', body });
        await refreshState();
        toast('Profile duplicated', 'success');
      } catch (err) {
        toast(err.message, 'error');
      }
      break;
    }
    case 'profile-delete': {
      state.menu = null;
      const profile = (state.data.profiles || []).find(p => p.id === (data.profileId || data.id));
      if (!profile) break;
      askConfirm({
        title: 'Delete profile?',
        message: 'Delete “' + (profile.name || profile.username) + '”? Any open tabs for this profile will be closed.',
        confirmLabel: 'Delete profile',
        danger: true,
        onConfirm: async () => {
          try {
            await api('/api/profiles/' + encodeURIComponent(profile.id), { method: 'DELETE' });
            await refreshState();
            toast('Profile deleted', 'success');
          } catch (err) {
            toast(err.message, 'error');
          }
        }
      });
      break;
    }
    case 'profile-toggle-password':
      if (state.editorProfile) {
        state.editorProfile.showPassword = !state.editorProfile.showPassword;
        render();
      }
      break;
    case 'profile-toggle-advanced':
      if (state.editorProfile) {
        state.editorProfile.showAdvanced = !state.editorProfile.showAdvanced;
        render();
      }
      break;
    case 'toggle-profile-field':
      if (state.editorProfile) {
        const field = data.field;
        state.editorProfile.draft[field] = !state.editorProfile.draft[field];
        state.editorProfile.dirty = JSON.stringify(state.editorProfile.draft) !== JSON.stringify(state.editorProfile.original);
        state.editorProfile.errors = {};
        render();
      }
      break;
    case 'profile-cancel':
      requestCloseProfileEditor();
      break;
    case 'profile-save':
      await saveProfileEditor();
      break;
    case 'profile-choose-script':
      state.scriptPicker = { query: '', category: 'All' };
      state.modal = { type: 'script-picker', target: 'profile' };
      render();
      break;
    case 'profile-fetch-servers': {
      if (!state.editorProfile) break;
      const editor = state.editorProfile;
      const username = String(editor.draft.username || '').trim();
      const password = String(editor.draft.password || '');
      if (!username || !password) {
        editor.serversError = 'Enter username and password first.';
        editor.serversMessage = '';
        render();
        break;
      }
      editor.serversLoading = true;
      editor.serversError = '';
      editor.serversMessage = '';
      render();
      try {
        const res = await api('/api/servers', { method: 'POST', body: { username, password } });
        const servers = res.servers || [];
        if (servers.length) {
          state.servers = servers;
          saveJson('aqw_servers', servers);
        }
        if (state.editorProfile) {
          state.editorProfile.serversLoading = false;
          state.editorProfile.serversMessage = 'Fetched ' + servers.length + ' servers';
          if (servers.length && !servers.includes(state.editorProfile.draft.server)) state.editorProfile.draft.server = servers[0];
          render();
        }
      } catch (err) {
        if (state.editorProfile) {
          state.editorProfile.serversLoading = false;
          state.editorProfile.serversError = err.message;
          render();
        }
      }
      break;
    }
    case 'picker-category':
      state.scriptPicker.category = data.value || 'All';
      render();
      break;
    case 'picker-select':
      if (state.editorProfile) {
        state.editorProfile.draft.script = data.id;
        delete state.editorProfile.errors.script;
        state.editorProfile.dirty = JSON.stringify(state.editorProfile.draft) !== JSON.stringify(state.editorProfile.original);
      }
      state.modal = null;
      render();
      break;
    case 'wizard-profile-select':
      if (state.wizard) {
        state.wizard.profileId = data.id;
        const profile = (state.data.profiles || []).find(p => p.id === data.id);
        if (profile && profile.script && !state.wizard.scriptId) state.wizard.scriptId = profile.script;
        render();
      }
      break;
    case 'wizard-new-profile':
      openProfileEditor('', { returnRoute: 'wizard' });
      break;
    case 'wizard-manage-profiles':
      state.wizard = null;
      go('profiles');
      break;
    case 'wizard-close':
      state.wizard = null;
      go('tabs');
      break;
    case 'wizard-back':
      if (state.wizard && state.wizard.step > 1) {
        state.wizard.step -= 1;
        render();
      }
      break;
    case 'wizard-next':
      if (state.wizard) {
        if (state.wizard.step === 1) {
          if (!state.wizard.profileId) {
            toast('Choose a profile to continue.', 'warn');
            break;
          }
          const profile = (state.data.profiles || []).find(p => p.id === state.wizard.profileId);
          if (profile && !state.wizard.scriptId && profile.script) state.wizard.scriptId = profile.script;
          state.wizard.step = 2;
          render();
        } else if (state.wizard.step === 2) {
          if (!state.wizard.scriptId) {
            toast('Choose a script to continue.', 'warn');
            break;
          }
          const entry = scriptById(state.wizard.scriptId);
          if (entry && entry.slavery) {
            toast('Slavery Slave is launched from the Slavery workspace.', 'warn');
            break;
          }
          state.wizard.step = 3;
          render();
        }
      }
      break;
    case 'wizard-script-category':
      if (state.wizard) {
        state.wizard.category = data.value || 'All';
        render();
      }
      break;
    case 'wizard-script-select':
      if (state.wizard) {
        const entry = scriptById(data.id);
        if (entry && entry.slavery) {
          toast('Slavery Slave is launched from the Slavery workspace.', 'warn');
          break;
        }
        state.wizard.scriptId = data.id;
        render();
      }
      break;
    case 'wizard-toggle-start':
      if (state.wizard) {
        state.wizard.startImmediately = !state.wizard.startImmediately;
        render();
      }
      break;
    case 'wizard-create': {
      if (!state.wizard) break;
      const w = state.wizard;
      const profile = (state.data.profiles || []).find(p => p.id === w.profileId);
      if (!profile) {
        toast('Profile not found. Choose a profile again.', 'error');
        break;
      }
      const eff = wizardEffective();
      if (!eff.scriptId) {
        toast('Choose a script first.', 'warn');
        break;
      }
      const overrides = {};
      if (eff.farmClass) overrides.farmClass = eff.farmClass;
      if (eff.soloClass) overrides.soloClass = eff.soloClass;
      if (eff.server) overrides.server = eff.server;
      if (eff.room) overrides.room = Number(eff.room);
      try {
        const res = await api('/api/tabs', { method: 'POST', body: { profileId: w.profileId, scriptId: eff.scriptId, overrides, start: Boolean(w.startImmediately) } });
        const tabId = res.tab && res.tab.id;
        state.wizard = null;
        if (tabId) {
          state.activeTabId = tabId;
          savedSet('aqw_active_tab', tabId);
          state.logs = { tabId: '', lines: [], lastSeq: 0, generation: 0, count: 0, truncated: false, reset: false, loading: false };
          state.logUi = { filter: 'all', search: '', searchOpen: false, filtersOpen: true, follow: true, tailPaused: false };
        }
        await refreshState();
        state.nav = 'tabs';
        state.route = { name: 'tabs', params: {} };
        render();
        ensureLogs(true);
        toast(w.startImmediately ? 'Tab created and starting' : 'Tab created', 'success');
      } catch (err) {
        if (String(err.message || '').toLowerCase().indexOf('tab limit') >= 0) {
          state.modal = { type: 'info', title: 'Tab limit reached', message: err.message, actionLabel: 'Open Settings', action: 'nav', actionData: 'settings' };
          render();
        } else {
          toast(err.message, 'error');
        }
      }
      break;
    }
    case 'script-favorite': {
      const scriptId = data.id || data.scriptId;
      if (!scriptId) break;
      try {
        const res = await api('/api/scripts/favorite', { method: 'POST', body: { id: scriptId } });
        if (state.data) state.data.favorites = res.favorites || [];
        render();
      } catch (err) {
        toast(err.message, 'error');
      }
      break;
    }
    case 'script-detail':
      state.menu = null;
      state.modal = { type: 'script-detail', id: data.id || data.scriptId };
      render();
      break;
    case 'script-menu':
      state.menu = { type: 'script', id: data.id || data.scriptId };
      render();
      break;
    case 'script-category':
      state.scriptCategory = data.value || 'All';
      render();
      break;
    case 'script-reset-filters':
      state.scriptQuery = '';
      state.scriptCategory = 'All';
      render();
      break;
    case 'use-script': {
      const scriptId = data.id || data.scriptId;
      const entry = scriptById(scriptId);
      state.menu = null;
      state.modal = null;
      state.telemetry = null;
      if (!scriptId) break;
      if (entry && entry.slavery) {
        go('slavery');
      } else {
        initWizard('', scriptId);
      }
      break;
    }
    case 'open-slavery-for-script':
      state.menu = null;
      go('slavery');
      break;
    case 'scripts-update': {
      try {
        const res = await api('/api/scripts/update', { method: 'POST' });
        const st = res.status || { state: 'checking', message: 'Checking GitHub...', progress: 0 };
        if (state.data) state.data.updateStatus = st;
        state.scripts.updateStatus = st;
        render();
        toast('Updating scripts from GitHub…', 'info');
      } catch (err) {
        toast(err.message, 'error');
      }
      break;
    }
    case 'scripts-rollback':
      askConfirm({
        title: 'Rollback scripts?',
        message: 'Restore the previous script copy? The current copy is replaced and running tabs keep already-loaded modules until restarted.',
        confirmLabel: 'Rollback',
        danger: false,
        onConfirm: async () => {
          try {
            await api('/api/scripts/rollback', { method: 'POST' });
            await refreshScripts();
            await refreshState();
            toast('Scripts rolled back', 'success');
          } catch (err) {
            toast(err.message, 'error');
          }
        }
      });
      break;
    case 'scripts-clear':
      askConfirm({
        title: 'Delete downloaded scripts?',
        message: 'Remove all downloaded scripts from this app? Profiles and settings are kept. Existing loaded tabs are not stopped, but new tabs cannot start until scripts are downloaded again.',
        confirmLabel: 'Delete scripts',
        danger: true,
        onConfirm: async () => {
          try {
            await api('/api/scripts/clear', { method: 'POST' });
            await refreshScripts();
            await refreshState();
            toast('Downloaded scripts deleted', 'success');
          } catch (err) {
            toast(err.message, 'error');
          }
        }
      });
      break;
    case 'setting-toggle': {
      const key = data.setting;
      const settings = state.data.settings || {};
      await updateSetting(key, !settings[key]);
      break;
    }
    case 'setting-choice': {
      const key = data.setting;
      const value = Number(data.value);
      await updateSetting(key, value);
      break;
    }
    case 'token-toggle-eye':
      state.tokenShow = !state.tokenShow;
      render();
      break;
    case 'save-token': {
      const token = String(state.tokenDraft || '').trim();
      if (!token) {
        toast('Enter a token first.', 'warn');
        break;
      }
      try {
        await api('/api/settings', { method: 'PUT', body: { token } });
        state.tokenDraft = '';
        state.tokenShow = false;
        await refreshState();
        toast('GitHub token saved', 'success');
      } catch (err) {
        toast(err.message, 'error');
      }
      break;
    }
    case 'remove-token':
      askConfirm({
        title: 'Remove GitHub token?',
        message: 'The stored token will be deleted. Private repository updates will stop working until a new token is saved.',
        confirmLabel: 'Remove token',
        danger: true,
        onConfirm: async () => {
          try {
            await api('/api/settings', { method: 'PUT', body: { token: '', clearToken: true } });
            state.tokenDraft = '';
            await refreshState();
            toast('GitHub token removed', 'success');
          } catch (err) {
            toast(err.message, 'error');
          }
        }
      });
      break;
    case 'export-config': {
      try {
        const config = await api('/api/export');
        downloadFile('aqw-bot-config.json', JSON.stringify(config, null, 2), 'application/json');
        toast('Configuration exported', 'success');
      } catch (err) {
        toast(err.message, 'error');
      }
      break;
    }
    case 'import-config':
      {
        const input = document.getElementById('import-file-input');
        if (input) {
          input.value = '';
          input.click();
        }
      }
      break;
    case 'clear-all-logs': {
      const tabs = state.data.tabs || [];
      if (!tabs.length) {
        toast('No tabs to clear', 'info');
        break;
      }
      askConfirm({
        title: 'Clear logs on all tabs?',
        message: 'Clear the log buffer for ' + tabs.length + ' open tab' + (tabs.length === 1 ? '' : 's') + '? Bots keep running.',
        confirmLabel: 'Clear logs',
        danger: false,
        onConfirm: async () => {
          for (const tab of tabs) {
            try { await api('/api/tabs/' + encodeURIComponent(tab.id) + '/clear-log', { method: 'POST' }); } catch (err) {}
          }
          state.logs.lines = [];
          state.logs.lastSeq = 0;
          await refreshState();
          if (state.route.name === 'tabs') await refreshLogs(true);
          toast('All tab logs cleared', 'success');
        }
      });
      break;
    }
    case 'reset-app':
      state.resetConfirmText = '';
      state.modal = { type: 'reset' };
      render();
      break;
    case 'reset-confirm':
      if (String(state.resetConfirmText || '').trim().toUpperCase() === 'RESET') {
        state.modal = null;
        await performReset();
      }
      break;
    case 'open-licenses':
      state.modal = { type: 'licenses' };
      render();
      break;
    case 'modal-info-action':
      state.modal = null;
      if (data.nav) go(data.nav);
      else render();
      break;
    case 'onboarding-toggle-disclaimer':
      state.onboardingAccepted = !state.onboardingAccepted;
      render();
      break;
    case 'onboarding-background':
      state.permissionsReturn = { type: 'onboarding' };
      state.route = { name: 'permissions', params: {} };
      render();
      syncNativePermissions(true);
      break;
    case 'onboarding-skip-background':
      state.backgroundDismissed = true;
      render();
      break;
    case 'onboarding-download': {
      try {
        const res = await api('/api/scripts/update', { method: 'POST' });
        const st = res.status || { state: 'checking', message: 'Checking GitHub...', progress: 0 };
        if (state.data) state.data.updateStatus = st;
        state.scripts.updateStatus = st;
        render();
        toast('Downloading scripts from GitHub…', 'info');
      } catch (err) {
        toast(err.message, 'error');
      }
      break;
    }
    case 'onboarding-skip-scripts':
      state.onboardingScriptsSkipped = true;
      render();
      break;
    case 'onboarding-add-account':
      openProfileEditor('', { returnRoute: 'onboarding' });
      break;
    case 'onboarding-continue':
      if (!state.onboardingAccepted) {
        toast('Check “I understand” to continue.', 'warn');
        break;
      }
      savedSet('aqw_onboarded', '1');
      state.route = { name: 'tabs', params: {} };
      state.nav = 'tabs';
      render();
      break;
    case 'perm-back':
      returnFromPermissions();
      break;
    case 'perm-allow': {
      const perm = data.perm;
      if (perm === 'notifications' || perm === 'battery' || perm === 'oem') {
        const native = Boolean(state.data && state.data.app && state.data.app.native);
        if (native) {
          api('/api/native/permission', { method: 'POST', body: { kind: perm } }).then(() => {
            toast(perm === 'notifications' ? 'Approve the Android permission prompt.' : 'Update the Android system setting, then return.', 'info');
            setTimeout(() => syncNativePermissions(true), 1200);
          }).catch(err => toast(err.message, 'error'));
        } else {
          updatePermissions({ [perm]: true });
          toast('Background running updated', 'success');
        }
        render();
      }
      break;
    }
    case 'perm-recheck':
      syncNativePermissions(false).then(() => {
        toast(permissionsReady() ? 'Background running is ready.' : 'Some limits are still active.', permissionsReady() ? 'success' : 'warn');
        render();
      });
      break;
    case 'perm-continue':
      saveJson('aqw_permissions', state.permissions);
      returnFromPermissions();
      break;
    case 'chip-remove':
      removeChipValue(data.path, Number(data.index));
      break;
    case 'chip-remove-list':
      removeChipValue(data.path, Number(data.index));
      break;
    default:
      break;
  }
}

function markDirtyField(el) {
  const model = el.getAttribute('data-model') || '';
  markDirtyForPath(model);
}

function handleInput(el) {
  if (!el) return;
  if (el.hasAttribute('data-token-input')) {
    state.tokenDraft = el.value;
    return;
  }
  if (el.hasAttribute('data-model')) {
    const model = el.getAttribute('data-model');
    let value = el.value;
    if (el.getAttribute('data-type') === 'number') value = value === '' ? '' : Number(value);
    setPath(state, model, value);
    markDirtyField(el);
    if (el.getAttribute('data-rerender') === 'true') render();
    return;
  }
  if (el.hasAttribute('data-chip-input')) {
    state.chipDrafts[el.getAttribute('data-chip-input')] = el.value;
    return;
  }
  if (el.hasAttribute('data-list-input')) {
    state.chipDrafts[el.getAttribute('data-list-input')] = el.value;
  }
}

async function handleChange(el) {
  if (!el) return;
  if (el.hasAttribute('data-slave-profile-pick')) {
    const profileId = el.value;
    if (!profileId || !state.editorSlave) return;
    const profile = (state.data.profiles || []).find(p => p.id === profileId);
    if (!profile) return;
    const draft = state.editorSlave.draft;
    draft.username = profile.username || '';
    draft.password = profile.password || '';
    if (profile.farmClass || profile.soloClass) draft.charClass = profile.farmClass || profile.soloClass;
    state.editorSlave.dirty = JSON.stringify(draft) !== JSON.stringify(state.editorSlave.original);
    state.editorSlave.errors = {};
    render();
    toast('Filled slave from profile ' + (profile.name || profile.username), 'success');
    return;
  }
  if (el.hasAttribute('data-setting')) {
    const key = el.getAttribute('data-setting');
    let value = el.value;
    if (el.getAttribute('data-type') === 'number') value = Number(value);
    await updateSetting(key, value);
    return;
  }
  if (el.hasAttribute('data-model')) {
    handleInput(el);
  }
}

function handleKeydown(event) {
  const target = event.target;
  if (event.key === 'Escape') {
    if (state.menu) {
      state.menu = null;
      render();
    } else if (state.modal) {
      closeModal();
    } else if (state.confirm) {
      state.confirm = null;
      render();
    } else if (['wizard', 'profile-editor', 'group-editor', 'slave-editor', 'permissions'].includes(state.route.name)) {
      handleAction('route-back', target, event);
    }
    return;
  }
  if (event.key === 'Enter') {
    if (target && target.hasAttribute && target.hasAttribute('data-chip-input')) {
      event.preventDefault();
      const path = target.getAttribute('data-chip-input');
      addChipValue(path, target.value);
      return;
    }
    if (target && target.hasAttribute && target.hasAttribute('data-list-input')) {
      event.preventDefault();
      const path = target.getAttribute('data-list-input');
      addChipValue(path, target.value);
      return;
    }
    if (target && target.getAttribute && target.getAttribute('role') === 'button' && target.hasAttribute('data-action')) {
      event.preventDefault();
      handleAction(target.getAttribute('data-action'), target, event);
    }
  }
}

async function handleClick(event) {
  const target = event.target;
  if (target && target.matches && target.matches('[data-backdrop]')) {
    if (state.menu) {
      state.menu = null;
      render();
    } else if (state.confirm) {
      state.confirm = null;
      render();
    } else if (state.modal) {
      closeModal();
    }
    return;
  }
  const el = target.closest ? target.closest('[data-action]') : null;
  if (!el) return;
  if (el.disabled) return;
  if (el.tagName === 'A') event.preventDefault();
  const action = el.getAttribute('data-action');
  handleAction(action, el, event);
}

function handleImportFile(event) {
  const input = event.target;
  const file = input.files && input.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    let config;
    try {
      config = JSON.parse(String(reader.result || '{}'));
    } catch (err) {
      toast('Import failed: not valid JSON', 'error');
      input.value = '';
      return;
    }
    if (!config || typeof config !== 'object' || Array.isArray(config)) {
      toast('Import failed: unexpected config format', 'error');
      input.value = '';
      return;
    }
    const profiles = Array.isArray(config.profiles) ? config.profiles.length : 0;
    const groups = Array.isArray(config.slaveryGroups) ? config.slaveryGroups.length : 0;
    askConfirm({
      title: 'Import configuration?',
      message: 'Import ' + profiles + ' profile(s) and ' + groups + ' slavery group(s)? Existing profiles and groups are merged; matching IDs are replaced.',
      confirmLabel: 'Import & merge',
      danger: false,
      onConfirm: async () => {
        try {
          await api('/api/import', { method: 'POST', body: { config, merge: true } });
          await refreshState();
          initSelectedSlaves();
          toast('Configuration imported', 'success');
        } catch (err) {
          toast(err.message, 'error');
        }
      }
    });
  };
  reader.onerror = () => toast('Could not read import file', 'error');
  reader.readAsText(file);
  input.value = '';
}

let statePollBusy = false;
async function pollState() {
  if (statePollBusy || document.hidden) return;
  statePollBusy = true;
  try {
    await refreshState({ poll: true });
    if (state.modal && state.modal.type === 'telemetry' && state.telemetry) {
      await fetchTelemetry(false);
    }
  } finally {
    statePollBusy = false;
  }
}

let logPollBusy = false;
async function pollLogs() {
  if (logPollBusy || document.hidden) return;
  if (state.route.name !== 'tabs' || state.nav !== 'tabs') return;
  const tab = activeTab();
  if (!tab) return;
  logPollBusy = true;
  try {
    await refreshLogs(false);
  } finally {
    logPollBusy = false;
  }
}

function init() {
  root.addEventListener('click', handleClick);
  root.addEventListener('input', event => handleInput(event.target));
  root.addEventListener('change', event => handleChange(event.target));
  root.addEventListener('keydown', handleKeydown);
  const importInput = document.getElementById('import-file-input');
  if (importInput) importInput.addEventListener('change', handleImportFile);
  const logViewport = document.getElementById('app');
  root.addEventListener('scroll', event => {
    const el = event.target;
    if (el && el.id === 'log-viewport' && state.route.name === 'tabs' && state.nav === 'tabs') {
      const nearBottom = el.scrollHeight - el.scrollTop - el.clientHeight < 40;
      if (!nearBottom && state.logUi.follow) {
        state.logUi.follow = false;
        state.logUi.tailPaused = true;
        updateLogDom(activeTab());
      }
    }
  }, true);
  if (window.matchMedia) {
    const mq = window.matchMedia('(prefers-color-scheme: light)');
    if (mq.addEventListener) mq.addEventListener('change', () => { if (state.data && state.data.settings && state.data.settings.theme === 'system') applyTheme(); });
  }
  const view = savedGet('aqw_view', 'tabs');
  state.nav = view === 'onboarding' ? 'tabs' : view;
  state.route = { name: view === 'onboarding' ? 'onboarding' : state.nav, params: {} };
  refreshState().then(() => {
    state.booted = true;
    if (savedGet('aqw_onboarded', '') !== '1' && (!state.data.profiles || state.data.profiles.length === 0)) {
      state.nav = 'onboarding';
      state.route = { name: 'onboarding', params: {} };
    } else {
      state.route = { name: state.nav, params: {} };
      if (state.nav === 'tabs') ensureLogs(true);
    }
    render();
  });
  setInterval(pollState, 1200);
  setInterval(pollLogs, 650);
  setInterval(updateAuraTimers, 1000);
}

function updateAuraTimers() {
  document.querySelectorAll('.timer-chip[data-expires-at]').forEach(el => {
    const expiresAt = Number(el.getAttribute('data-expires-at')) || 0;
    if (!expiresAt) return;
    const remaining = Math.max(0, expiresAt - Date.now());
    el.textContent = fmtCountdown(remaining);
  });
}

init();

