import { icon } from './icons.js';
import { Activity } from './activity.js';
import { Shortcuts } from './shortcuts.js';
import { STORAGE_KEY, loadState, saveState, sanitize, website } from './state.js';
import { SystemReadings } from './sensors.js';
import { Weather } from './weather.js';
import { TabPanel } from './tabs.js';
import { Workspace } from './workspace.js';
const $ = (id) => document.getElementById(id);
let state = loadState(),
  noticeTimer,
  notesTimer,
  lastClock = '';
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const say = (text) => {
  clearTimeout(noticeTimer);
  $('notice').textContent = text;
  $('notice').hidden = false;
  noticeTimer = setTimeout(() => ($('notice').hidden = true), 6000);
};
function save() {
  try {
    saveState(state);
    return true;
  } catch {
    say('Your browser could not save this change. Export your settings to keep a copy.');
    return false;
  }
}
for (const zone of ['UTC', ...Intl.supportedValuesOf('timeZone')]) {
  $('zone').append(new Option(zone.replaceAll('_', ' '), zone));
}
const fields = [
  'motion',
  'glow',
  'density',
  'corner',
  'units',
  'scanlines',
  'clock24',
  'reticle',
  'edges',
  'zone',
  'dim',
  'clockStyle'
];
const segmentPaths = {
  a: '12,3 61,3 68,10 61,13 12,13 5,10',
  b: '65,14 72,8 72,64 67,69 62,64 62,20',
  c: '67,76 72,81 72,137 65,131 62,125 62,81',
  d: '12,132 61,132 68,139 61,142 12,142 5,139',
  e: '5,76 10,81 10,125 7,131 0,137 0,81',
  f: '0,8 7,14 10,20 10,64 5,69 0,64',
  g: '12,68 60,68 66,73 60,78 12,78 6,73'
};
const digits = [
  'abcdef',
  'bc',
  'abdeg',
  'abcdg',
  'bcfg',
  'acdfg',
  'acdefg',
  'abc',
  'abcdefg',
  'abcdfg'
];
function clock() {
  const now = new Date(),
    hour = state.clock24 ? now.getHours() : now.getHours() % 12 || 12,
    text = String(hour).padStart(2, '0') + ':' + String(now.getMinutes()).padStart(2, '0');
  const seconds = String(now.getSeconds()).padStart(2, '0');
  if ($('seconds').textContent !== seconds) $('seconds').textContent = seconds;
  const key = [
    text,
    now.getDate(),
    now.getHours(),
    state.clockStyle,
    state.clock24,
    state.zone
  ].join('/');
  if (key !== lastClock) {
    lastClock = key;
    $('ampm').hidden = state.clock24;
    $('ampm').textContent = now.getHours() >= 12 ? 'PM' : 'AM';
    $('world-clock').hidden = !state.zone;
    if (state.zone) {
      const city = state.zone.split('/').at(-1).replaceAll('_', ' ');
      const other = now.toLocaleString('en-US', {
        timeZone: state.zone,
        weekday: 'short',
        hour: '2-digit',
        minute: '2-digit',
        hourCycle: state.clock24 ? 'h23' : 'h12'
      });
      $('world-clock').textContent = city + ' · ' + other;
    }
    $('clock').replaceChildren();
    if (state.clockStyle === 'type') {
      $('clock').textContent = text;
    } else
      for (const char of text) {
        const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
        svg.setAttribute('viewBox', char === ':' ? '0 0 14 145' : '0 0 72 145');
        svg.setAttribute('aria-hidden', 'true');
        if (char === ':') {
          svg.classList.add('colon');
          for (const y of [48, 94]) {
            const rect = document.createElementNS(svg.namespaceURI, 'rect');
            for (const [k, v] of Object.entries({ x: 1, y, width: 12, height: 12 }))
              rect.setAttribute(k, v);
            svg.append(rect);
          }
        } else
          for (const seg of digits[Number(char)]) {
            const polygon = document.createElementNS(svg.namespaceURI, 'polygon');
            polygon.setAttribute('points', segmentPaths[seg]);
            svg.append(polygon);
          }
        $('clock').append(svg);
      }
  }
  $('clock').dateTime = now.toISOString();
  $('clock').setAttribute(
    'aria-label',
    now.toLocaleTimeString(undefined, {
      hour: '2-digit',
      minute: '2-digit',
      hour12: !state.clock24
    })
  );
  $('date').textContent = now
    .toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })
    .toUpperCase();
}
function motion() {
  const stopped = state.paused || state.motion === 'off' || reduced.matches;
  document.body.classList.toggle('paused', stopped || document.hidden);
  activity.motion(stopped);
  $('motion-label').textContent = reduced.matches
    ? 'Motion reduced'
    : stopped
      ? 'Resume motion'
      : 'Pause motion';
  $('pause').firstElementChild.replaceWith(icon(stopped ? 'play' : 'pause'));
  $('pause').title = $('motion-label').textContent;
  $('pause').setAttribute('aria-label', $('motion-label').textContent);
  $('pause').setAttribute('aria-pressed', String(stopped));
  $('pause').disabled = reduced.matches;
  $('reduced-note').hidden = !reduced.matches;
}
const activity = new Activity(() => state, save);
const shortcuts = new Shortcuts(() => state, save, say);
const system = new SystemReadings(() => state, say, activity);
const weather = new Weather(
  () => state,
  (city) => {
    state.city = city;
    save();
    weather.refresh(true);
  },
  say
);
const tabs = new TabPanel(() => state, say);
const workspace = new Workspace(() => state, save, say, tabs);
function presetIndicators() {
  for (const button of document.querySelectorAll('[data-preset]')) {
    const values = presets[button.dataset.preset];
    const matches = Object.keys(values).every((key) => values[key] === state[key]);
    button.setAttribute('aria-pressed', String(matches));
  }
}
function settings() {
  presetIndicators();
  document.documentElement.style.setProperty('--glow', state.glow / 100);
  document.documentElement.style.setProperty('--dim', state.dim / 100);
  document.documentElement.dataset.corner = state.corner;
  for (const [cls, on] of Object.entries({
    'no-scanlines': !state.scanlines,
    compact: state.density === 'compact',
    'hide-reticle': !state.reticle,
    'no-edges': !state.edges,
    'full-motion': state.motion === 'full'
  }))
    document.body.classList.toggle(cls, on);
  for (const k of fields) {
    const el = $(k);
    if (el.type === 'checkbox') el.checked = state[k];
    else el.value = state[k];
  }
  $('dim-output').textContent = state.dim + '%';
  $('glow-output').textContent = state.glow + '%';
  $('engine').value = state.engine;
  for (const k of ['system', 'weather', 'focus']) {
    $('show-' + k).checked = state.widgets[k];
    $(k + '-widget').hidden = !state.widgets[k];
  }
  for (const k of state.order) {
    const el = document.querySelector('[data-widget="' + k + '"]');
    el.hidden = !state.widgets[k];
    $('widgets').append(el);
  }
  renderOrder();
  clock();
  motion();
  system.updateVisibility();
  timerRender();
  workspace.sync();
}
function renderOrder() {
  $('widget-order').replaceChildren();
  state.order.forEach((key, index) => {
    const row = document.createElement('div'),
      label = document.createElement('label'),
      check = document.createElement('input'),
      up = document.createElement('button'),
      down = document.createElement('button');
    label.className = 'check';
    check.type = 'checkbox';
    check.checked = state.widgets[key];
    label.append(check, key === 'tabs' ? 'Open tabs' : 'Scratchpad + quick actions');
    up.append(icon('up'));
    up.setAttribute('aria-label', 'Move ' + key + ' up');
    down.append(icon('down'));
    down.setAttribute('aria-label', 'Move ' + key + ' down');
    up.disabled = index === 0;
    down.disabled = index === state.order.length - 1;
    check.onchange = () => {
      state.widgets[key] = check.checked;
      if (key === 'tabs') tabs.refresh();
      save();
      settings();
    };
    for (const [btn, delta] of [
      [up, -1],
      [down, 1]
    ])
      btn.onclick = (event) => {
        [state.order[index], state.order[index + delta]] = [
          state.order[index + delta],
          state.order[index]
        ];
        save();
        settings();
        if (event.detail === 0) {
          const moved = $('widget-order').children[index + delta];
          moved.querySelector('button:not(:disabled)')?.focus();
        }
      };
    row.append(label, up, down);
    $('widget-order').append(row);
  });
}
const actionPaths = {
  Bookmarks: 'M4 4h16v17l-8-5-8 5z',
  History: 'M3 15a9.2 9.2 0 1 0 .5-7M3 2.8V9h6M12 6.7V12l4 2.3',
  Downloads: 'M12 2.5v13M5.7 9.5 12 16l6.3-6.5M3 15.5V20l1 1h16l1-1v-4.5',
  Extensions: 'M5 4h5a3 3 0 1 1 6 0h4v6a3 3 0 1 0 0 6v5h-6a3 3 0 1 0-6 0H5v-6a3 3 0 1 1 0-6z',
  Settings: 'M4 6h16M4 12h16M4 18h16M8 3v6m8 0v6m-7 0v6',
  New: 'M12 4v16M4 12h16'
};
for (const [label, url] of Object.entries({
  Bookmarks: 'chrome://bookmarks/',
  History: 'chrome://history/',
  Downloads: 'chrome://downloads/',
  Extensions: 'chrome://extensions/',
  Settings: 'chrome://settings/',
  New: 'chrome://newtab/'
})) {
  const button = document.createElement('button');
  button.className = 'action';
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'),
    path = document.createElementNS(svg.namespaceURI, 'path');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  path.setAttribute('d', actionPaths[label]);
  svg.append(path);
  button.append(svg, label === 'New' ? 'New tab' : label);
  button.onclick = async () => {
    try {
      if (!globalThis.chrome?.tabs?.create) throw Error();
      await chrome.tabs.create({ url });
    } catch {
      say('Quick actions are available when this page is loaded as the Chrome extension.');
    }
  };
  $('quick-actions').append(button);
}
const engines = {
  google: 'https://www.google.com/search?q=',
  duckduckgo: 'https://duckduckgo.com/?q=',
  brave: 'https://search.brave.com/search?q=',
  bing: 'https://www.bing.com/search?q='
};
$('search').onsubmit = (e) => {
  e.preventDefault();
  const q = $('query').value.trim();
  if (!q) return;
  const address =
    /^https?:\/\//i.test(q) ||
    /^[^\s/:]+\.[^\s/]+(?:[/:].*)?$/.test(q) ||
    /^localhost(?::\d+)?(?:\/.*)?$/.test(q)
      ? website(q)
      : null;
  if (!address && /^(https?:\/\/|localhost:\d+|file:|javascript:|data:)/i.test(q)) {
    say('Enter a valid HTTP or HTTPS address without a username or password.');
    return;
  }
  location.assign(address || engines[state.engine] + encodeURIComponent(q));
};
$('engine').onchange = () => {
  state.engine = $('engine').value;
  save();
};
$('pause').onclick = () => {
  if (state.motion === 'off') {
    state.motion = 'subtle';
    state.paused = false;
  } else state.paused = !state.paused;
  save();
  settings();
};
$('customize').onclick = () => {
  $('settings-dialog').showModal();
};
document
  .querySelectorAll('[data-close]')
  .forEach((el) => (el.onclick = () => $(el.dataset.close).close()));
