/* ==========================================================================
   त्रिकग्रन्थावली — Trika Grantha Library Reader
   Zero-build ES Module reader driven by data/catalog.json & chapter JSONs
   ========================================================================== */

const GITHUB_BLOB_BASE = 'https://github.com/lokeshh/trika_g/blob/main/';
const STORAGE_KEY = 'trika-reader-prefs-v1';
const THEMES = ['paper', 'sepia', 'night'];
const THEME_LABELS = {
  paper: 'पत्रम् (Paper)',
  sepia: 'भूर्जपत्रम् (Sepia)',
  night: 'रात्रिः (Night)',
};

const state = {
  catalog: null,
  chapter: null,
  translationItems: [],
  activeTranslationIdx: -1,
  activeDataFile: null,
  activeSectionId: null,
  suppressUrlSync: false,
  lineMap: {},
  expandedDrawers: new Set(),
  prefs: {
    theme: 'paper',
    fontSize: 1.08,
    trLang: 'en',
    sidebarCollapsed: window.innerWidth <= 1024,
  },
  search: {
    query: '',
    matches: [],
    currentIndex: -1,
  },
};

// Elements
const els = {
  html: document.documentElement,
  body: document.body,
  layout: document.getElementById('layout'),
  sidebar: document.getElementById('sidebar'),
  sidebarToggle: document.getElementById('sidebarToggle'),
  sidebarBackdrop: document.getElementById('sidebarBackdrop'),
  siteTitle: document.getElementById('siteTitle'),
  topbarBreadcrumb: document.getElementById('topbarBreadcrumb'),
  catalogTree: document.getElementById('catalogTree'),
  sectionNav: document.getElementById('sectionNav'),
  readerContent: document.getElementById('readerContent'),
  fontDecBtn: document.getElementById('fontDecBtn'),
  fontIncBtn: document.getElementById('fontIncBtn'),
  themeBtn: document.getElementById('themeBtn'),
  themeIcon: document.getElementById('themeIcon'),
  searchToggleBtn: document.getElementById('searchToggleBtn'),
  searchStrip: document.getElementById('searchStrip'),
  searchInput: document.getElementById('searchInput'),
  searchStatus: document.getElementById('searchStatus'),
  searchPrevBtn: document.getElementById('searchPrevBtn'),
  searchNextBtn: document.getElementById('searchNextBtn'),
  searchCloseBtn: document.getElementById('searchCloseBtn'),
  progressFill: document.getElementById('progressFill'),
  infoBtn: document.getElementById('infoBtn'),
  infoModal: document.getElementById('infoModal'),
  infoCloseBtn: document.getElementById('infoCloseBtn'),
  infoModalBody: document.getElementById('infoModalBody'),
  translationPanel: document.getElementById('translationPanel'),
  tpLayerBadge: document.getElementById('tpLayerBadge'),
  tpRef: document.getElementById('tpRef'),
  tpCounter: document.getElementById('tpCounter'),
  tpPrevBtn: document.getElementById('tpPrevBtn'),
  tpNextBtn: document.getElementById('tpNextBtn'),
  tpCloseBtn: document.getElementById('tpCloseBtn'),
  tpSanskrit: document.getElementById('tpSanskrit'),
  tpTrLabel: document.getElementById('tpTrLabel'),
  tpLangSwitch: document.getElementById('tpLangSwitch'),
  tpEnglish: document.getElementById('tpEnglish'),
  toast: document.getElementById('toast'),
};

function toDevanagariDigits(num) {
  const digits = ['०', '१', '२', '३', '४', '५', '६', '७', '८', '९'];
  return String(num).replace(/\d/g, (d) => digits[Number(d)]);
}

function escapeHtml(str) {
  return String(str)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
}

function escapeRegExp(str) {
  return str.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function loadPrefs() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}');
    if (THEMES.includes(saved.theme)) state.prefs.theme = saved.theme;
    if (typeof saved.fontSize === 'number') {
      state.prefs.fontSize = Math.min(1.5, Math.max(0.88, saved.fontSize));
    }
    if (saved.trLang === 'en' || saved.trLang === 'hi') {
      state.prefs.trLang = saved.trLang;
    }
    if (window.innerWidth > 1024 && typeof saved.sidebarCollapsed === 'boolean') {
      state.prefs.sidebarCollapsed = saved.sidebarCollapsed;
    }
  } catch {
    // ignore storage errors
  }
}

function savePrefs() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state.prefs));
  } catch {
    // ignore storage errors
  }
}

function applyPrefs() {
  els.html.setAttribute('data-theme', state.prefs.theme);
  els.html.style.setProperty('--reader-font-size', `${state.prefs.fontSize.toFixed(2)}rem`);
  updateThemeIcon();

  if (window.innerWidth > 1024) {
    els.layout.classList.toggle('sidebar-collapsed', state.prefs.sidebarCollapsed);
    els.sidebarToggle.setAttribute('aria-expanded', String(!state.prefs.sidebarCollapsed));
    els.sidebarBackdrop.hidden = true;
    els.layout.classList.remove('sidebar-open-mobile');
  } else {
    els.layout.classList.remove('sidebar-collapsed');
  }
}

function updateThemeIcon() {
  if (state.prefs.theme === 'night') {
    els.themeIcon.innerHTML = '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/>';
  } else if (state.prefs.theme === 'sepia') {
    els.themeIcon.innerHTML = '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>';
  } else {
    els.themeIcon.innerHTML = '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>';
  }
}

let toastTimer = null;
function showToast(msg) {
  els.toast.textContent = msg;
  els.toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    els.toast.hidden = true;
  }, 2000);
}

const PRATIKA_VERB_END =
  '(?:व्याचष्टे|व्याख्यातुमारभते|व्याख्यातुमाह|व्याख्यां करोति|व्याख्यास्यन्|' +
  'विवृणोति|करोति|कर्तुमाह|आह|प्रत्याह|कथयति|दर्शयति|सूचयति|साधयति|' +
  'उदाहरति|उपसंहरति|अनुवदति|दूषयति|शंकते|शङ्कते|समर्थयति|प्रतिजानीते|' +
  'आसूत्रयति|उपन्यस्य व्याचष्टे|आक्षेपं करोति|निर्दिशति|निराकरोति|योजयति|' +
  'प्रश्नयति|प्रक्रियां तनोति|प्रक्रियां करोति|स्तौति|वक्तुमाह|निरूपयति|' +
  'परिहरति|प्रदर्शयति|वदति|आक्षिपति|प्रयोजयति|समर्थयितुमाह|तत्राह|अत्राह|' +
  'वक्तुमारभते|अभिप्रायमाह|अर्थमाह|हेतुमाह|फलितमाह|अपवादान्तरमाह|' +
  'पक्षान्तरमाह|प्रतिज्ञां सफलीकरोति|प्रक्रियामाह|योजनां करोति)';

const NON_PRATIKA_WORDS = new Set([
  'तथा', 'यथा', 'अत्र', 'अथ', 'तत्र', 'तस्य', 'इति', 'ततो', 'ततः',
  'किं', 'किम्', 'ननु', 'एवं', 'अतः', 'पुनः', 'अपि', 'च', 'तु', 'वा',
  'तत्', 'स', 'सा', 'अस्ति', 'नास्ति', 'न', 'हि', 'यदि', 'तर्हि', 'कथं',
  'कथम्', 'कुतः', 'यतः', 'यत्', 'एतत्', 'अत्रायं', 'अत्रायम्',
]);

