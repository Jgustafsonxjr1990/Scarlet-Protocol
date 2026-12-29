// Decorative, isolated from page layout. No page data, storage or network calls.
(() => {
  if (window !== window.top || document.contentType !== 'text/html') return;
  function mount() {
    if (!document.documentElement || document.getElementById('scarlet-protocol-web-edges')) return;
    const host = document.createElement('div');
    host.id = 'scarlet-protocol-web-edges';
    host.setAttribute('aria-hidden', 'true');
    host.inert = true;
    host.style.cssText =
      'all:initial!important;position:fixed!important;inset:0!important;pointer-events:none!important;z-index:2147483645!important';
    const root = host.attachShadow({ mode: 'closed' });
    const style = document.createElement('style');
    style.textContent = `
      .rail {
        position:absolute; inset:0; pointer-events:none;
        box-shadow:inset 0 0 0 1px #e41951bf, inset 0 0 5px #ff005151, inset 0 0 16px #ff00512c;
      }
      .rail::before {
        content:""; position:absolute; top:0; left:0; width:100%; height:1px;
        background:#e41951; box-shadow:0 1px 5px #ff0051ad,0 1px 12px #ff00514a;
      }
      @media print, (forced-colors: active) { .rail { display:none } }
    `;
    const rail = document.createElement('div');
    rail.className = 'rail';
    root.append(style, rail);
    document.documentElement.append(host);
    const visibility = () => {
      rail.hidden = Boolean(document.fullscreenElement) || document.hidden;
    };
    document.addEventListener('fullscreenchange', visibility);
    document.addEventListener('visibilitychange', visibility);
    visibility();
  }
  if (document.documentElement) mount();
  else document.addEventListener('DOMContentLoaded', mount, { once: true });
})();