for (const k of fields) {
  const input = $(k);
  input.addEventListener(input.type === 'range' ? 'input' : 'change', () => {
    state[k] =
      input.type === 'checkbox'
        ? input.checked
        : input.type === 'range'
          ? Number(input.value)
          : input.value;
    if (k === 'motion') state.paused = false;
    save();
    if (input.type === 'range') {
      document.documentElement.style.setProperty('--' + k, state[k] / 100);
      $(k + '-output').textContent = state[k] + '%';
      presetIndicators();
      return;
    }
    settings();
    if (k === 'units') {
      system.renderNative();
      weather.refresh(true);
    }
  });
}
const presets = {
  stealth: {
    glow: 25,
    motion: 'off',
    scanlines: false,
    reticle: false,
    edges: true,
    corner: 'soft'
  },
  protocol: {
    glow: 65,
    motion: 'subtle',
    scanlines: true,
    reticle: true,
    edges: true,
    corner: 'rounded'
  },
  overdrive: {
    glow: 95,
    motion: 'full',
    scanlines: true,
    reticle: true,
    edges: true,
    corner: 'pill'
  }
};
document.querySelectorAll('[data-preset]').forEach(
  (button) =>
    (button.onclick = () => {
      Object.assign(state, presets[button.dataset.preset], { paused: false });
      save();
      settings();
      say(button.textContent + ' visual preset applied.');
    })
);
for (const k of ['system', 'weather', 'focus'])
  $('show-' + k).onchange = () => {
    state.widgets[k] = $('show-' + k).checked;
    if (k === 'weather') weather.refresh();
    save();
    settings();
  };