/**
 * Formats Bhāskarī prose by highlighting pratīkas (quoted lemmas from the
 * kārikā or Vimarśinī) in dark orange.
 */
function formatBhaskariProse(rawText) {
  // Use private-use sentinels to avoid double-wrapping or escaping conflicts
  const OPEN = '\uE000';
  const CLOSE = '\uE001';
  let s = rawText;

  // 1. Explicitly single-quoted lemmas ‘...’
  s = s.replace(/‘([^’]{1,90})’/g, `${OPEN}‘$1’${CLOSE}`);

  // 2. Commentary verb (including sandhi endings like अत्राह/समर्थयितुमाह) + lemma + इति / इत्यादि
  const verbRe = new RegExp(
    `(${PRATIKA_VERB_END})\\s+([\\u0900-\\u0963\\u0966-\\u097F\\s]{1,50}?)(\\s+इति(?:ादिना|ादि| पदम्| पदं| पदस्य| भागं| शब्देन| शब्दस्य| वाक्येन| वाक्यं| अवयवं)?)`,
    'g'
  );
  s = s.replace(verbRe, (match, verb, lemma, suf) => {
    const cleanLemma = lemma.trim();
    if (!cleanLemma || cleanLemma.includes(OPEN) || cleanLemma.length > 48 || cleanLemma.split(/\s+/).length > 4) {
      return match;
    }
    return `${verb} ${OPEN}${cleanLemma}${CLOSE}${suf}`;
  });

  // 3. Lemma followed by इति पदं / इति पदस्य / इति भागं / इत्यस्य अर्थः etc.
  const itiPadRe =
    /(^|[।॥?,]\s*)([\u0900-\u0963\u0966-\u097F]+(?:\s+[\u0900-\u0963\u0966-\u097F]+){0,2})(\s+इति\s+(?:पदं|पदम्|पदस्य|पदेन|भागं|भागस्य|शब्दस्य|शब्देन|वाक्येन|वाक्यम्|अवयवं|अवयवस्य|अक्षरेण)|\s+इत्यस्यार्थः?|\s+इत्यस्य\s+(?:अर्थः|व्याख्यां?|अभिप्रायं|तात्पर्यं))/g;
  s = s.replace(itiPadRe, (match, pre, lemma, suf) => {
    const cleanLemma = lemma.trim();
    if (!cleanLemma || cleanLemma.includes(OPEN) || NON_PRATIKA_WORDS.has(cleanLemma)) {
      return match;
    }
    return `${pre}${OPEN}${cleanLemma}${CLOSE}${suf}`;
  });

  // 4. Gloss lemma immediately before em-dash ' — ' (at sentence/clause start)
  const dashRe = /(^|[।॥?,]\s*)([\u0900-\u0963\u0966-\u097F]+(?:\s+[\u0900-\u0963\u0966-\u097F]+){0,2})\s+—\s+/g;
  s = s.replace(dashRe, (match, pre, lemma) => {
    const cleanLemma = lemma.trim();
    if (
      !cleanLemma ||
      cleanLemma.includes(OPEN) ||
      cleanLemma.length > 40 ||
      NON_PRATIKA_WORDS.has(cleanLemma) ||
      /(?:तथा|यथा|दर्शयति|वक्ष्यति|उदाहरति|उक्तम्|श्रुतिः|दत्तम्|तदुक्तम्|यथोक्तम्)$/.test(cleanLemma)
    ) {
      return match;
    }
    return `${pre}${OPEN}${cleanLemma}${CLOSE} — `;
  });

  return escapeHtml(s)
    .replaceAll(OPEN, '<span class="pratika">')
    .replaceAll(CLOSE, '</span>');
}

function blockTextLength(block) {
  if (Array.isArray(block.sentences)) {
    return block.sentences.reduce((sum, item) => sum + (item.text ? item.text.length : 0), 0);
  }
  return block.text ? block.text.length : 0;
}

function sectionHasTranslations(sec) {
  if ((sec.verses || []).some((v) => v && typeof v === 'object' && (v.en || v.hi))) return true;
  for (const field of ['avataranika', 'vimarsini']) {
    for (const b of sec[field] || []) {
      if (b.en || b.hi) return true;
      if (Array.isArray(b.sentences) && b.sentences.some((item) => item.en || item.hi)) return true;
    }
  }
  return false;
}

function renderBlocks(blocks, isBhaskari = false, trCtx = null) {
  let itemCursor = 0;
  return blocks
    .map((block) => {
      if (block.type === 'subheading') {
        return `<h4 class="commentary-subheading">${escapeHtml(block.text)}</h4>`;
      }
      if (block.type === 'verse') {
        if (trCtx && (block.en !== undefined || block.hi !== undefined)) {
          const idx = trCtx.register({
            layer: trCtx.layer,
            layerLabel: trCtx.layerLabel,
            ref: `${trCtx.sectionNumber} · पद्यम्`,
            sa: block.text,
            en: block.en,
            hi: block.hi,
            sectionId: trCtx.sectionId,
            drawerKeys: trCtx.drawerKeys,
          });
          itemCursor += 1;
          return `<blockquote class="commentary-quote translatable" role="button" tabindex="0" data-tr-idx="${idx}" title="Click for translation">${escapeHtml(block.text)}</blockquote>`;
        }
        return `<blockquote class="commentary-quote">${escapeHtml(block.text)}</blockquote>`;
      }
      if (block.type === 'colophon') {
        if (trCtx && (block.en !== undefined || block.hi !== undefined)) {
          const idx = trCtx.register({
            layer: trCtx.layer,
            layerLabel: trCtx.layerLabel,
            ref: `${trCtx.sectionNumber} · पुष्पिका`,
            sa: block.text,
            en: block.en,
            hi: block.hi,
            sectionId: trCtx.sectionId,
            drawerKeys: trCtx.drawerKeys,
          });
          itemCursor += 1;
          return `<div class="commentary-colophon translatable" role="button" tabindex="0" data-tr-idx="${idx}" title="Click for translation">${escapeHtml(block.text)}</div>`;
        }
        return `<div class="commentary-colophon">${escapeHtml(block.text)}</div>`;
      }
      if (!isBhaskari && Array.isArray(block.sentences)) {
        const html = block.sentences
          .map((item) => {
            const sent = item.text || '';
            if (!trCtx || (item.en === undefined && item.hi === undefined)) return escapeHtml(sent);
            const idx = trCtx.register({
              layer: trCtx.layer,
              layerLabel: trCtx.layerLabel,
              ref: `${trCtx.sectionNumber} · वाक्यम् ${toDevanagariDigits(itemCursor + 1)}`,
              sa: sent,
              en: item.en,
              hi: item.hi,
              sectionId: trCtx.sectionId,
              drawerKeys: trCtx.drawerKeys,
            });
            itemCursor += 1;
            return `<span class="translatable" role="button" tabindex="0" data-tr-idx="${idx}" title="Click for translation">${escapeHtml(sent)}</span>`;
          })
          .join(' ');
        return `<p class="commentary-prose">${html}</p>`;
      }
      const html = isBhaskari ? formatBhaskariProse(block.text) : escapeHtml(block.text);
      return `<p class="commentary-prose">${html}</p>`;
    })
    .join('');
}

