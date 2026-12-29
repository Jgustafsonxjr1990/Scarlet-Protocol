// Local line icons inherit the same focus, contrast and hover colors as text.
const paths = {
  command: 'M9 9H6a3 3 0 1 1 3-3v12a3 3 0 1 1-3-3h12a3 3 0 1 1-3 3V6a3 3 0 1 1 3 3H9',
  settings: 'M3 6h4m4 0h10M3 12h12m4 0h2M3 18h5m4 0h9M7 4h4v4H7zM15 10h4v4h-4zM8 16h4v4H8z',
  pause: 'M8 5v14m8-14v14',
  play: 'M6 4l14 8-14 8z',
  expand: 'M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5',
  back: 'M2 12 12 2.5l2.3 2.4L8.1 10.4H22v3.2H8.1l6.2 5.5L12 21.5Z',
  search: 'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0m-2 5 6 6',
  arrow: 'M22 12 12 2.5 9.7 4.9l6.2 5.5H2v3.2h13.9l-6.2 5.5L12 21.5Z',
  up: 'M12 2.1 2.6 12l2.3 2.3 5.5-6.1V22h3.2V8.2l5.5 6.1 2.3-2.3Z',
  down: 'M12 21.9 2.6 12l2.3-2.3 5.5 6.1V2h3.2v13.8l5.5-6.1 2.3 2.3Z',
  plus: 'M5 12h14M12 5v14',
  pulse: 'M2 12h5l3-8 4 16 3-8h5',
  chip: 'M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3',
  trend: 'M3 4v16h18M6 15l5-6 4 3 6-8m-5 0h5v5',
  tabs: 'M3 6h8l2.5 3H21v10H3zM14 5h6',
  checklist: 'M3 6l2 2 4-5M3 13l2 2 4-5M3 20l2 2 4-5M12 6h9m-9 7h9m-9 7h9',
  cloud: 'M7 18a5 5 0 0 1-.5-10 6.5 6.5 0 0 1 12 2A4 4 0 0 1 18 18H7z',
  timer: 'M20 14a8 8 0 1 1-16 0 8 8 0 1 1 16 0M9 2h6m-3 0v4m6 2 2-2m-8 4v4l3 2',
  note: 'M5 3h14v12l-6 6H5zM13 21v-6h6M8 8h8m-8 4h4',
  grid: 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  edit: 'M4 16 17 3l4 4L8 20l-5 1zM14 6l4 4',
  close: 'M5 5l14 14M19 5 5 19',
  pin: 'M9 3h6m-5 0-1 8-3 3v1h12v-1l-3-3-1-8m-2 12v7',
  link: 'M10 14l4-4m-1-4 2-2a4 4 0 0 1 6 6l-3 3a4 4 0 0 1-6 0m-1 5-2 2a4 4 0 0 1-6-6l3-3a4 4 0 0 1 6 0'
};
export function icon(key) {
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  svg.classList.add('icon');
  if (['arrow', 'back', 'up', 'down'].includes(key)) svg.classList.add('direction');
  const path = document.createElementNS(ns, 'path');
  path.setAttribute('d', paths[key]);
  svg.append(path);
  return svg;
}
document.querySelectorAll('[data-icon]').forEach((el) => el.replaceWith(icon(el.dataset.icon)));
