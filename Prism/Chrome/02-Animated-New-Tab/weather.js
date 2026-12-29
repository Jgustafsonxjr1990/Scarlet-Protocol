const $ = (id) => document.getElementById(id);
const origins = ['https://api.open-meteo.com/*', 'https://geocoding-api.open-meteo.com/*'];
const descriptions = {
  0: 'Clear sky',
  1: 'Mainly clear',
  2: 'Partly cloudy',
  3: 'Overcast',
  45: 'Fog',
  48: 'Freezing fog',
  51: 'Light drizzle',
  53: 'Drizzle',
  55: 'Heavy drizzle',
  56: 'Freezing drizzle',
  57: 'Freezing drizzle',
  61: 'Light rain',
  63: 'Rain',
  65: 'Heavy rain',
  66: 'Freezing rain',
  67: 'Freezing rain',
  71: 'Light snow',
  73: 'Snow',
  75: 'Heavy snow',
  77: 'Snow grains',
  80: 'Rain showers',
  81: 'Rain showers',
  82: 'Heavy showers',
  85: 'Snow showers',
  86: 'Heavy snow showers',
  95: 'Thunderstorm',
  96: 'Thunderstorm with hail',
  99: 'Thunderstorm with hail'
};
const weatherCode = (n) => descriptions[n] || 'Conditions unavailable';
const cacheKey = 'scarlet-weather-v5';
function drawWeatherSymbol(code) {
  const svg = document.querySelector('.weather-symbol'),
    ns = 'http://www.w3.org/2000/svg';
  svg.replaceChildren();
  const shape = (tag, attrs) => {
    const node = document.createElementNS(ns, tag);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    svg.append(node);
  };
  if (code <= 1) {
    shape('circle', { cx: 32, cy: 30, r: 12 });
    shape('path', { d: 'M32 5v7m0 36v7M7 30h7m36 0h7M14 12l5 5m26 26 5 5M14 48l5-5m26-26 5-5' });
    return;
  }
  shape('path', { d: 'M16 43h32a10 10 0 0 0 1-20 17 17 0 0 0-33 5 8 8 0 0 0 0 15z' });
  if (code >= 95) shape('path', { d: 'M34 44l-8 10h9l-5 7' });
  else if (code >= 71 && code <= 86) shape('path', { d: 'M24 49l-3 5m15-5l-3 5m12-5l-3 5' });
  else if (code >= 51) shape('path', { d: 'M23 49l-2 7m13-7l-2 7m13-7l-2 7' });
  else if (code === 45 || code === 48) shape('path', { d: 'M14 49h36M18 56h28' });
}
async function getJSON(url) {
  const ctrl = new AbortController(),
    timeout = setTimeout(() => ctrl.abort(), 8000);
  try {
    const response = await fetch(url, {
      signal: ctrl.signal,
      credentials: 'omit',
      referrerPolicy: 'no-referrer',
      redirect: 'error'
    });
    if (!response.ok) throw Error('Weather service returned ' + response.status);
    return await response.json();
  } finally {
    clearTimeout(timeout);
  }
}
export class Weather {
  constructor(getState, onCity, say) {
    this.getState = getState;
    this.onCity = onCity;
    this.say = say;
    this.last = 0;
    this.pending = false;
    this.request = 0;
    $('forget-city').onclick = () => {
      this.request++;
      this.pending = null;
      this.rendered = null;
      localStorage.removeItem(cacheKey);
      this.onCity(null);
      $('city-results').replaceChildren();
      $('city-query').value = '';
      $('city-status').textContent = '';
      $('city-dialog').close();
    };
    $('choose-city').onclick = () => {
      $('forget-city').hidden = !this.getState().city;
      $('city-dialog').showModal();
      $('city-query').focus();
    };
    $('city-form').onsubmit = (e) => {
      e.preventDefault();
      this.search();
    };
  }
  start() {
    this.refresh();
    setInterval(() => this.refresh(), 60000);
  }
  async permission(ask) {
    if (!globalThis.chrome?.permissions) return false;
    try {
      return ask
        ? await chrome.permissions.request({ origins })
        : await chrome.permissions.contains({ origins });
    } catch {
      return false;
    }
  }
  async search() {
    const name = $('city-query').value.trim();
    if (name.length < 2) {
      $('city-status').textContent = 'Enter at least two characters.';
      return;
    }
    if (!(await this.permission(true))) {
      $('city-status').textContent = 'Allow Open-Meteo access to search and show weather.';
      return;
    }
    $('city-status').textContent = 'Searching…';
    $('city-results').replaceChildren();
    try {
      const url =
          'https://geocoding-api.open-meteo.com/v1/search?count=5&language=en&format=json&name=' +
          encodeURIComponent(name),
        data = await getJSON(url);
      if (!data.results?.length) {
        $('city-status').textContent = 'No matching cities. Try a nearby city name.';
        return;
      }
      for (const city of data.results) {
        const button = document.createElement('button'),
          detail = document.createElement('small'),
          title = document.createElement('strong');
        title.textContent = city.name;
        detail.textContent = [city.admin1, city.country].filter(Boolean).join(', ');
        button.append(title, detail);
        button.onclick = () => {
          this.onCity({
            name: [city.name, city.admin1, city.country].filter(Boolean).join(', '),
            latitude: city.latitude,
            longitude: city.longitude
          });
          $('city-dialog').close();
          $('city-status').textContent = '';
          this.last = 0;
        };
        $('city-results').append(button);
      }
      $('city-status').textContent = 'Select a location.';
    } catch {
      $('city-status').textContent = 'City search is unavailable. Try again when online.';
    }
  }
  async refresh(force = false) {
    const state = this.getState(),
      city = state.city;
    if (!state.widgets.weather || document.hidden) return;
    $('weather-city').textContent = city?.name || 'Weather';
    if (!city) {
      $('weather-empty').hidden = false;
      $('weather-data').hidden = true;
      $('weather-status').textContent = '';
      $('weather-updated').textContent = '';
      return;
    }
    $('weather-empty').hidden = true;
    const unit = state.units,
      identity = [city.latitude, city.longitude, unit].join(':');
    let cached;
    try {
      cached = JSON.parse(localStorage.getItem(cacheKey) || 'null');
    } catch {}
    if (cached?.identity === identity && Date.now() - cached.time < 900000 && !force) {
      this.render(cached.data, cached.time, identity);
      return;
    }
    if (this.pending === identity) return;
    this.pending = identity;
    const current = ++this.request;
    if (this.rendered !== identity) {
      $('weather-data').hidden = true;
      $('weather-updated').textContent = '';
    }
    try {
      if (!(await this.permission(false))) {
        if (current === this.request)
          $('weather-status').textContent = 'Select Choose city and allow Open-Meteo access.';
        return;
      }
      if (current !== this.request) return;
      $('weather-status').textContent = 'Updating conditions…';
      const query = new URLSearchParams({
        latitude: String(city.latitude),
        longitude: String(city.longitude),
        current:
          'temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m',
        daily: 'weather_code,temperature_2m_max,temperature_2m_min',
        timezone: 'auto',
        forecast_days: '3',
        temperature_unit: unit,
        wind_speed_unit: 'mph'
      });
      const data = await getJSON('https://api.open-meteo.com/v1/forecast?' + query);
      if (
        current !== this.request ||
        this.getState().city?.latitude !== city.latitude ||
        this.getState().city?.longitude !== city.longitude ||
        this.getState().units !== unit
      )
        return;
      if (!Number.isFinite(data.current?.temperature_2m)) throw Error();
      this.last = Date.now();
      try {
        localStorage.setItem(cacheKey, JSON.stringify({ identity, time: this.last, data }));
      } catch {}
      this.render(data, this.last, identity);
    } catch {
      if (current === this.request)
        $('weather-status').textContent = 'Live weather is unavailable. Try again later.';
    } finally {
      if (current === this.request) this.pending = null;
    }
  }
  render(data, time, identity) {
    this.rendered = identity;
    const curr = data.current,
      daily = data.daily,
      unit = this.getState().units === 'celsius' ? '°C' : '°F';
    $('weather-data').hidden = false;
    $('weather-empty').hidden = true;
    $('weather-temp').textContent = Math.round(curr.temperature_2m) + unit;
    $('weather-condition').textContent = weatherCode(curr.weather_code);
    drawWeatherSymbol(curr.weather_code);
    $('weather-facts').replaceChildren();
    for (const [label, value] of [
      ['Feels like', Math.round(curr.apparent_temperature) + unit],
      ['Humidity', Math.round(curr.relative_humidity_2m) + '%'],
      ['Wind', Math.round(curr.wind_speed_10m) + ' mph'],
      ['Observed', curr.time?.slice(11) || 'Now']
    ]) {
      const cell = document.createElement('div'),
        key = document.createElement('span'),
        val = document.createElement('b');
      key.textContent = label;
      val.textContent = value;
      cell.append(key, val);
      $('weather-facts').append(cell);
    }
    $('forecast').replaceChildren();
    if (daily?.time)
      daily.time.slice(0, 3).forEach((day, i) => {
        const el = document.createElement('div'),
          label = document.createElement('span');
        label.textContent =
          i === 0
            ? 'Today'
            : i === 1
              ? 'Tomorrow'
              : new Date(day + 'T12:00:00').toLocaleDateString(undefined, { weekday: 'short' });
        el.append(
          label,
          Math.round(daily.temperature_2m_max[i]) +
            ' / ' +
            Math.round(daily.temperature_2m_min[i]) +
            unit
        );
        el.title = weatherCode(daily.weather_code[i]);
        $('forecast').append(el);
      });
    $('weather-status').textContent = '';
    $('weather-updated').textContent =
      'Updated ' + new Date(time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }
}