function buildSectionLineMap(rawText) {
  const map = {};
  const lines = rawText.split('\n');
  let inSections = false;
  let sectionIndent = null;
  let currentId = null;
  const fieldRe = /^(\s*)"(id|avataranika|avataranikaTika|verses|vimarsini|bhaskari)":\s*/;

  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i];
    if (!inSections) {
      if (/^\s*"sections":\s*\[/.test(line)) inSections = true;
      continue;
    }
    const m = line.match(fieldRe);
    if (!m) continue;
    const indent = m[1].length;
    const key = m[2];
    if (key === 'id') {
      if (sectionIndent === null) sectionIndent = indent;
      if (indent === sectionIndent) {
        const idMatch = line.match(/"id":\s*"([^"]+)"/);
        if (idMatch) {
          currentId = idMatch[1];
          map[currentId] = { _section: i + 1 };
        }
      }
    } else if (currentId && indent === sectionIndent) {
      map[currentId][key] = i + 1;
    }
  }
  return map;
}

function renderEditLink(secId, field, label) {
  if (!state.activeDataFile) return '';
  const secLines = state.lineMap[secId] || {};
  const line = secLines[field] || secLines._section;
  const url = `${GITHUB_BLOB_BASE}${state.activeDataFile}${line ? `#L${line}` : ''}`;
  const lineHint = line ? ` (line ${line})` : '';
  return `<a class="edit-link-btn" href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer" title="Edit ${escapeHtml(label)} on GitHub${lineHint}" aria-label="Edit ${escapeHtml(label)} on GitHub${lineHint}"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg></a>`;
}

function renderCollapsibleDrawer({ key, layer, title, subtitle, iconChar, collapseLabel, bodyHtml, extraHtml = '', editHtml = '', isSubBar = false, showBottomClose = false }) {
  const cls = [
    'tika-section',
    `layer-${layer}`,
    isSubBar ? 'tika-subbar' : '',
  ].filter(Boolean).join(' ');

  return `
    <div class="${cls}" data-drawer-section="${escapeHtml(key)}" data-drawer-layer="${escapeHtml(layer)}">
      <div class="tika-bar-row">
        <button
          type="button"
          class="tika-toggle-bar"
          id="drawer-btn-${escapeHtml(key)}"
          aria-expanded="false"
          aria-controls="drawer-panel-${escapeHtml(key)}"
          data-drawer-toggle="${escapeHtml(key)}"
        >
          <span class="tika-bar-left">
            <span class="tika-bar-icon" aria-hidden="true">${escapeHtml(iconChar)}</span>
            <span class="tika-bar-titles">
              <span class="tika-bar-title">${escapeHtml(title)}</span>
              <span class="tika-bar-meta">${escapeHtml(subtitle)}</span>
            </span>
          </span>
          <span class="tika-bar-right">
            <svg class="tika-chevron" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M6 9l6 6 6-6" />
            </svg>
          </span>
        </button>
        ${editHtml}
      </div>
      <div class="tika-panel" id="drawer-panel-${escapeHtml(key)}" role="region" aria-labelledby="drawer-btn-${escapeHtml(key)}">
        <div class="tika-panel-inner">
          <div class="tika-content ${layer === 'bhaskari' ? 'bhaskari-text' : 'vimarsini-text'}">
            ${bodyHtml}
          </div>
          ${extraHtml}
          ${
            showBottomClose
              ? `<button type="button" class="tika-collapse-footer" data-drawer-close="${escapeHtml(key)}" aria-label="${escapeHtml(collapseLabel)}" title="${escapeHtml(collapseLabel)}">▲</button>`
              : ''
          }
        </div>
      </div>
    </div>
  `;
}

function renderTikaDrawer({ key, title, blocks, editHtml = '', isSubBar = false }) {
  if (!blocks || blocks.length === 0) return '';
  const count = blocks.filter((b) => b.type !== 'subheading').length;
  const isLong = blocks.reduce((n, b) => n + blockTextLength(b), 0) > 1500;
  return renderCollapsibleDrawer({
    key,
    layer: 'bhaskari',
    title,
    subtitle: `श्रीभास्करकण्ठविरचिता · ${toDevanagariDigits(count)} खण्डाः`,
    iconChar: isSubBar ? 'टी' : 'भा',
    collapseLabel: isSubBar ? 'अवतरणिकाटीकां बंद करें' : 'टीकां बंद करें',
    bodyHtml: renderBlocks(blocks, true),
    editHtml,
    isSubBar,
    showBottomClose: isLong,
  });
}

