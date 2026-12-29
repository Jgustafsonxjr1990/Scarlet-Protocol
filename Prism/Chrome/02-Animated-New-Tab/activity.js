// The samples stay in memory. No background worker, polling or persistent log.
const $ = (id) => document.getElementById(id);
const meters = ['cpu', 'memory'];
const labels = { cpu: 'CPU', memory: 'Memory' };
const limit = 30;
export function isHigh(previous, reading) {
  return Number.isFinite(reading) && reading >= (previous ? 70 : 80);
}

export class Activity {
  constructor(getState, save) {
    this.getState = getState;
    this.series = { cpu: [], memory: [] };
    this.high = {};
    this.stopped = true;
    $('pause-graphs').onclick = () => {
      const state = getState();
      state.graphsPaused = !state.graphsPaused;
      save();
      this.motion(false);
    };
    $('history-details').onclick = () => {
      this.details();
      $('history-dialog').showModal();
    };
    $('reset-history').onclick = () => {
      for (const key of meters) {
        this.series[key].length = 0;
        this.draw(key);
      }
      this.details();
    };
  }
  motion(stopped) {
    this.stopped = stopped || this.getState().graphsPaused;
    const button = $('pause-graphs');
    button.disabled = stopped;
    button.textContent = stopped
      ? 'Graphs paused'
      : this.stopped
        ? 'Resume graphs'
        : 'Pause graphs';
    button.setAttribute('aria-label', button.textContent);
    button.title = stopped ? 'Paused with dashboard motion' : button.textContent;
    button.setAttribute('aria-pressed', String(this.stopped));
    if ($('history-dialog').open) this.details();
  }
  sample(key, value) {
    if (!meters.includes(key)) return;
    const high = isHigh(this.high[key], value);
    if (high !== this.high[key]) {
      this.high[key] = high;
      const label = $(key + '-condition');
      label.textContent = high ? 'High' : '';
      label.setAttribute('aria-label', labels[key] + (high ? ' high' : ''));
    }
    if (this.stopped || !Number.isFinite(value) || document.hidden) return;
    const data = this.series[key];
    data.push(value);
    if (data.length > limit) data.shift();
    this.draw(key);
    if ($('history-dialog').open) this.details();
  }
  draw(key) {
    const values = this.series[key];
    const y = (n) => (37 - n * 0.34).toFixed(2);
    // Spread the first few real samples across the chart without padding
    // the series with invented zeroes or interpolated measurements.
    const step = 114 / Math.max(4, values.length - 1);
    const points = values.map(
      (n, i) => (117 - (values.length - 1 - i) * step).toFixed(1) + ',' + y(n)
    );
    $(key + '-history').setAttribute('points', points.join(' '));
    const dot = $(key + '-point');
    dot.toggleAttribute('hidden', values.length === 0);
    if (values.length) dot.setAttribute('cy', y(values.at(-1)));
  }
  details() {
    const plots = $('history-plots');
    plots.replaceChildren();
    for (const key of meters) {
      const data = this.series[key];
      const heading = document.createElement('h3');
      heading.textContent =
        labels[key] + (data.length ? ' · Latest ' + Math.round(data.at(-1)) + '%' : '');
      const summary = document.createElement('p');
      summary.className = 'small';
      if (data.length) {
        const mean = data.reduce((a, b) => a + b) / data.length;
        summary.textContent =
          data.length +
          (data.length === 1 ? ' sample' : ' samples') +
          ' · Average ' +
          Math.round(mean) +
          '% · Peak ' +
          Math.round(Math.max(...data)) +
          '%';
      } else summary.textContent = 'No samples yet';
      const graph = $(key + '-history').ownerSVGElement.cloneNode(true);
      graph.querySelectorAll('[id]').forEach((el) => el.removeAttribute('id'));
      plots.append(heading, graph, summary);
    }
    $('history-summary').textContent = this.stopped
      ? 'Graphs paused. Current values still update.'
      : 'Graphs clear when this tab closes.';
  }
}
