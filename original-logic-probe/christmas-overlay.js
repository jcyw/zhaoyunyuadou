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

  if (disabled || !window.Laya) {
    return;
  }

  // 1. Incremental URL overlay via Laya.URL.formatURL
  if (Laya.URL && typeof Laya.URL.formatURL === 'function') {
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
  }

  // 2. Display-only text mapping (never mutates underlying bundle keys or save data)
  const EXACT_UNIT_MAP = {
    '刀': '糖',
    '弓': '雪',
    '枪': '铃',
    '骑': '鹿'
  };

  const PHRASE_MAP = [
    ['赵云与阿斗', '平安夜护礼'],
    ['神赵云', '极光圣诞老人'],
    ['红面刘备', '红袍大长老'],
    ['赵云', '圣诞老人'],
    ['关羽', '胡桃夹子王'],
    ['张飞', '姜饼大将军'],
    ['马超', '红鼻鲁道夫'],
    ['黄忠', '星光弓手'],
    ['吕布', '冰霜雪人王'],
    ['董卓', '贪吃雪怪王'],
    ['华雄', '极地熊卫'],
    ['张辽', '北风骑士'],
    ['黄盖', '壁炉守卫'],
    ['忠平', '铃铛乐手'],
    ['关平', '糖果仙子'],
    ['阿斗', '圣诞礼盒'],
    ['巨鹿', '雪夜村'],
    ['虎牢关', '糖果镇'],
    ['云梦泽', '极光谷'],
    ['赤壁', '北极星钟楼'],
    ['军士', '雪童'],
    ['校尉', '精灵'],
    ['少将', '姜饼兵'],
    ['中将', '糖果匠'],
    ['上将', '驯鹿卫'],
    ['大将', '铃铛使'],
    ['元帅', '星光骑'],
    ['诸侯', '雪橇长'],
    ['霸主', '极光官'],
    ['君主', '圣诞王'],
    ['皇帝', '极地尊'],
    ['征召士兵', '召唤圣诞伙伴'],
    ['征兵', '召唤'],
    ['粮食', '姜饼'],
    ['双倍金币', '双倍铃铛币'],
    ['金币', '铃铛币'],
    ['体力', '热可可']
  ];

  function mapDisplayText(val) {
    if (typeof val !== 'string' || !val) return val;
    if (EXACT_UNIT_MAP[val]) return EXACT_UNIT_MAP[val];
    let out = val;
    // Handle unit info headers like "刀 (Lv.1)"
    if (/^[刀弓枪骑](\s*\(Lv\.\d+\))$/.test(out)) {
      return EXACT_UNIT_MAP[out[0]] + out.slice(1);
    }
    for (let i = 0; i < PHRASE_MAP.length; i++) {
      const pair = PHRASE_MAP[i];
      if (out.indexOf(pair[0]) !== -1) {
        out = out.split(pair[0]).join(pair[1]);
      }
    }
    return out;
  }

  function patchTextSetter(ctor) {
    if (!ctor || !ctor.prototype) return;
    const desc = Object.getOwnPropertyDescriptor(ctor.prototype, 'text');
    if (!desc || typeof desc.set !== 'function') return;
    Object.defineProperty(ctor.prototype, 'text', {
      configurable: true,
      enumerable: desc.enumerable,
      get: desc.get,
      set: function (v) {
        desc.set.call(this, mapDisplayText(v));
      }
    });
  }

  patchTextSetter(Laya.Text);
  if (Laya.Label && Laya.Label !== Laya.Text) {
    patchTextSetter(Laya.Label);
  }
})();