// ==========================================================================
// URL Hash Routing & State Persistence
// Format: #/<granthaId>/<ahnikaId>[/<sectionId>][?tr=<idx>]
// ==========================================================================
function parseRouteHash(hash = location.hash) {
  const raw = hash.replace(/^#/, '');
  if (!raw || raw === 'top') return {};
  if (raw.startsWith('sec-')) {
    return { sectionId: decodeURIComponent(raw.slice(4)) };
  }
  const clean = raw.replace(/^\/+/, '');
  const [pathPart, queryPart = ''] = clean.split('?');
  const parts = pathPart.split('/').filter(Boolean).map((p) => {
    try { return decodeURIComponent(p); } catch { return p; }
  });
  const params = new URLSearchParams(queryPart);
  const trRaw = params.get('tr');
  const trNum = trRaw !== null && /^\d+$/.test(trRaw) ? Number(trRaw) : null;
  return {
    granthaId: parts[0] || null,
    ahnikaId: parts[1] || null,
    sectionId: parts[2] || null,
    trIdx: trNum,
  };
}

function buildRouteHash({ granthaId, ahnikaId, sectionId = null, trIdx = null }) {
  if (!granthaId || !ahnikaId) return '';
  let path = `#/${encodeURIComponent(granthaId)}/${encodeURIComponent(ahnikaId)}`;
  if (sectionId) path += `/${encodeURIComponent(sectionId)}`;
  if (typeof trIdx === 'number' && trIdx >= 0) path += `?tr=${trIdx}`;
  return path;
}

function syncUrl({ push = false } = {}) {
  if (state.suppressUrlSync || !state.chapter) return;
  const trIdx = state.activeTranslationIdx >= 0 ? state.activeTranslationIdx : null;
  const nextHash = buildRouteHash({
    granthaId: state.chapter.granthaId,
    ahnikaId: state.chapter.ahnikaId,
    sectionId: state.activeSectionId,
    trIdx,
  });
  if (!nextHash || location.hash === nextHash) return;
  if (push) {
    history.pushState(null, '', nextHash);
  } else {
    history.replaceState(null, '', nextHash);
  }
}

function findChapterFile(granthaId, ahnikaId) {
  if (!state.catalog) return null;
  const granthas = state.catalog.granthas || [];
  if (granthaId && ahnikaId) {
    for (const g of granthas) {
      if (g.id !== granthaId) continue;
      for (const ad of g.adhikaras || []) {
        for (const ah of ad.ahnikas || []) {
          if (ah.id === ahnikaId) return ah.dataFile;
        }
      }
    }
  }
  if (granthaId && !ahnikaId) {
    const g = granthas.find((x) => x.id === granthaId);
    const first = g?.adhikaras?.[0]?.ahnikas?.[0]?.dataFile;
    if (first) return first;
  }
  return granthas[0]?.adhikaras?.[0]?.ahnikas?.[0]?.dataFile || null;
}

function setActiveNavSection(sectionId) {
  els.sectionNav.querySelectorAll('a').forEach((link) => {
    link.classList.toggle('active', link.dataset.sectionId === sectionId);
  });
}

function renderCatalog() {
  if (!state.catalog) return;
  els.siteTitle.textContent = state.catalog.siteTitle || 'त्रिकग्रन्थावली';
  const granthas = state.catalog.granthas || [];
  if (!granthas.length) {
    els.catalogTree.innerHTML = '';
    return;
  }

  let activeGrantha = granthas[0];
  for (const g of granthas) {
    const matches = (g.adhikaras || []).some((ad) =>
      (ad.ahnikas || []).some((ah) => ah.dataFile === state.activeDataFile)
    );
    if (matches) {
      activeGrantha = g;
      break;
    }
  }

  const optionsHtml = granthas
    .map((g) => `<option value="${escapeHtml(g.id)}" ${g.id === activeGrantha.id ? 'selected' : ''}>${escapeHtml(g.title)}</option>`)
    .join('');

  const pickerHtml = granthas.length > 1
    ? `
      <div class="catalog-grantha-picker">
        <div class="catalog-select-wrap">
          <div class="catalog-select-display" aria-hidden="true">
            <span class="catalog-select-text">${escapeHtml(activeGrantha.title)}</span>
            <svg class="catalog-select-chevron" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <polyline points="6 9 12 15 18 9"/>
            </svg>
          </div>
          <select id="granthaSelect" class="catalog-grantha-select" aria-label="Select grantha">
            ${optionsHtml}
          </select>
        </div>
        ${activeGrantha.subtitle ? `<span class="catalog-grantha-sub">${escapeHtml(activeGrantha.subtitle)}</span>` : ''}
      </div>
    `
    : `
      <div class="catalog-grantha-title">
        ${escapeHtml(activeGrantha.title)}
        ${activeGrantha.subtitle ? `<span class="catalog-grantha-sub">${escapeHtml(activeGrantha.subtitle)}</span>` : ''}
      </div>
    `;

  const adhikarasHtml = (activeGrantha.adhikaras || [])
    .map((ad) => {
      const ahnikasHtml = (ad.ahnikas || [])
        .map((ah) => {
          const isActive = ah.dataFile === state.activeDataFile;
          return `
            <button type="button" class="catalog-ahnika-btn ${isActive ? 'active' : ''}" data-file="${escapeHtml(ah.dataFile)}">
              <span>${escapeHtml(ah.title)}</span>
            </button>
          `;
        })
        .join('');
      return `
        <div class="catalog-adhikara">
          <div class="catalog-adhikara-title">${escapeHtml(ad.title)} (${escapeHtml(ad.number)})</div>
          ${ahnikasHtml}
        </div>
      `;
    })
    .join('');

  els.catalogTree.innerHTML = `
    <div class="catalog-grantha">
      ${pickerHtml}
      ${adhikarasHtml}
    </div>
  `;

  const granthaSelect = els.catalogTree.querySelector('#granthaSelect');
  if (granthaSelect) {
    granthaSelect.addEventListener('change', () => {
      const chosen = granthas.find((g) => g.id === granthaSelect.value);
      const firstFile = chosen?.adhikaras?.[0]?.ahnikas?.[0]?.dataFile;
      if (firstFile && firstFile !== state.activeDataFile) {
        loadChapter(firstFile, { push: true });
      }
    });
  }

  els.catalogTree.querySelectorAll('.catalog-ahnika-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const file = btn.dataset.file;
      if (file && file !== state.activeDataFile) {
        loadChapter(file, { push: true });
      }
      if (window.innerWidth <= 1024) closeMobileSidebar();
    });
  });
}

function renderSectionNav(sections) {
  els.sectionNav.innerHTML = sections
    .map((sec) => {
      const shortNum = sec.kind === 'mangala' ? (sec.id === 'mangala' ? 'मङ्गल' : 'आ.म.') : sec.number;
      return `
        <a href="#sec-${escapeHtml(sec.id)}" data-section-id="${escapeHtml(sec.id)}">
          <span class="nav-num">${escapeHtml(shortNum)}</span>
          <span class="nav-title">${escapeHtml(sec.title)}</span>
        </a>
      `;
    })
    .join('');

  els.sectionNav.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      const secId = link.dataset.sectionId;
      if (secId) {
        state.activeSectionId = secId;
        setActiveNavSection(secId);
        syncUrl({ push: true });
        document.getElementById(`sec-${secId}`)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
      if (window.innerWidth <= 1024) closeMobileSidebar();
    });
  });
}

