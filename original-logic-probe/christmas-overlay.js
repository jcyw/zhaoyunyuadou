(function () {
  const params = new URLSearchParams(location.search);
  const disabled = params.get('theme') === 'original';
  const manifest = window.__CHRISTMAS_MANIFEST__ || { files: {} };
  const files = manifest.files || {};
  const decodedBase = new URL('../apk-analysis/decoded/', location.href).href;
  const themeBase = new URL('../christmas-theme/', location.href).href;
  const hitSet = new Set();

  window.__christmasOverlay = {
    enabled: !disabled,
    decodedBase,
    themeBase,
    manifestCount: Object.keys(files).length,
    get hits() {
      return Array.from(hitSet);
    }
  };

  if (disabled || !window.Laya || !Laya.URL || typeof Laya.URL.formatURL !== 'function') {
    return;
  }

  const origFormatURL = Laya.URL.formatURL.bind(Laya.URL);
  Laya.URL.formatURL = function (url, base) {
    const formatted = origFormatURL(url, base);
    if (typeof formatted !== 'string' || !formatted.startsWith(decodedBase)) {
      return formatted;
    }
    const tail = formatted.slice(decodedBase.length);
    const qIdx = tail.indexOf('?');
    const hIdx = tail.indexOf('#');
    let cut = tail.length;
    if (qIdx !== -1 && qIdx < cut) cut = qIdx;
    if (hIdx !== -1 && hIdx < cut) cut = hIdx;
    const rel = tail.slice(0, cut);
    const hash = files[rel];
    if (!hash) {
      return formatted;
    }
    hitSet.add(rel);
    return themeBase + rel + '?v=' + hash.slice(0, 8);
  };
})();