$('notes').value = state.notes;
function notesLabel() {
  $('notes-count').textContent = $('notes').value.length.toLocaleString() + ' characters';
}
$('notes').oninput = () => {
  state.notes = $('notes').value;
  notesLabel();
  $('notes-status').textContent = 'Saving…';
  clearTimeout(notesTimer);
  notesTimer = setTimeout(() => {
    notesTimer = null;
    $('notes-status').textContent = save() ? 'Saved locally' : 'Export to keep a copy';
  }, 350);
};
window.addEventListener('pagehide', () => {
  if (notesTimer) {
    clearTimeout(notesTimer);
    save();
  }
});
$('focus-mode').onclick = () => {
  const active = document.body.classList.toggle('focus-mode');
  $('focus-mode').setAttribute('aria-pressed', String(active));
  $('focus-mode').textContent = active ? 'Full view' : 'Focus view';
};
let scrollBeforeScene = 0;
function showScene(active) {
  if (active) scrollBeforeScene = window.scrollY;
  document.body.classList.toggle('scene', active);
  document.querySelector('.shell').hidden = active;
  $('exit-scene').hidden = !active;
  if (active) $('exit-scene').focus({ preventScroll: true });
  else {
    $('show-scene').focus({ preventScroll: true });
    window.scrollTo(0, scrollBeforeScene);
  }
  system.updateVisibility();
}
$('show-scene').onclick = () => showScene(true);
$('exit-scene').onclick = () => showScene(false);
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && !$('exit-scene').hidden) showScene(false);
});
function localDay(timestamp) {
  const d = new Date(timestamp);
  return [
    d.getFullYear(),
    String(d.getMonth() + 1).padStart(2, '0'),
    String(d.getDate()).padStart(2, '0')
  ].join('-');
}
function timerRender() {
  const t = state.timer,
    remaining = t.end ? Math.max(0, Math.ceil((t.end - Date.now()) / 1000)) : t.remaining;
  $('timer-display').textContent =
    String(Math.floor(remaining / 60)).padStart(2, '0') +
    ':' +
    String(remaining % 60).padStart(2, '0');
  $('time-ring').style.strokeDasharray = (remaining / (t.minutes * 60)) * 100 + ' 100';
  const isBreak = t.minutes === 5;
  $('timer-start').textContent = t.end && remaining ? 'Pause' : remaining ? 'Start' : 'Restart';
  $('focus-status').textContent =
    remaining === 0
      ? 'Complete'
      : t.end
        ? isBreak
          ? 'On break'
          : 'Focusing'
        : remaining < t.minutes * 60
          ? 'Paused'
          : isBreak
            ? 'Break'
            : 'Ready';
  document.querySelectorAll('[data-minutes]').forEach((b) => {
    const on = Number(b.dataset.minutes) === t.minutes;
    b.classList.toggle('selected', on);
    b.setAttribute('aria-pressed', String(on));
  });
  if (t.end && remaining === 0) {
    const completedEnd = t.end;
    t.end = 0;
    t.remaining = 0;
    if (!isBreak && state.daily.lastEnd !== completedEnd) {
      const day = localDay(completedEnd);
      const minutes = (state.daily.day === day ? state.daily.minutes : 0) + t.minutes;
      state.daily = { day, minutes, lastEnd: completedEnd };
    }
    save();
    say(isBreak ? 'Break complete.' : 'Focus session complete.');
    workspace.completeFocus(completedEnd);
  }
  $('daily-focus').textContent =
    (state.daily.day === localDay(Date.now()) ? state.daily.minutes : 0) + ' min focused today';
}
$('timer-start').onclick = () => {
  const t = state.timer;
  if (t.end) {
    t.remaining = Math.max(0, Math.ceil((t.end - Date.now()) / 1000));
    t.end = 0;
  } else {
    if (t.remaining === 0) t.remaining = t.minutes * 60;
    t.end = Date.now() + t.remaining * 1000;
  }
  save();
  timerRender();
};
$('timer-reset').onclick = () => {
  state.timer.end = 0;
  state.timer.remaining = state.timer.minutes * 60;
  save();
  timerRender();
};
document.querySelectorAll('[data-minutes]').forEach(
  (b) =>
    (b.onclick = () => {
      const n = Number(b.dataset.minutes);
      state.timer = { minutes: n, remaining: n * 60, end: 0 };
      save();
      timerRender();
    })
);
$('export').onclick = () => {
  const blob = new Blob([JSON.stringify({ scarletProtocol: 5, settings: state }, null, 2)], {
      type: 'application/json'
    }),
    url = URL.createObjectURL(blob),
    a = document.createElement('a');
  a.href = url;
  a.download = 'Scarlet-Protocol-Settings.json';
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  say('Settings exported, including your shortcuts and notes.');
};
$('import').onclick = () => $('import-file').click();
$('import-file').onchange = async () => {
  const file = $('import-file').files[0];
  if (!file) return;
  try {
    if (file.size > 1024 * 1024) throw Error();
    const data = JSON.parse(await file.text());
    if (
      data.scarletProtocol !== 5 ||
      !data.settings ||
      typeof data.settings !== 'object' ||
      Array.isArray(data.settings) ||
      !Object.keys(data.settings).some((key) => Object.hasOwn(state, key))
    )
      throw Error();
    const imported = sanitize(data.settings);
    if (imported.timer.end)
      imported.timer.remaining = Math.max(0, Math.ceil((imported.timer.end - Date.now()) / 1000));
    state = imported;
    clearTimeout(notesTimer);
    notesTimer = null;
    workspace.removed = [];
    state.sensors = false;
    state.timer.end = 0;
    save();
    system.disconnect();
    settings();
    shortcuts.render();
    $('notes').value = state.notes;
    notesLabel();
    weather.refresh(true);
    tabs.refresh();
    say('Settings imported. Reconnect Linux sensors if needed.');
  } catch {
    say('That is not a valid Scarlet Protocol settings export.');
  } finally {
    $('import-file').value = '';
  }
};
window.addEventListener('storage', (e) => {
  if (e.key !== STORAGE_KEY) return;
  const draft = notesTimer ? $('notes').value : null;
  state = loadState();
  if (draft !== null) state.notes = draft;
  settings();
  shortcuts.render();
  if (draft === null && $('notes').value !== state.notes) {
    $('notes').value = state.notes;
    notesLabel();
  }
  weather.refresh();
  tabs.refresh();
});
document.addEventListener('visibilitychange', () => {
  motion();
  system.updateVisibility();
  if (!document.hidden) {
    clock();
    timerRender();
    weather.refresh();
    tabs.refresh();
  }
});
reduced.addEventListener('change', motion);
settings();
shortcuts.render();
notesLabel();
weather.start();
tabs.start();
system.start();
setInterval(() => {
  if (!document.hidden) {
    clock();
    timerRender();
  }
}, 1000);

// Chrome's extension Options action opens the same local Customize controls.
function openScarletOptions() {
  if (location.hash !== '#customize') return;
  if (!$('settings-dialog').open) $('customize').click();
  history.replaceState(null, '', location.pathname);
}
window.addEventListener('hashchange', openScarletOptions);
openScarletOptions();