function renderChapter(data) {
  state.chapter = data;
  state.expandedDrawers.clear();
  state.translationItems = [];
  closeTranslationPanel();

  const registerTr = (item) => {
    const idx = state.translationItems.length;
    state.translationItems.push({ ...item, idx });
    return idx;
  };
  const hasTranslations = data.sections.some(sectionHasTranslations);

  document.title = `${data.granthaTitle} — ${data.ahnikaTitle}`;
  els.topbarBreadcrumb.textContent = `${data.granthaTitle} · ${data.adhikaraTitle} ${data.ahnikaNumber}`;

  const mulaLabel = data.layers?.mulaLabel || 'कारिका';
  const comLabel = data.layers?.commentaryLabel || 'विमर्शिनी';
  const comIcon = data.layers?.commentaryIcon || 'वि';
  const comSubtitle = data.layers?.commentarySubtitle || 'श्रीमदाचार्याभिनवगुप्तकृता';
  const comCollapseLabel = data.layers?.commentaryCollapseLabel || 'विमर्शिनीं बंद करें';
  const subLabel = data.layers?.subcommentaryLabel !== undefined
    ? data.layers.subcommentaryLabel
    : (data.authors?.tika ? 'भास्करीटीका' : null);

  const mulaPlural = mulaLabel === 'सूत्रम्' ? 'सूत्राणि' : 'कारिकाः';
  const heroHintText = hasTranslations
    ? `सर्वाः कारिकाः दृश्यन्ते · किसी कारिका या ${comLabel} वाक्य पर क्लिक कर आङ्ग्लानुवादः दाहिनी ओर देखें`
    : (subLabel
        ? `${mulaLabel === 'सूत्रम्' ? 'सर्वाणि' : 'सर्वाः'} ${mulaPlural} दृश्यन्ते · अवतरणिका-${comLabel}-${subLabel}ः पट्टिकानुदनेन उद्घाटयन्तु`
        : `${mulaLabel === 'सूत्रम्' ? 'सर्वाणि' : 'सर्वाः'} ${mulaPlural} दृश्यन्ते · ${comLabel} पट्टिकानुदनेन उद्घाटयन्तु`);

  const heroAuthorsHtml = [
    data.authors?.mula ? `<span class="hero-author-item">मूलम् — <strong>${escapeHtml(data.authors.mula)}</strong></span>` : '',
    data.authors?.vimarsini ? `<span class="hero-author-item">${escapeHtml(comLabel)} — <strong>${escapeHtml(data.authors.vimarsini)}</strong></span>` : '',
    subLabel && data.authors?.tika ? `<span class="hero-author-item">${escapeHtml(subLabel)} — <strong>${escapeHtml(data.authors.tika)}</strong></span>` : '',
  ].filter(Boolean).join('\n        ');

  const normSa = (s) => (s || '').replace(/[:ः\s]/g, '');
  const showAdhikara = Boolean(
    data.adhikaraTitle && !normSa(data.ahnikaTitle).includes(normSa(data.adhikaraTitle))
  );

  const heroHtml = `
    <header class="chapter-hero">
      <div class="hero-ornament">ॐ नमः संविद्वपुषे शिवाय</div>
      <h1 class="hero-title">${escapeHtml(data.granthaTitle)}</h1>
      ${showAdhikara ? `<p class="hero-adhikara">${escapeHtml(data.adhikaraTitle)}</p>` : ''}
      <p class="hero-ahnika">${escapeHtml(data.ahnikaTitle)}</p>
      <div class="hero-authors">
        ${heroAuthorsHtml}
      </div>
      <div class="hero-hint">
        <span>${heroHintText}</span>
      </div>
    </header>
  `;

  const cardsHtml = data.sections
    .map((sec) => {
      const hasAvataranika = sec.avataranika && sec.avataranika.length > 0;
      const avTikaHtml = subLabel
        ? renderTikaDrawer({
            key: `av-tika-${sec.id}`,
            title: `${subLabel} — अवतरणिकाटीका`,
            blocks: sec.avataranikaTika,
            editHtml: renderEditLink(sec.id, 'avataranikaTika', `${sec.number} अवतरणिकाटीका`),
            isSubBar: true,
          })
        : '';

      const avTrCtx = hasAvataranika
        ? {
            layer: 'vimarsini',
            layerLabel: 'अवतरणिका',
            sectionId: sec.id,
            sectionNumber: sec.number,
            drawerKeys: [`av-${sec.id}`],
            register: registerTr,
          }
        : null;

      const avataranikaHtml = hasAvataranika
        ? renderCollapsibleDrawer({
            key: `av-${sec.id}`,
            layer: 'vimarsini',
            title: 'अवतरणिका',
            subtitle: `${comLabel} · कारिकापूर्वपीठिका`,
            iconChar: 'अ',
            collapseLabel: 'अवतरणिकां बंद करें',
            bodyHtml: renderBlocks(sec.avataranika, false, avTrCtx),
            extraHtml: avTikaHtml,
            editHtml: renderEditLink(sec.id, 'avataranika', `${sec.number} अवतरणिका`),
            isSubBar: true,
            showBottomClose: false,
          })
        : avTikaHtml;

      const hasKarika = sec.verses && sec.verses.length > 0;
      const karikaHtml = hasKarika
        ? `
          <div class="karika-block">
            <div class="karika-label-row">
              <div class="layer-label">${escapeHtml(mulaLabel)}</div>
              ${renderEditLink(sec.id, 'verses', `${sec.number} ${mulaLabel}`)}
            </div>
            ${sec.verses
              .map((v, vIdx) => {
                const sa = typeof v === 'string' ? v : v.text;
                const en = typeof v === 'string' ? undefined : v.en;
                const hi = typeof v === 'string' ? undefined : v.hi;
                if (en !== undefined || hi !== undefined) {
                  const idx = registerTr({
                    layer: 'karika',
                    layerLabel: mulaLabel,
                    ref: sec.verses.length > 1 ? `${sec.number} · श्लोकः ${toDevanagariDigits(vIdx + 1)}` : sec.number,
                    sa,
                    en,
                    hi,
                    sectionId: sec.id,
                    drawerKeys: [],
                  });
                  return `<p class="karika-verse translatable" role="button" tabindex="0" data-tr-idx="${idx}" title="Click for translation">${escapeHtml(sa)}</p>`;
                }
                return `<p class="karika-verse">${escapeHtml(sa)}</p>`;
              })
              .join('')}
          </div>
        `
        : '';

      const hasVimarsini = sec.vimarsini && sec.vimarsini.length > 0;
      const vimCount = hasVimarsini ? sec.vimarsini.filter((b) => b.type !== 'subheading').length : 0;
      const vimIsLong = hasVimarsini && sec.vimarsini.reduce((n, b) => n + blockTextLength(b), 0) > 1500;
      const vimTitle = sec.kind === 'mangala' ? `${comLabel} — मङ्गलश्लोकाः` : comLabel;
      const bhaskariHtml = subLabel
        ? renderTikaDrawer({
            key: `tika-${sec.id}`,
            title: subLabel,
            blocks: sec.bhaskari,
            editHtml: renderEditLink(sec.id, 'bhaskari', `${sec.number} ${subLabel}`),
            isSubBar: hasVimarsini,
          })
        : '';

      const vimTrCtx = hasVimarsini
        ? {
            layer: 'vimarsini',
            layerLabel: comLabel,
            sectionId: sec.id,
            sectionNumber: sec.number,
            drawerKeys: [`vim-${sec.id}`],
            register: registerTr,
          }
        : null;

      const vimarsiniHtml = hasVimarsini
        ? renderCollapsibleDrawer({
            key: `vim-${sec.id}`,
            layer: 'vimarsini',
            title: vimTitle,
            subtitle: `${comSubtitle} · ${toDevanagariDigits(vimCount)} खण्डाः`,
            iconChar: comIcon,
            collapseLabel: comCollapseLabel,
            bodyHtml: renderBlocks(sec.vimarsini, false, vimTrCtx),
            extraHtml: bhaskariHtml,
            editHtml: renderEditLink(sec.id, 'vimarsini', `${sec.number} ${comLabel}`),
            showBottomClose: vimIsLong,
          })
        : bhaskariHtml;

      return `
        <section class="verse-card kind-${escapeHtml(sec.kind)}" id="sec-${escapeHtml(sec.id)}" data-section-card="${escapeHtml(sec.id)}">
          <div class="card-header">
            <div class="card-badges">
              <span class="badge-primary">${escapeHtml(sec.number)}</span>
              ${sec.localNumber ? `<span class="badge-local">${escapeHtml(sec.localNumber)}</span>` : ''}
              <div class="card-title-group">
                <h2 class="card-title">${escapeHtml(sec.title)}</h2>
                ${sec.subtitle ? `<span class="card-subtitle">${escapeHtml(sec.subtitle)}</span>` : ''}
              </div>
            </div>
            <button type="button" class="anchor-btn" data-copy-anchor="${escapeHtml(sec.id)}" title="Copy link to this section" aria-label="Copy link to ${escapeHtml(sec.title)}">
              <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                <path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/>
                <path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>
              </svg>
            </button>
          </div>

          ${avataranikaHtml}
          ${karikaHtml}
          ${vimarsiniHtml}
        </section>
      `;
    })
    .join('');

  const colophon = data.colophonLine || `॥ इति ${data.ahnikaTitle} समाप्तम् ॥`;
  const footerHtml = `
    <footer class="chapter-footer">
      <div class="footer-ornament">${escapeHtml(colophon)}</div>
      <p class="footer-citation">
        Source: ${escapeHtml(data.source.archive)} — ${escapeHtml(data.source.edition)}.
      </p>
      <button type="button" class="footer-editorial-btn" id="footerEditorialBtn">
        स्रोत एवं सम्पादन-विवरणम् (Editorial Notes)
      </button>
    </footer>
  `;

  els.readerContent.innerHTML = heroHtml + cardsHtml + footerHtml;

  // Bind clickable translation triggers (kārikās, avataraṇikā & vimarśinī sentences)
  els.readerContent.querySelectorAll('[data-tr-idx]').forEach((el) => {
    el.addEventListener('click', (e) => {
      e.stopPropagation();
      openTranslationAt(Number(el.dataset.trIdx));
    });
    el.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        openTranslationAt(Number(el.dataset.trIdx));
      }
    });
  });

  // Bind expandable drawer bars (Avataraṇikā, Vimarśinī, Avataraṇikāṭīkā, Bhāskarīṭīkā)
  els.readerContent.querySelectorAll('[data-drawer-toggle]').forEach((btn) => {
    btn.addEventListener('click', () => {
      toggleDrawer(btn.dataset.drawerToggle);
    });
  });

  els.readerContent.querySelectorAll('[data-drawer-close]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const key = btn.dataset.drawerClose;
      setDrawerOpen(key, false);
      const toggleBtn = document.getElementById(`drawer-btn-${key}`);
      if (toggleBtn) {
        toggleBtn.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    });
  });

  // Bind anchor copy buttons
  els.readerContent.querySelectorAll('[data-copy-anchor]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const secId = btn.dataset.copyAnchor;
      state.activeSectionId = secId;
      const hash = buildRouteHash({
        granthaId: data.granthaId,
        ahnikaId: data.ahnikaId,
        sectionId: secId,
      });
      const url = `${location.origin}${location.pathname}${hash}`;
      history.replaceState(null, '', hash);
      try {
        await navigator.clipboard.writeText(url);
        showToast('लिङ्क् प्रतिलिपितम् (Link copied)');
      } catch {
        showToast('URL updated');
      }
    });
  });

  document.getElementById('footerEditorialBtn')?.addEventListener('click', openInfoModal);

  renderSectionNav(data.sections);
  setupScrollSpy();
  renderInfoModal(data);
}

