import { cpuUsage, saveState } from './state.js';

const $ = (id) => document.getElementById(id);
const resumeKey = 'scarlet-connect-draft';
const draftFields = ['query', 'task-title', 'tab-filter'];
const pct = (n) => (Number.isFinite(n) ? Math.max(0, Math.min(100, n)) : null);
const one = (n) => (Number.isFinite(n) ? Math.round(n) : null);
const formatTraffic = (n) => {
  if (!Number.isFinite(n)) return '—';
  if (n >= 1048576) return (n / 1048576).toFixed(1) + ' MB/s';
  if (n >= 1024) return Math.round(n / 1024) + ' kB/s';
  return Math.round(n) + ' B/s';
};
export class SystemReadings {
  constructor(getState, say, activity) {
    this.activity = activity;
    this.getState = getState;
    this.say = say;
    this.previous = null;
    this.timer = null;
    this.port = null;
    this.native = null;
    this.polling = false;
    this.attempted = false;
    this.requested = false;
    $('connect-sensors').onclick = () => {
      const id = globalThis.chrome?.runtime?.id;
      $('sensor-command').textContent =
        'python3 install.py ' + (id || '<extension ID from chrome://extensions>');
      $('sensor-dialog').showModal();
    };
    $('activate-sensors').onclick = async () => {
      try {
        if (!chrome?.permissions?.request) throw Error();
        const granted = await chrome.permissions.request({ permissions: ['nativeMessaging'] });
        if (!granted) {
          $('sensor-dialog').close();
          this.say('Native messaging permission was not granted.');
          return;
        }
        this.getState().sensors = true;
        saveState(this.getState());
        // Some Chromium builds only expose connectNative to a new document
        // after the first optional grant. Preserve the draft in this tab only.
        if (typeof chrome.runtime.connectNative !== 'function') {
          const fields = Object.fromEntries(draftFields.map((id) => [id, $(id).value]));
          sessionStorage.setItem(resumeKey, JSON.stringify(fields));
          location.reload();
          return;
        }
        this.attempted = false;
        this.requested = true;
        this.connect();
        $('sensor-dialog').close();
      } catch {
        $('sensor-dialog').close();
        this.say('Open this page as the installed Chrome extension to connect Linux sensors.');
      }
    };
    $('disable-sensors').onclick = () => {
      this.getState().sensors = false;
      saveState(this.getState());
      this.disconnect();
      this.renderNative();
      $('sensor-dialog').close();
    };
  }
  start() {
    const pending = sessionStorage.getItem(resumeKey);
    if (pending) {
      sessionStorage.removeItem(resumeKey);
      try {
        const fields = JSON.parse(pending);
        for (const id of draftFields) if (typeof fields[id] === 'string') $(id).value = fields[id];
      } catch {}
    }
    this.updateVisibility();
    if (this.getState().sensors && globalThis.chrome?.permissions?.contains)
      chrome.permissions
        .contains({ permissions: ['nativeMessaging'] })
        .then((ok) => {
          if (ok) {
            this.requested = true;
            this.connect();
          } else this.status('Linux sensors need permission again. Use Connect sensors.');
        })
        .catch(() => {});
  }
  status(message) {
    $('sensor-status').textContent = message;
    $('connection-status').textContent = this.native ? 'LINUX SENSORS ONLINE' : 'LOCAL WORKSPACE';
  }
  updateVisibility() {
    const active =
      !document.hidden &&
      !document.body.classList.contains('scene') &&
      this.getState().widgets.system;
    if (active && !this.timer) {
      this.poll();
      this.timer = setInterval(() => this.poll(), 2000);
    } else if (!active && this.timer) {
      clearInterval(this.timer);
      this.timer = null;
      this.previous = null;
    }
    if ((!active || !this.getState().sensors) && this.port) {
      this.disconnect();
      this.attempted = false;
    } else if (active && this.getState().sensors && !this.port && !this.attempted && this.requested)
      this.connect();
  }
  async poll() {
    if (this.polling || !this.getState().widgets.system || document.hidden) return;
    this.polling = true;
    try {
      if (globalThis.chrome?.system?.cpu?.getInfo) {
        const info = await chrome.system.cpu.getInfo();
        const use = cpuUsage(this.previous, info.processors);
        this.previous = info.processors;
        this.display(
          'cpu',
          use === null ? '—' : Math.round(use) + '%',
          info.numOfProcessors + ' logical threads',
          use
        );
      } else this.display('cpu', '—', 'Chrome system API unavailable', null);
      if (globalThis.chrome?.system?.memory?.getInfo) {
        const m = await chrome.system.memory.getInfo(),
          used = m.capacity - m.availableCapacity,
          percent = m.capacity ? (used / m.capacity) * 100 : null;
        this.display(
          'memory',
          percent === null ? '—' : Math.round(percent) + '%',
          (used / 1073741824).toFixed(1) + ' / ' + (m.capacity / 1073741824).toFixed(1) + ' GiB',
          percent
        );
      } else this.display('memory', '—', 'Chrome system API unavailable', null);
      if (this.port)
        try {
          this.port.postMessage({ action: 'sample' });
        } catch {
          this.disconnect();
        }
    } catch {
      this.display('cpu', '—', 'System reading unavailable', null);
      this.display('memory', '—', 'System reading unavailable', null);
    } finally {
      this.polling = false;
    }
  }
  display(key, value, detail, amount) {
    this.activity.sample(key, pct(amount));
    $(key + '-value').textContent = value;
    $(key + '-detail').title = detail;
    $(key + '-detail').textContent = detail;
    $(key + '-meter').style.width = (pct(amount) || 0) + '%';
  }
  connect() {
    if (
      this.port ||
      this.attempted ||
      !this.getState().sensors ||
      document.hidden ||
      document.body.classList.contains('scene') ||
      !this.getState().widgets.system
    )
      return;
    this.attempted = true;
    try {
      const port = chrome.runtime.connectNative('org.scarletprotocol.sensors');
      this.port = port;
      this.requested = true;
      port.onMessage.addListener((message) => {
        if (message?.error) {
          this.status('Sensor helper: ' + String(message.error).slice(0, 130));
          return;
        }
        this.native = message;
        this.renderNative();
        this.status('Linux sensors connected · live local readings');
      });
      port.onDisconnect.addListener(() => {
        if (this.port !== port) return;
        const reason = chrome.runtime.lastError?.message || 'Sensor helper disconnected';
        this.port = null;
        this.native = null;
        this.renderNative();
        this.status(reason.slice(0, 160) + ' · check the extension ID and install command.');
        this.attempted = true;
      });
      this.status('Connecting to Linux sensors…');
      this.poll();
    } catch {
      this.port = null;
      this.status(
        'Sensor helper unavailable · run the included installer, then try Connect again.'
      );
    }
  }
  disconnect() {
    if (this.port) {
      const port = this.port;
      this.port = null;
      try {
        port.disconnect();
      } catch {}
    }
    this.native = null;
    this.renderNative();
    this.status('Add GPU, temperature and network traffic.');
  }
  renderNative() {
    $('system-widget').classList.toggle('connected', Boolean(this.native));
    $('sensor-label').textContent = this.native ? 'Manage sensors' : 'Connect sensors';
    const d = this.native || {},
      gpu = d.gpu || {},
      net = d.network || {},
      temp = Number.isFinite(d.cpu_temp_c)
        ? d.cpu_temp_c
        : Number.isFinite(gpu.temp_c)
          ? gpu.temp_c
          : null,
      converted =
        temp === null
          ? '—'
          : one(this.getState().units === 'celsius' ? temp : (temp * 9) / 5 + 32) +
            '°' +
            (this.getState().units === 'celsius' ? 'C' : 'F');
    this.display(
      'gpu',
      pct(gpu.percent) === null ? '—' : one(gpu.percent) + '%',
      gpu.name || 'GPU reading unavailable',
      gpu.percent
    );
    this.display(
      'temp',
      converted,
      temp === null
        ? 'No supported sensor reported'
        : Number.isFinite(d.cpu_temp_c)
          ? 'CPU package'
          : 'GPU temperature',
      temp === null ? null : Math.min(100, temp)
    );
    $('network-value').textContent = net.interface
      ? formatTraffic(net.rx_bps) + ' / ' + formatTraffic(net.tx_bps)
      : '—';
    $('network-detail').textContent = net.interface
      ? net.interface +
        (net.wireless ? ' · Wi-Fi' : '') +
        (Number.isFinite(net.link_mbps) ? ' · ' + one(net.link_mbps) + ' Mb/s link' : '')
      : 'Connect sensors for live traffic';
    // A connected interface is not a full-speed link. Only draw a relative
    // meter if the host supplies both traffic and a negotiated link rate.
    const peak = Math.max(net.rx_bps, net.tx_bps);
    const use =
      net.interface && net.link_mbps > 0 && Number.isFinite(net.link_mbps)
        ? pct((peak * 8) / (net.link_mbps * 10000))
        : null;
    const rail = $('network-meter');
    rail.parentElement.hidden = use === null;
    rail.parentElement.title =
      use === null ? '' : use.toFixed(1) + '% of link rate in the busier direction';
    rail.style.width = (use ?? 0) + '%';
  }
}