function setDrawerOpen(key, isOpen) {
  const btn = document.getElementById(`drawer-btn-${key}`);
  const panel = document.getElementById(`drawer-panel-${key}`);
  if (!btn || !panel) return;
  btn.setAttribute('aria-expanded', String(isOpen));
  panel.classList.toggle('open', isOpen);
  if (isOpen) {
    state.expandedDrawers.add(key);
    // If opening a nested ṭīkā drawer, also ensure its outer commentary drawer is open
    if (key.startsWith('av-tika-')) {
      const outerKey = `av-${key.slice('av-tika-'.length)}`;
      if (!state.expandedDrawers.has(outerKey)) {
        setDrawerOpen(outerKey, true);
      }
    } else if (key.startsWith('tika-')) {
      const outerKey = `vim-${key.slice('tika-'.length)}`;
      if (!state.expandedDrawers.has(outerKey)) {
        setDrawerOpen(outerKey, true);
      }
    }
  } else {
    state.expandedDrawers.delete(key);
  }
}

function toggleDrawer(key) {
  setDrawerOpen(key, !state.expandedDrawers.has(key));
}

function renderInfoModal(data) {
  const notesList = (data.source.editorialNotes || [])
    .map((n) => `<li>${escapeHtml(n)}</li>`)
    .join('');

  els.infoModalBody.innerHTML = `
    <h3>Grantha &amp; Chapter</h3>
    <p><strong>${escapeHtml(data.granthaTitle)}</strong><br/>
    ${escapeHtml(data.adhikaraTitle)} · ${escapeHtml(data.ahnikaTitle)}</p>

    <h3>Source Archive</h3>
    <p>${escapeHtml(data.source.archive)}</p>

    <h3>Printed Edition</h3>
    <p>${escapeHtml(data.source.edition)}</p>

    <h3>Editorial Cleanup Performed</h3>
    <ul>${notesList}</ul>

    <h3>Extending the Library</h3>
    <p>Add new chapter JSON files under <code>data/&lt;grantha-id&gt;/</code> and register them in <code>data/catalog.json</code>. Each section supports <code>verses</code> (<code>{ text, en }</code>), <code>vimarsini</code> (<code>sentences</code> with <code>{ text, en }</code> for prose, or <code>{ type, text, en }</code> for verses/colophons), and <code>bhaskari</code> (expandable bar).</p>
  `;
}

function openInfoModal() {
  els.infoModal.hidden = false;
  els.infoCloseBtn.focus();
}

function closeInfoModal() {
  els.infoModal.hidden = true;
}

// ==========================================================================
// Right-side Translation Panel
// ==========================================================================
function renderTranslationText(item) {
  const hasEn = Boolean(item.en);
  const hasHi = Boolean(item.hi);
  const showSwitch = hasEn && hasHi;
  if (els.tpLangSwitch) {
    els.tpLangSwitch.hidden = !showSwitch;
  }
  const activeLang =
    state.prefs.trLang === 'hi' && hasHi ? 'hi' : hasEn ? 'en' : 'hi';
  if (els.tpLangSwitch) {
    els.tpLangSwitch.querySelectorAll('[data-tr-lang]').forEach((btn) => {
      const isActive = btn.dataset.trLang === activeLang;
      btn.classList.toggle('active', isActive);
      btn.setAttribute('aria-pressed', String(isActive));
    });
  }
  if (els.tpTrLabel) {
    els.tpTrLabel.textContent =
      activeLang === 'hi' ? 'हिन्दी अनुवादः · Hindi' : 'आङ्ग्लानुवादः · English';
  }
  const raw = activeLang === 'hi' ? item.hi || '' : item.en || '';
  els.tpEnglish.className = `tp-english ${activeLang === 'hi' ? 'lang-hi' : ''}`;
  els.tpEnglish.innerHTML = escapeHtml(raw).replace(
    /\(([^)]*[\u0900-\u097F][^)]*)\)/g,
    '<span class="tp-sa-gloss">($1)</span>'
  );
}

function openTranslationAt(idx, { scrollBehavior = 'smooth', skipUrl = false } = {}) {
  const item = state.translationItems[idx];
  if (!item) return;
  state.activeTranslationIdx = idx;
  if (item.sectionId) {
    state.activeSectionId = item.sectionId;
    setActiveNavSection(item.sectionId);
  }
  if (!skipUrl) syncUrl({ replace: true });

  // Highlight active element
  els.readerContent.querySelectorAll('.active-translation').forEach((el) => {
    el.classList.remove('active-translation');
  });
  const el = els.readerContent.querySelector(`[data-tr-idx="${idx}"]`);
  if (el) {
    // Ensure containing drawer(s) are open
    (item.drawerKeys || []).forEach((k) => {
      if (!state.expandedDrawers.has(k)) setDrawerOpen(k, true);
    });
    el.classList.add('active-translation');
    setTimeout(() => {
      const rect = el.getBoundingClientRect();
      if (rect.top < 76 || rect.bottom > window.innerHeight - 60) {
        el.scrollIntoView({ behavior: scrollBehavior, block: 'center' });
      }
    }, 60);
  }

  els.tpLayerBadge.textContent = item.layerLabel;
  els.tpLayerBadge.className = `tp-layer-badge ${item.layer === 'vimarsini' ? 'layer-vimarsini' : ''}`;
  els.tpRef.textContent = item.ref;
  els.tpCounter.textContent = `${idx + 1} / ${state.translationItems.length}`;
  els.tpSanskrit.textContent = item.sa;
  els.tpSanskrit.className = `tp-sanskrit ${item.layer === 'vimarsini' ? 'layer-vimarsini' : ''}`;
  renderTranslationText(item);
  els.tpPrevBtn.disabled = idx <= 0;
  els.tpNextBtn.disabled = idx >= state.translationItems.length - 1;

  els.translationPanel.hidden = false;
  els.translationPanel.setAttribute('aria-hidden', 'false');
  els.body.classList.add('translation-open');
  requestAnimationFrame(() => {
    els.translationPanel.classList.add('open');
  });
}

function closeTranslationPanel({ skipUrl = false } = {}) {
  const wasOpen = state.activeTranslationIdx >= 0;
  state.activeTranslationIdx = -1;
  els.body.classList.remove('translation-open');
  els.translationPanel.classList.remove('open');
  els.translationPanel.setAttribute('aria-hidden', 'true');
  els.readerContent.querySelectorAll('.active-translation').forEach((el) => {
    el.classList.remove('active-translation');
  });
  setTimeout(() => {
    if (!els.translationPanel.classList.contains('open')) {
      els.translationPanel.hidden = true;
    }
  }, 240);
  if (wasOpen && !skipUrl) syncUrl({ replace: true });
}

function stepTranslation(delta) {
  if (!state.translationItems.length) return;
  const next = state.activeTranslationIdx + delta;
  if (next >= 0 && next < state.translationItems.length) {
    openTranslationAt(next);
  }
}

// Sidebar mobile helpers
function openMobileSidebar() {
  els.layout.classList.add('sidebar-open-mobile');
  els.sidebarBackdrop.hidden = false;
  els.sidebarToggle.setAttribute('aria-expanded', 'true');
}

function closeMobileSidebar() {
  els.layout.classList.remove('sidebar-open-mobile');
  els.sidebarBackdrop.hidden = true;
  els.sidebarToggle.setAttribute('aria-expanded', 'false');
}

// Scroll spy + progress bar
let scrollSpyObserver = null;
function setupScrollSpy() {
  if (scrollSpyObserver) scrollSpyObserver.disconnect();
  const cards = Array.from(els.readerContent.querySelectorAll('[data-section-card]'));
  const navLinks = new Map();
  els.sectionNav.querySelectorAll('a').forEach((a) => navLinks.set(a.dataset.sectionId, a));

  scrollSpyObserver = new IntersectionObserver(
    (entries) => {
      if (state.suppressUrlSync) return;
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          const id = entry.target.dataset.sectionCard;
          state.activeSectionId = id;
          setActiveNavSection(id);
          // Keep URL locked to the open translation's section so reload restores it cleanly
          if (state.activeTranslationIdx < 0) {
            syncUrl({ replace: true });
          }
        }
      });
    },
    { rootMargin: '-20% 0px -65% 0px', threshold: 0 }
  );

  cards.forEach((card) => scrollSpyObserver.observe(card));
}

function updateProgress() {
  const scrollTop = window.scrollY;
  const docHeight = document.documentElement.scrollHeight - window.innerHeight;
  const pct = docHeight > 0 ? Math.min(100, Math.max(0, (scrollTop / docHeight) * 100)) : 0;
  els.progressFill.style.width = `${pct.toFixed(1)}%`;
}

// Search & highlight across Kārikā, Vimarśinī, and Bhāskarī
function clearHighlights() {
  els.readerContent.querySelectorAll('mark').forEach((mark) => {
    const parent = mark.parentNode;
    parent.replaceChild(document.createTextNode(mark.textContent), mark);
    parent.normalize();
  });
  state.search.matches = [];
  state.search.currentIndex = -1;
}

function performSearch(query) {
  clearHighlights();
  state.search.query = query.trim();
  if (!state.search.query) {
    els.searchStatus.textContent = '';
    return;
  }

  const regex = new RegExp(escapeRegExp(state.search.query), 'gi');
  const searchableEls = els.readerContent.querySelectorAll(
    '.karika-verse, .commentary-prose, .commentary-quote, .commentary-colophon'
  );

  const matches = [];
  searchableEls.forEach((container) => {
    const walker = document.createTreeWalker(container, NodeFilter.SHOW_TEXT);
    const textNodes = [];
    while (walker.nextNode()) textNodes.push(walker.currentNode);

    textNodes.forEach((node) => {
      const val = node.nodeValue;
      regex.lastIndex = 0;
      if (!regex.test(val)) return;
      regex.lastIndex = 0;
      const frag = document.createDocumentFragment();
      let lastIdx = 0;
      let m;
      while ((m = regex.exec(val)) !== null) {
        if (m.index > lastIdx) {
          frag.appendChild(document.createTextNode(val.slice(lastIdx, m.index)));
        }
        const mark = document.createElement('mark');
        mark.textContent = m[0];
        frag.appendChild(mark);
        matches.push(mark);
        lastIdx = m.index + m[0].length;
        if (m[0].length === 0) break;
      }
      if (lastIdx < val.length) {
        frag.appendChild(document.createTextNode(val.slice(lastIdx)));
      }
      node.parentNode.replaceChild(frag, node);
    });
  });

  state.search.matches = matches;
  if (matches.length === 0) {
    els.searchStatus.textContent = '० फलानि';
    return;
  }

  state.search.currentIndex = 0;
  focusMatch(0);
}

function focusMatch(idx) {
  const { matches } = state.search;
  if (!matches.length) return;
  matches.forEach((m) => m.classList.remove('current'));
  const target = matches[idx];
  target.classList.add('current');
  els.searchStatus.textContent = `${toDevanagariDigits(idx + 1)} / ${toDevanagariDigits(matches.length)}`;

  // If match is inside any collapsed drawer(s), expand ancestors from outer to inner!
  let node = target.closest('[data-drawer-section]');
  const keysToOpen = [];
  while (node) {
    keysToOpen.unshift(node.dataset.drawerSection);
    node = node.parentElement?.closest('[data-drawer-section]');
  }
  keysToOpen.forEach((k) => {
    if (!state.expandedDrawers.has(k)) {
      setDrawerOpen(k, true);
    }
  });
  setTimeout(() => {
    target.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }, 80);
}

function openSearch() {
  els.searchStrip.hidden = false;
  els.searchToggleBtn.setAttribute('aria-expanded', 'true');
  els.searchInput.focus();
  els.searchInput.select();
}

function closeSearch() {
  els.searchStrip.hidden = true;
  els.searchToggleBtn.setAttribute('aria-expanded', 'false');
  els.searchInput.value = '';
  clearHighlights();
  els.searchStatus.textContent = '';
}

let suppressUrlTimer = null;
async function loadChapter(dataFile, { sectionId = null, trIdx = null, push = false, skipHistory = false } = {}) {
  state.activeDataFile = dataFile;
  state.activeSectionId = sectionId;
  state.suppressUrlSync = true;
  clearTimeout(suppressUrlTimer);
  closeSearch();
  closeTranslationPanel({ skipUrl: true });
  els.readerContent.innerHTML = `<div class="loading-state"><div class="loading-om">ॐ</div><p>ग्रन्थः अवतरति…</p></div>`;
  renderCatalog();
  try {
    const res = await fetch(dataFile);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const rawText = await res.text();
    const data = JSON.parse(rawText);
    state.lineMap = buildSectionLineMap(rawText);
    renderChapter(data);

    const hasValidTr = typeof trIdx === 'number' && trIdx >= 0 && trIdx < state.translationItems.length;
    if (hasValidTr) {
      openTranslationAt(trIdx, { scrollBehavior: 'auto', skipUrl: true });
    } else if (sectionId && document.getElementById(`sec-${sectionId}`)) {
      state.activeSectionId = sectionId;
      setActiveNavSection(sectionId);
      const target = document.getElementById(`sec-${sectionId}`);
      requestAnimationFrame(() => {
        target.scrollIntoView({ behavior: 'auto', block: 'start' });
      });
    } else {
      state.activeSectionId = null;
      window.scrollTo({ top: 0, behavior: 'auto' });
    }

    if (!skipHistory) {
      state.suppressUrlSync = false;
      syncUrl({ push });
      state.suppressUrlSync = true;
    }
    suppressUrlTimer = setTimeout(() => {
      state.suppressUrlSync = false;
    }, 350);
  } catch (err) {
    state.suppressUrlSync = false;
    els.readerContent.innerHTML = `
      <div class="loading-state">
        <div class="loading-om">!</div>
        <p>Could not load <code>${escapeHtml(dataFile)}</code> (${escapeHtml(err.message)}).</p>
        <p style="font-size:0.85rem; margin-top:8px;">If opened directly via <code>file://</code>, serve the folder with <code>python3 -m http.server</code>.</p>
      </div>
    `;
  }
}

function bindEvents() {
  els.sidebarToggle.addEventListener('click', () => {
    if (window.innerWidth > 1024) {
      state.prefs.sidebarCollapsed = !state.prefs.sidebarCollapsed;
      savePrefs();
      applyPrefs();
    } else if (els.layout.classList.contains('sidebar-open-mobile')) {
      closeMobileSidebar();
    } else {
      openMobileSidebar();
    }
  });

  els.sidebarBackdrop.addEventListener('click', closeMobileSidebar);

  document.getElementById('brandLink')?.addEventListener('click', (e) => {
    e.preventDefault();
    state.activeSectionId = null;
    closeTranslationPanel({ skipUrl: true });
    setActiveNavSection(null);
    window.scrollTo({ top: 0, behavior: 'smooth' });
    syncUrl({ push: true });
  });

  window.addEventListener('hashchange', () => {
    if (!state.catalog) return;
    const route = parseRouteHash();
    const targetFile = findChapterFile(route.granthaId, route.ahnikaId);
    if (targetFile && targetFile !== state.activeDataFile) {
      loadChapter(targetFile, { sectionId: route.sectionId, trIdx: route.trIdx, skipHistory: true });
      return;
    }
    if (typeof route.trIdx === 'number' && route.trIdx >= 0 && route.trIdx < state.translationItems.length) {
      openTranslationAt(route.trIdx, { scrollBehavior: 'auto', skipUrl: true });
    } else {
      closeTranslationPanel({ skipUrl: true });
      if (route.sectionId) {
        state.activeSectionId = route.sectionId;
        setActiveNavSection(route.sectionId);
        document.getElementById(`sec-${route.sectionId}`)?.scrollIntoView({ behavior: 'auto', block: 'start' });
      } else {
        state.activeSectionId = null;
        window.scrollTo({ top: 0, behavior: 'auto' });
      }
    }
  });

  els.fontDecBtn.addEventListener('click', () => {
    state.prefs.fontSize = Math.max(0.88, Number((state.prefs.fontSize - 0.08).toFixed(2)));
    savePrefs();
    applyPrefs();
  });

  els.fontIncBtn.addEventListener('click', () => {
    state.prefs.fontSize = Math.min(1.5, Number((state.prefs.fontSize + 0.08).toFixed(2)));
    savePrefs();
    applyPrefs();
  });

  els.themeBtn.addEventListener('click', () => {
    const idx = THEMES.indexOf(state.prefs.theme);
    state.prefs.theme = THEMES[(idx + 1) % THEMES.length];
    savePrefs();
    applyPrefs();
    showToast(THEME_LABELS[state.prefs.theme]);
  });

  els.searchToggleBtn.addEventListener('click', () => {
    if (els.searchStrip.hidden) openSearch();
    else closeSearch();
  });

  els.searchCloseBtn.addEventListener('click', closeSearch);

  let searchDebounce = null;
  els.searchInput.addEventListener('input', (e) => {
    clearTimeout(searchDebounce);
    searchDebounce = setTimeout(() => performSearch(e.target.value), 160);
  });

  els.searchInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && state.search.matches.length) {
      e.preventDefault();
      const delta = e.shiftKey ? -1 : 1;
      state.search.currentIndex =
        (state.search.currentIndex + delta + state.search.matches.length) % state.search.matches.length;
      focusMatch(state.search.currentIndex);
    } else if (e.key === 'Escape') {
      closeSearch();
    }
  });

  els.searchPrevBtn.addEventListener('click', () => {
    if (!state.search.matches.length) return;
    state.search.currentIndex =
      (state.search.currentIndex - 1 + state.search.matches.length) % state.search.matches.length;
    focusMatch(state.search.currentIndex);
  });

  els.searchNextBtn.addEventListener('click', () => {
    if (!state.search.matches.length) return;
    state.search.currentIndex = (state.search.currentIndex + 1) % state.search.matches.length;
    focusMatch(state.search.currentIndex);
  });

  els.infoBtn.addEventListener('click', openInfoModal);
  els.infoCloseBtn.addEventListener('click', closeInfoModal);
  els.infoModal.addEventListener('click', (e) => {
    if (e.target === els.infoModal) closeInfoModal();
  });

  els.tpCloseBtn.addEventListener('click', closeTranslationPanel);
  els.tpPrevBtn.addEventListener('click', () => stepTranslation(-1));
  els.tpNextBtn.addEventListener('click', () => stepTranslation(1));
  els.tpLangSwitch?.querySelectorAll('[data-tr-lang]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const lang = btn.dataset.trLang;
      if (lang !== 'en' && lang !== 'hi') return;
      state.prefs.trLang = lang;
      savePrefs();
      const item = state.translationItems[state.activeTranslationIdx];
      if (item) renderTranslationText(item);
    });
  });

  window.addEventListener('scroll', updateProgress, { passive: true });
  window.addEventListener('resize', () => {
    applyPrefs();
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      if (!els.infoModal.hidden) closeInfoModal();
      else if (els.translationPanel.classList.contains('open')) closeTranslationPanel();
      else if (!els.searchStrip.hidden) closeSearch();
    } else if (
      els.translationPanel.classList.contains('open') &&
      document.activeElement !== els.searchInput &&
      (e.key === 'ArrowLeft' || e.key === 'ArrowRight')
    ) {
      e.preventDefault();
      stepTranslation(e.key === 'ArrowRight' ? 1 : -1);
    } else if (
      (e.key === '/' || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k')) &&
      document.activeElement !== els.searchInput
    ) {
      e.preventDefault();
      openSearch();
    }
  });
}

async function init() {
  loadPrefs();
  applyPrefs();
  bindEvents();

  try {
    const res = await fetch('data/catalog.json');
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.catalog = await res.json();
    const route = parseRouteHash();
    const initialFile = findChapterFile(route.granthaId, route.ahnikaId);
    if (initialFile) {
      await loadChapter(initialFile, {
        sectionId: route.sectionId,
        trIdx: route.trIdx,
        skipHistory: !location.hash,
      });
    }
  } catch (err) {
    els.readerContent.innerHTML = `
      <div class="loading-state">
        <div class="loading-om">!</div>
        <p>Failed to load <code>data/catalog.json</code> (${escapeHtml(err.message)}).</p>
      </div>
    `;
  }
}

init();
