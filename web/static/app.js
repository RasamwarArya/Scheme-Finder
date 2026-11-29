/* Scheme Finder — static website logic.
 *
 * The eligibility rules here are a JavaScript mirror of core/eligibility.py, driven by
 * the same verified corpus snapshot. No LLM is involved in matching: the live API can
 * enrich the profile (free-text -> fields) and re-word the answers, but every amount,
 * document and eligibility condition comes from the government source.
 */
'use strict';

const API_BASE = window.SF_API_BASE || '';       // set to '' for GitHub Pages
const DATA_URLS = ['data/schemes.json?v=20261130b', 'static/data/schemes.json?v=20261130b'];

const STATE = {
  lang: 'en',
  schemes: [],
  profile: null,
  decisions: [],
  speechRecognition: null,
  speechText: '',
  listening: false,
  useApi: false,     // true when the live Python API is reachable (same origin)
};

/* ── i18n ─────────────────────────────────────────────── */
const T = {
  en: {
    youMay: 'Schemes you may qualify for',
    matchCount: 'eligible', unknownCount: 'need more info', noCount: 'not eligible',
    why: 'Why this matches', benefit: 'What you get', docs: 'Documents you need',
    steps: 'How to apply', official: 'Official page', explain: 'Explain simply',
    speak: 'Listen', noResults: 'We could not check any scheme yet. Please add a few more details.',
    err: 'Something went wrong. Please try again.',
    dataUnavailable: 'We could not load the scheme list. Refresh the page and try again.',
    needTitle: 'One more detail and we can check',
    needOne: 'Tell us',
    needMore: 'Tell us',
    needHint: 'Tap a field to fill it in — the answers update the list straight away.',
    needDone: 'We have everything we need for these schemes.',
    age: 'Age', gender: 'Gender', state: 'State', caste: 'Caste',
    occupation: 'Work', land: 'Land (acres)', income: 'Annual income (Rs)',
    family: 'Family type', disability: 'Disability', widowed: 'Widowed',
    yes: 'Yes', no: 'No', unknown: 'Not given',
  },
  te: {
    youMay: 'మీకు అర్హత ఉన్న పథకాలు',
    matchCount: 'అర్హులు', unknownCount: 'ఇంకా సమాచారం కావాలి', noCount: 'అర్హులు కావు',
    why: 'ఎందుకు సరిపోతుంది', benefit: 'మీకు ఏమి లభిస్తుంది', docs: 'కావాల్సిన పత్రాలు',
    steps: 'ఎలా దరఖాస్తు చేయాలి', official: 'అధికారిక పేజీ', explain: 'సులభంగా వివరించండి',
    speak: 'వినండి', noResults: 'ఇంకా ఏ పథకాన్నీ తనిఖీ చేయలేకపోయాము. కొన్ని వివరాలు జోడించండి.',
    err: 'ఏదో తప్పు జరిగింది. దయచేసి మళ్లీ ప్రయత్నించండి.',
    dataUnavailable: 'పథకాల జాబితా లోడ్ కాలేదు. పేజీని మళ్లీ తెరిచి ప్రయత్నించండి.',
    needTitle: 'ఇంకా ఒక వివరం చాలు',
    needOne: 'చెప్పండి',
    needMore: 'చెప్పండి',
    needHint: 'ఒక వివరాన్ని నొక్కి నమోదు చేయండి — జవాబు వచ్చే వెంటనే జాబితా మారుతుంది.',
    needDone: 'ఈ పథకాల కోసం మనకు కావలసిన సమాచారం అందేంది.',
    age: 'వయస్సు', gender: 'లింగం', state: 'రాష్ట్రం', caste: 'కులం',
    occupation: 'వ్యాపారం', land: 'భూమి (ఎకరాలు)', income: 'సంవత్సర ఆదాయం (రూ.)',
    family: 'కుటుంబ రకం', disability: 'వికలాంగత', widowed: 'వితంతువు',
    yes: 'అవును', no: 'కాదు', unknown: 'ఇవ్వలేదు',
  },
};

const SAMPLES = {
  en: [
    'I am 45, a farmer in Warangal with 2 acres of land',
    'I am 28 years old, female, from Hyderabad, unmarried, family income 150000',
    'I am 60 and I live in Nizamabad, I am a widow',
    'I am 35, I drive a auto in Karimnagar',
  ],
  te: [
    'నేను 45 సంవత్సరాలు, వరంగల్‌లో రైతను, 2 ఎకరాలు భూమి ఉంది',
    'నేను 28 సంవత్సరాలు, హైదరాబాద్‌లో ఉన్నాను, అవివాహితురాలను, కుటుంబ ఆదాయం 150000',
    'నేను 60 సంవత్సరాలు, నిజాంబాద్‌లో ఉన్నాను, వితంతువు',
    'నేను 35 సంవత్సరాలు, కరీంనగర్‌లో ఆటో దివైస్ చేస్తున్నాను',
  ],
};

/* ── helpers ──────────────────────────────────────────── */
const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
const t = (key) => (T[STATE.lang] && T[STATE.lang][key]) || T.en[key] || key;

/* Escape text before it ever reaches innerHTML. All user- and corpus-provided strings
   are inserted with textContent; the only innerHTML uses below are (a) clearing a
   container and (b) building a fixed skeleton with no interpolated data. */
const ESC_MAP = {
  '&': '\\u0026',
  '<': '\\u003c',
  '>': '\\u003e',
  '"': '\\u0022',
  "'": '\\u0027',
};

function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ESC_MAP[c]);
}

function pick(obj, enKey, teKey) {
  if (!obj) return '';
  if (STATE.lang === 'te') return obj[teKey] || obj[enKey] || '';
  return obj[enKey] || obj[teKey] || '';
}

/* ── language ─────────────────────────────────────────── */
function applyLanguage() {
  document.documentElement.lang = STATE.lang === 'te' ? 'te' : 'en';
  document.body.classList.toggle('te', STATE.lang === 'te');
  $$('[data-i18n-en]').forEach((el) => {
    const text = STATE.lang === 'te' ? el.dataset.i18nTe : el.dataset.i18nEn;
    if (text) el.textContent = text;
  });
  $$('[data-i18n-ph-en]').forEach((el) => {
    const ph = STATE.lang === 'te' ? el.dataset.i18nPhTe : el.dataset.i18nPhEn;
    if (ph) el.placeholder = ph;
  });
  $$('.lang-btn').forEach((b) => {
    const on = b.dataset.lang === STATE.lang;
    b.classList.toggle('is-active', on);
    b.setAttribute('aria-pressed', String(on));
  });
  renderSamples();
  if (STATE.profile) { renderProfile(); renderResults(); }
}

/* ── corpus ───────────────────────────────────────────── */
async function loadSchemes() {
  let lastError = null;
  for (const url of DATA_URLS) {
    try {
      const res = await fetch(url, { cache: 'no-cache' });
      if (!res.ok) throw new Error('corpus fetch failed: ' + res.status);
      const schemes = await res.json();
      if (!Array.isArray(schemes) || !schemes.length) throw new Error('corpus is empty');
      STATE.schemes = schemes;
      break;
    } catch (err) { lastError = err; }
  }
  if (!STATE.schemes.length) throw lastError || new Error('corpus unavailable');
  const stamp = STATE.schemes[0] && STATE.schemes[0].verified_on;
  if (stamp) $('#dataStamp').textContent = 'Data verified ' + stamp;
}

/* ── profile extraction (LLM via API, local fallback) ── */
const CASTES = ['sc', 'st', 'obc', 'general', 'ews', 'minority', ''];
const GENDERS = ['female', 'male', 'other', ''];
const STATES = ['Telangana', 'Andhra Pradesh', ''];

function localExtract(text) {
  /* Local fallback for the static site. Keep this field-by-field so a partial
     API/LLM response never discards facts we can read directly from the transcript. */
  const s = String(text || '').toLowerCase().replace(/[‘’]/g, "'");
  const out = {};
  const has = (re) => re.test(s);
  const age = s.match(/(?:\b(?:i am(?: a)?|i'm(?: a)?|i have|age(?: is)?|aged|my age is)\s*)(\d{1,3})\b/) ||
    s.match(/\b(\d{1,3})\s*-?\s*(?:years?\s*-?\s*old|years?|yrs?|yr\b)/) ||
    s.match(/\b(\d{1,3})\s*(?:years?|yrs?|yr)\s*(?:of age|age)\b/) ||
    s.match(/(?:నా వయసు|నాకు|వయస్సు)\s*(\d{1,3})\b/) ||
    s.match(/\b(\d{1,3})\s*(?:ఏళ్లు|ఏళ్ల|సంవత్సరాలు|సంవత్సరాల|సంవత్సరం)/);
  if (age && Number(age[1]) >= 0 && Number(age[1]) <= 120) out.age = Number(age[1]);

  if (has(/\b(transgender|trans)\b/) || s.includes('ట్రాన్స్ జెండర్')) out.gender = 'other';
  else if (has(/\b(female|woman|women|girl)\b/) ||
      ['మహిళ', 'స్త్రీ', 'అమ్మాయి', 'ఆడవారు', 'ఆడపిల్ల'].some((w) => s.includes(w))) out.gender = 'female';
  else if (has(/\b(male|man|men|boy)\b/) ||
      ['పురుషుడు', 'పురుష', 'మగవారు', 'అబ్బాయి'].some((w) => s.includes(w))) out.gender = 'male';

  const states = [
    ['telangana', 'telangana'], ['andhra pradesh', 'andhra pradesh'],
    ['తెలంగాణ', 'telangana'], ['ఆంధ్రప్రదేశ్', 'andhra pradesh'],
    ['ఆంధ్ర ప్రదేశ్', 'andhra pradesh'],
  ];
  const districts = [
    ['warangal', 'telangana'], ['hanamkonda', 'telangana'], ['nizamabad', 'telangana'],
    ['karimnagar', 'telangana'], ['hyderabad', 'telangana'], ['khammam', 'telangana'],
    ['siddipet', 'telangana'], ['mahbubnagar', 'telangana'], ['adilabad', 'telangana'],
    ['guntur', 'andhra pradesh'], ['rajahmundry', 'andhra pradesh'],
    ['visakhapatnam', 'andhra pradesh'], ['amaravati', 'andhra pradesh'], ['kurnool', 'andhra pradesh'],
    ['హనుమకొండ', 'telangana'], ['నిజామాబాద్', 'telangana'], ['కరీంనగర్', 'telangana'],
    ['హైదరాబాద్', 'telangana'], ['ఖమ్మం', 'telangana'], ['సిద్దిపేట', 'telangana'],
    ['ఆదిలాబాద్', 'telangana'], ['గుంటూరు', 'andhra pradesh'], ['విశాఖపట్నం', 'andhra pradesh'],
    ['కర్నూలు', 'andhra pradesh'],
  ];
  const stateHit = states.find(([name]) => s.includes(name)) ||
    districts.find(([name]) => /[a-z]/i.test(name) ? new RegExp(`\\b${name}\\b`).test(s) : s.includes(name));
  if (stateHit) out.state = stateHit[1] === 'telangana' ? 'Telangana' : 'Andhra Pradesh';

  if (has(/\b(farmer|farmers|farming|agricultur(?:e|al worker|al labourer|al laborer))\b/) ||
      ['రైతు', 'రైతును', 'వ్యవసాయ కూలీ', 'వ్యవసాయ కార్మికుడు'].some((w) => s.includes(w))) out.occupation = 'farmer';
  else {
    const jobs = [
      [/\b(student|studying|college student)\b/, 'student'],
      [/\b(daily wage|wage labourer|wage laborer|labourer|laborer|worker)\b/, 'worker'],
      [/\b(teacher|driver|auto driver|shopkeeper|vendor|weaver|artisan|fisherman|fisherwoman)\b/, null],
      [/\b(unemployed|not working|looking for work)\b/, 'unemployed'],
    ];
    for (const [re, value] of jobs) {
      const m = s.match(re);
      if (m) { out.occupation = value || m[1]; break; }
    }
    if (!out.occupation) {
      const work = s.match(/\b(?:i work as|i work in|working as|works as|my job is|my work is|my occupation is)\s+(?:an?\s+)?([a-z][a-z -]{0,28})/);
      if (work) {
        const job = work[1].split(/\b(?:in|at|for|and|with|from)\b|[,.;]/)[0]
          .trim().replace(/\s+/g, ' ').replace(/^(?:a|an|the)\s+/, '');
        if (job) out.occupation = job;
      }
    }
  }

  const land = s.match(/(\d+(?:\.\d+)?)\s*(?:acres?|acre|ac\b|ఎకరాలు|ఎకరాల|ఎకరం)/) ||
    s.match(/\b(half|a half|one half)\s+(?:of\s+)?an?\s+acre\b/);
  if (land) out.land_acres = /^(?:half|a half|one half)$/i.test(land[1]) ? 0.5 : Number(land[1]);

  const amount = '(?:₹|rs\\.?\\s*)?(\\d[\\d,]*(?:\\.\\d+)?)\\s*(crores?|cr|lakhs?|lacs?|lakh|lac|thousands?|k)?';
  const inc = s.match(new RegExp('(?:annual|yearly|family|monthly|per month|income|earnings?|salary|ఆదాయం|సంపాదన)[^\\d₹]{0,24}' + amount)) ||
    s.match(new RegExp(amount + '[^\\d]{0,24}(?:per month|monthly|per year|yearly|annually|నెలవారీ|సంవత్సరానికి)'));
  if (inc) {
    const multiplier = /^(?:crore|crores|cr)$/i.test(inc[2] || '') ? 10000000
      : /^(?:lakh|lakhs|lac|lacs)$/i.test(inc[2] || '') ? 100000
      : /^(?:thousand|thousands|k)$/i.test(inc[2] || '') ? 1000 : 1;
    const parsed = Math.round(Number(inc[1].replace(/,/g, '')) * multiplier);
    if (Number.isFinite(parsed) && parsed >= 0) out.annual_income =
      /\bmonthly\b|\bper month\b|నెలవారీ/.test(s) ? parsed * 12 : parsed;
  }

  const casteRules = [
    ['sc', /\b(sc|scheduled caste|dalit)\b/], ['st', /\b(st|scheduled tribe|adivasi|tribal)\b/],
    ['obc', /\b(obc|o\.b\.c\.?|backward class|bc community)\b/],
    ['ews', /\b(ews|economically weaker section)\b/],
    ['minority', /\b(minority|minorities)\b/], ['general', /\b(general category|general caste|open category)\b/],
  ];
  const casteHit = casteRules.find(([, re]) => re.test(s));
  if (casteHit) out.caste = casteHit[0];
  else if (['ఎస్సీ', 'దళిత'].some((w) => s.includes(w))) out.caste = 'sc';
  else if (['ఎస్టీ', 'ఆదివాసి'].some((w) => s.includes(w))) out.caste = 'st';
  else if (['ఓబీసీ', 'బీసీ'].some((w) => s.includes(w))) out.caste = 'obc';
  else if (s.includes('ఈడబ్ల్యూఎస్')) out.caste = 'ews';

  const booleanField = (positive, negative) => {
    if (negative.test(s)) return false;
    return positive.test(s) ? true : null;
  };
  const disability = booleanField(
    /\b(disabled|disability|person with disabilities)\b|వికలాంగ|దివ్యాంగ|వైకల్యం/,
    /\b(?:not|never)\s+(?:disabled|a disability)\b|\bno disability\b|\bwithout\s+(?:a\s+)?disabilit(?:y|ies)\b|\b(?:do not|don't|does not|doesn't)\s+have\s+(?:any\s+)?(?:a\s+)?disabilit(?:y|ies)\b|వికలాంగత లేదు|వైకల్యం లేదు/);
  if (disability !== null) out.disability = disability;
  const widowed = booleanField(/\b(widow|widowed)\b|వితంతు|వితంతువు/,
    /\b(?:not|never)\s+widowed\b|\bnot a widow\b|వితంతువు(?:ను|గా)?\s+కాదు|వితంతువు\s+కాను/);
  if (widowed !== null) out.widowed = widowed;

  if (/\b(my family|our family|family of \w+|family income|for my family|for our family|household)\b|మా కుటుంబం|నా కుటుంబం|కుటుంబం కోసం|కుటుంబ ఆదాయం/.test(s)) {
    out.family_type = 'Family'; out.family_type_stated = true;
  } else if (/\b(individual|single person|just me)\b|వ్యక్తిగతంగా|ఒంటరిగా/.test(s)) {
    out.family_type = 'Individual'; out.family_type_stated = true;
  }
  return out;
}

async function extractProfile(text) {
  if (STATE.useApi) {
    try {
      const res = await fetch(API_BASE + '/api/profile', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ utterance: text }),
      });
      if (res.ok) {
        const data = await res.json();
        if (data.profile) {
          const profile = { ...data.profile };
          // The Python API names this key `caste_category`; the browser profile and
          // eligibility engine use `caste`. Preserve either shape at the boundary.
          if (profile.caste == null && profile.caste_category != null) {
            profile.caste = profile.caste_category;
          }
          const local = localExtract(text);
          Object.keys(local).forEach((key) => {
            // A value read directly from the utterance is stronger evidence than
            // an incomplete or contradictory model response.
            profile[key] = local[key];
          });
          return { profile, source: 'api' };
        }
      }
    } catch (err) { /* fall through to local */ }
  }
  return { profile: localExtract(text), source: 'local' };
}

/* ── eligibility rules (mirror of core/eligibility.py) ── */
const CASTE_KEYS = { sc: 'sc', st: 'st', obc: 'obc', general: 'general', ews: 'ews', minority: 'ews' };

function normCaste(v) {
  if (!v) return null;
  const s = String(v).trim().toLowerCase();
  if (CASTE_KEYS[s]) return CASTE_KEYS[s];
  for (const k of Object.keys(CASTE_KEYS)) if (s.includes(k)) return CASTE_KEYS[k];
  return null;
}
function normGender(v) {
  if (!v) return null;
  const s = String(v).trim().toLowerCase();
  if (s === 'male' || s === 'm' || s === 'man') return 'male';
  if (s === 'female' || s === 'f' || s === 'woman') return 'female';
  if (s.includes('trans')) return 'other';
  return null;
}
function normState(v) {
  if (!v) return null;
  const s = String(v).trim();
  const known = ['Telangana', 'Andhra Pradesh', 'Tamil Nadu', 'Karnataka', 'Maharashtra',
    'Odisha', 'Kerala', 'Uttar Pradesh', 'Madhya Pradesh', 'Rajasthan', 'West Bengal',
    'Bihar', 'Gujarat', 'Punjab', 'Haryana'];
  const hit = known.find((k) => k.toLowerCase() === s.toLowerCase());
  if (hit) return hit;
  const tel = ['warangal', 'nizamabad', 'karimnagar', 'hyderabad', 'khammam', 'ramagundam'];
  if (tel.some((x) => s.toLowerCase().includes(x))) return 'Telangana';
  const ap = ['guntur', 'rajahmundry', 'visakhapatnam', 'amravati', 'kurnool'];
  if (ap.some((x) => s.toLowerCase().includes(x))) return 'Andhra Pradesh';
  return null;
}

function bandKeys(p) {
  const keys = [];
  if (p.caste) keys.push(p.caste);
  if (p.gender) keys.push(p.gender);
  if (p.widowed) keys.push('widowed');
  if (p.disability) keys.push('person with disability');
  keys.push('general');
  return Array.from(new Set(keys));
}

/* The source index only exposes age, state and scheme-for as machine-readable rules.
   A few schemes state an explicit gender requirement in their official eligibility TEXT
   ("should be a woman", "(Women only)", "unmarried girl"). These markers are
   unambiguous in the government's own wording, so they are safe to apply — but only
   when the person actually stated their gender. */
const FEMALE_ONLY_MARKERS = [
  'women only', 'should be a woman', 'must be a woman',
  'should be female', 'unmarried girl', 'girl should',
];

function checkGenderText(p, scheme) {
  if (!p.gender) return null;
  const lines = scheme.eligibility_en || [];
  let markerLine = null;
  for (const line of lines) {
    const low = line.toLowerCase();
    if (FEMALE_ONLY_MARKERS.some((m) => low.includes(m))) { markerLine = line; break; }
  }
  if (!markerLine) return null;
  if (p.gender === 'male') {
    return {
      status: 'ineligible', score: 0,
      reasons: ['This scheme is for women only — the official rule says "' +
        markerLine.trim() + '"'],
      reasonsTe: ['ఈ పథకం మహిళల కోసం మాత్రమే — అధికారిక నియమం ప్రకారం'],
    };
  }
  return null;
}

/* Mirror of core/eligibility.py evaluate().
   Four checks run in a fixed order - state, age, scheme_for, gender_text -
   and EVERY failing rule is reported, not just the first one, so the browser
   and the API always give the same reason for the same decision. */
function evaluate(profile, scheme) {
  const p = {
    age: profile.age ?? null,
    gender: normGender(profile.gender),
    state: normState(profile.state),
    caste: normCaste(profile.caste),
    family_type: profile.family_type || null,
    family_type_stated: profile.family_type_stated === true,
    disability: profile.disability ?? null,
    widowed: profile.widowed ?? null,
  };
  const rules = scheme.rules || {};
  const checks = [];
  const pass = () => ({ status: null, reasons: [], reasonsTe: [] });

  // ---- 1. state ----
  {
    const states = rules.beneficiary_states || [];
    if (states.length && !states.some((s) => s.toLowerCase() === 'all') &&
        p.state && !states.some((s) => s.toLowerCase() === p.state.toLowerCase())) {
      checks.push({
        status: 'ineligible',
        reasons: ['Only for ' + states.join(', ') + ' — you are in ' + p.state],
        reasonsTe: [states.join(', ') + ' కోసం మాత్రమే — మీరు ' + p.state + 'లో ఉన్నారు'],
      });
    } else {
      checks.push(pass());
    }
  }

  // ---- 2. age ----
  {
    const bounds = rules.age_bounds || {};
    let status = null;
    let reasons = [];
    let reasonsTe = [];
    if (bounds && Object.keys(bounds).length && p.age != null) {
      const applicable = bandKeys(p).filter((k) => bounds[k]).map((k) => [k, bounds[k]]);

      /* A scheme with no "general" band is restricted to specific groups in the
         source index (PM Ujjwala 2.0 lists only "female"; Dalit Bandhu lists only
         "sc"). If the person belongs to none of those groups, they are out. */
      if (!applicable.length && !('general' in bounds)) {
        const groups = Object.keys(bounds).sort();
        const friendly = groups.slice(0, 4).join(', ') + (groups.length > 4 ? '…' : '');
        status = 'ineligible';
        reasons = ['This scheme is restricted to ' + friendly + ' — your details do not match'];
        reasonsTe = ['ఈ పథకం ' + friendly + ' వారికే — మీ వివరాలు సరిపోలలేదు'];
      } else if (applicable.length) {
        let fail = null;
        for (const [key, b] of applicable) {
          if (b.gte != null && p.age < b.gte) { fail = { key, bound: b.gte, dir: 'min' }; break; }
          if (b.lte != null && p.age > b.lte) { fail = { key, bound: b.lte, dir: 'max' }; break; }
        }
        if (fail) {
          status = 'ineligible';
          reasons = [fail.dir === 'min'
            ? 'Age ' + p.age + ' is below the minimum ' + fail.bound +
              ' for this category (' + fail.key + ')'
            : 'Age ' + p.age + ' is above the maximum ' + fail.bound +
              ' for this category (' + fail.key + ')'];
          reasonsTe = [fail.dir === 'min'
            ? 'మీ వయస్సు ' + p.age + ', ఈ వర్గానికి కనీసం వయస్సు ' + fail.bound + ' ఉండాలి'
            : 'మీ వయస్సు ' + p.age + ', ఈ వర్గానికి గరిష్ట వయస్సు ' + fail.bound + ' మాత్రమే'];
        } else {
          const lo = Math.min(...applicable.map(([, b]) => b.gte ?? 0));
          const hi = Math.max(...applicable.map(([, b]) => b.lte ?? 999));
          reasons = ['Age ' + p.age + ' is within ' + lo + '-' + hi];
          reasonsTe = ['మీ వయస్సు ' + p.age + ' సరైన పరిధిలో ఉంది'];
        }
      }
    }
    checks.push({ status, reasons, reasonsTe });
  }

  // ---- 3. scheme_for ----
  // Only reject on family type when the person actually STATED it. An inferred or
  // default "Individual" must never be used to rule a family scheme out.
  {
    const want = rules.scheme_for;
    let status = null;
    let reasons = [];
    let reasonsTe = [];
    if (want && p.family_type && p.family_type_stated) {
      if (p.family_type.toLowerCase() === want.toLowerCase()) {
        reasons = ['Scheme applies to a ' + want.toLowerCase()];
        reasonsTe = ['ఈ పథకం ' + want.toLowerCase() + ' వర్గానికి వర్తిస్తుంది'];
      } else {
        status = 'ineligible';
        reasons = ['This scheme is for a ' + want.toLowerCase() +
                   ' — you answered ' + p.family_type];
        reasonsTe = ['ఈ పథకం ' + want + ' కుటుంబాల కోసం — మీరు ' +
                     p.family_type + ' అని చెప్పారు'];
      }
    }
    checks.push({ status, reasons, reasonsTe });
  }

  // ---- 4. explicit gender requirement in the official eligibility text ----
  {
    const gv = checkGenderText(p, scheme);
    checks.push(gv
      ? { status: gv.status, reasons: gv.reasons, reasonsTe: gv.reasonsTe }
      : pass());
  }

  // ---- combine ----
  const hard = checks.filter((c) => c.status === 'ineligible');
  if (hard.length) {
    const reasons = [];
    const reasonsTe = [];
    for (const c of hard) { reasons.push(...c.reasons); reasonsTe.push(...c.reasonsTe); }
    return { scheme, status: 'ineligible', score: 0, reasons, reasonsTe };
  }

  const soft = checks.filter((c) => c.reasons.length);
  const reasons = [];
  const reasonsTe = [];
  for (const c of soft) { reasons.push(...c.reasons); reasonsTe.push(...c.reasonsTe); }
  const manualReview = rules.manual_review;
  if (manualReview) {
    if (manualReview.en) reasons.push(manualReview.en);
    if (manualReview.te) reasonsTe.push(manualReview.te);
    return { scheme, status: 'unknown', score: 0, reasons, reasonsTe };
  }
  if (soft.length) {
    return { scheme, status: 'match', score: reasons.length, reasons, reasonsTe };
  }

  // Nothing could be checked, so the honest answer is UNKNOWN - never a
  // blanket "eligible" and never a false "you do not qualify".
  reasons.push('Not enough information yet — answer a question to check this scheme');
  reasonsTe.push('ఇంకా సమాచారం కావాలి — మీ సమాచారం ఇచ్చండి');
  return { scheme, status: 'unknown', score: 0, reasons, reasonsTe };
}

function matchAll(profile) {
  const order = { match: 0, unknown: 1, ineligible: 2 };
  return STATE.schemes
    .map((s) => evaluate(profile, s))
    .sort((a, b) => (order[a.status] - order[b.status]) || (b.score - a.score) ||
      String(a.scheme.name_en).localeCompare(String(b.scheme.name_en)));
}

/* ── rendering ────────────────────────────────────────── */
function renderSamples() {
  const box = $('#sampleChips');
  box.innerHTML = '';
  SAMPLES[STATE.lang].forEach((s) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'chip';
    b.textContent = s.length > 58 ? s.slice(0, 55) + '…' : s;
    b.title = s;
    b.addEventListener('click', () => { $('#utterance').value = s; runAnalysis(); });
    box.appendChild(b);
  });
}

const PROFILE_FIELDS = [
  ['age', 'age', 'number'], ['gender', 'gender', 'select'], ['state', 'state', 'select'],
  ['caste', 'caste', 'select'], ['occupation', 'occupation', 'text'],
  ['land_acres', 'land', 'number'], ['annual_income', 'income', 'number'],
  ['family_type', 'family', 'select'], ['disability', 'disability', 'boolean'],
  ['widowed', 'widowed', 'boolean'],
];

function profileValue(p, key) {
  const v = p[key];
  if (v == null || v === '') return null;
  return v;
}

/* The details that actually gate a decision. Land, income and occupation refine
   a scheme but never decide it, so they are not asked for here. */
const GATING_FIELDS = [
  ['age', 'age'], ['gender', 'gender'], ['state', 'state'], ['family_type', 'family'],
];

function missingDetails(profile) {
  const p = profile || {};
  const missing = [];
  GATING_FIELDS.forEach(([key, labelKey]) => {
    let have = p[key];
    if (key === 'family_type') have = p.family_type_stated && p.family_type ? p.family_type : null;
    if (have == null || have === '') missing.push({ key, labelKey });
  });
  return missing;
}

function renderProfile() {
  const p = STATE.profile || {};
  const grid = $('#profileGrid');
  grid.innerHTML = '';
  const missingKeys = missingDetails(p).map((m) => m.key);
  PROFILE_FIELDS.forEach(([key, labelKey, type]) => {
    const val = profileValue(p, key);
    const dl = document.createElement('dl');
    dl.className = 'profile-item' + (val == null ? ' empty' : '') +
      (missingKeys.includes(key) ? ' needs-input' : '');
    const dt = document.createElement('dt');
    dt.textContent = t(labelKey);
    const dd = document.createElement('dd');
    dd.textContent = val == null ? t('unknown')
      : (typeof val === 'boolean' ? (val ? t('yes') : t('no')) : String(val));
    dl.append(dt, dd);
    grid.appendChild(dl);
  });

  const edit = $('#profileEdit');
  edit.innerHTML = '';
  PROFILE_FIELDS.forEach(([key, labelKey, type]) => {
    const label = document.createElement('label');
    label.textContent = t(labelKey);
    let input;
    if (type === 'select' || type === 'boolean') {
      input = document.createElement('select');
      const opts = type === 'boolean' ? ['', 'true', 'false']
        : key === 'gender' ? GENDERS : key === 'state' ? STATES : key === 'caste' ? CASTES : ['', 'Family', 'Individual'];
      opts.forEach((o) => {
        const opt = document.createElement('option');
        opt.value = o;
        opt.textContent = type === 'boolean' ? (o === 'true' ? t('yes') : o === 'false' ? t('no') : '—') : (o || '—');
        if (type === 'boolean' ? String(p[key]) === o : (p[key] || '') === o) opt.selected = true;
        input.appendChild(opt);
      });
    } else {
      input = document.createElement('input');
      input.type = type === 'number' ? 'number' : 'text';
      if (p[key] != null) input.value = p[key];
    }
    input.addEventListener('change', () => {
      STATE.profile[key] = input.value === '' ? null
        : (type === 'number' ? Number(input.value) : type === 'boolean' ? input.value === 'true' : input.value);
      if (key === 'family_type') STATE.profile.family_type_stated = Boolean(input.value);
      recompute();
    });
    label.appendChild(input);
    edit.appendChild(label);
  });
}

function schemeCard(dec, kind) {
  const s = dec.scheme;
  const card = document.createElement('article');
  card.className = 'scheme-card is-' + (kind === 'match' ? 'match' : kind === 'unknown' ? 'unknown' : 'no');

  const top = document.createElement('div');
  top.className = 'sc-top';
  const nameWrap = document.createElement('div');
  const h3 = document.createElement('h3');
  h3.className = 'sc-name';
  h3.textContent = pick(s, 'name_en', 'name_te');
  nameWrap.appendChild(h3);
  if (s.name_te && STATE.lang === 'en') {
    const te = document.createElement('p');
    te.className = 'sc-name-te';
    te.textContent = s.name_te;
    nameWrap.appendChild(te);
  }
  const badge = document.createElement('span');
  badge.className = 'badge ' + (kind === 'match' ? 'match' : kind === 'unknown' ? 'unknown' : 'no');
  badge.textContent = kind === 'match' ? t('matchCount') : kind === 'unknown' ? t('unknownCount') : t('noCount');
  top.append(nameWrap, badge);
  card.appendChild(top);

  const meta = document.createElement('div');
  meta.className = 'sc-meta';
  const bits = [];
  if (s.short_title) bits.push(s.short_title);
  if (s.level === 'central') bits.push('Central'); else if (s.level === 'state') bits.push('Telangana');
  if (s.scheme_for) bits.push(s.scheme_for);
  meta.textContent = bits.join(' · ');
  card.appendChild(meta);

  const benefit = pick(s, 'benefit_summary_en', 'benefit_summary_te');
  if (benefit) {
    const p = document.createElement('p');
    p.className = 'sc-benefit';
    p.textContent = benefit.length > 260 ? benefit.slice(0, 257) + '…' : benefit;
    card.appendChild(p);
  }

  if (kind !== 'no' && dec.reasons && dec.reasons.length) {
    const ul = document.createElement('ul');
    ul.className = 'sc-reasons';
    (STATE.lang === 'te' && dec.reasonsTe.length ? dec.reasonsTe : dec.reasons).forEach((r) => {
      const li = document.createElement('li');
      li.textContent = r;
      ul.appendChild(li);
    });
    card.appendChild(ul);
  }

  const actions = document.createElement('div');
  actions.className = 'sc-actions';

  if (kind === 'match' || kind === 'unknown') {
    const detail = document.createElement('details');
    detail.className = 'sc-detail';
    const blocks = [
      [t('docs'), pick(s, 'documents_en', 'documents_te')],
      [t('steps'), pick(s, 'application_steps_en', 'application_steps_te')],
      [t('benefit'), pick(s, 'eligibility_en', 'eligibility_te')],
    ];
    blocks.forEach(([title, list]) => {
      const arr = Array.isArray(list) ? list : (list ? [list] : []);
      if (!arr.length) return;
      const h4 = document.createElement('h4');
      h4.textContent = title;
      const ul = document.createElement('ul');
      arr.slice(0, 8).forEach((x) => {
        const li = document.createElement('li');
        li.textContent = x;
        ul.appendChild(li);
      });
      detail.append(h4, ul);
    });
    if (detail.childNodes.length) card.appendChild(detail);

    const explain = document.createElement('button');
    explain.type = 'button';
    explain.className = 'link-btn primary';
    explain.textContent = t('explain');
    explain.addEventListener('click', () => explainScheme(s, explain));
    actions.appendChild(explain);
  }

  const official = document.createElement('a');
  official.className = 'link-btn';
  official.href = s.source_url;
  official.target = '_blank';
  official.rel = 'noopener';
  official.textContent = t('official');
  actions.appendChild(official);

  card.appendChild(actions);
  return card;
}

function renderResults() {
  const sec = $('#resultsSection');
  const matches = STATE.decisions.filter((d) => d.status === 'match');
  const unknown = STATE.decisions.filter((d) => d.status === 'unknown');
  const no = STATE.decisions.filter((d) => d.status === 'ineligible');

  sec.hidden = false;
  $('#resultsTitle').textContent = t('youMay');

  if (!STATE.schemes.length) {
    $('#resultCounts').innerHTML = '';
    const card = document.createElement('div');
    card.className = 'notice';
    card.textContent = t('dataUnavailable');
    $('#resultCards').replaceChildren(card);
    $('#unknownCards').innerHTML = '';
    $('#noCards').innerHTML = '';
    $('#moreBlock').hidden = true;
    return;
  }

  const counts = $('#resultCounts');
  counts.innerHTML = '';
  [[matches.length, t('matchCount'), ''], [unknown.length, t('unknownCount'), 'warn']]
    .forEach(([n, label, cls]) => {
      const s = document.createElement('span');
      s.className = 'count-pill ' + cls;
      s.textContent = n + ' ' + label;
      counts.appendChild(s);
    });

  const cards = $('#resultCards');
  cards.innerHTML = '';
  if (!matches.length) {
    /* Do not just say "add more details" - say WHICH, and make each one a
       one-tap jump to the field that needs filling. */
    const missing = missingDetails(STATE.profile);
    const box = document.createElement('div');
    box.className = 'need-box';
    if (missing.length) {
      const h = document.createElement('p');
      h.className = 'need-title';
      h.textContent = t('needTitle');
      box.appendChild(h);

      const row = document.createElement('div');
      row.className = 'need-row';
      missing.forEach((m) => {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'need-chip';
        b.textContent = t(m.labelKey) + ' — ' + t('needOne');
        b.addEventListener('click', () => {
          const edit = $('#profileEdit');
          /* the edit panel is a collapsed <details> - open it first, otherwise
             focus() on a hidden control does nothing */
          const panel = edit.closest('details');
          if (panel) panel.open = true;
          const labels = edit.querySelectorAll('label');
          for (let i = 0; i < labels.length; i++) {
            if (labels[i].childNodes[0].textContent.trim() === t(m.labelKey)) {
              const field = labels[i].querySelector('input, select');
              if (field) {
                field.focus();
                field.scrollIntoView({ block: 'center', behavior: 'smooth' });
              }
              break;
            }
          }
        });
        row.appendChild(b);
      });
      box.appendChild(row);

      const hint = document.createElement('p');
      hint.className = 'need-hint';
      hint.textContent = t('needHint');
      box.appendChild(hint);
    } else {
      const p = document.createElement('p');
      p.className = 'notice';
      p.textContent = t('noResults');
      box.appendChild(p);
    }
    cards.appendChild(box);
  }
  matches.forEach((d) => cards.appendChild(schemeCard(d, 'match')));

  const uc = $('#unknownCards');
  uc.innerHTML = '';
  unknown.forEach((d) => uc.appendChild(schemeCard(d, 'unknown')));
  $('#moreBlock').hidden = !unknown.length;

  const nc = $('#noCards');
  nc.innerHTML = '';
  no.forEach((d) => nc.appendChild(schemeCard(d, 'no')));
}

async function explainScheme(scheme, btn) {
  const original = btn.textContent;
  btn.disabled = true;
  btn.textContent = '…';
  try {
    let text = '';
    if (STATE.useApi) {
      const res = await fetch(API_BASE + '/api/explain', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ scheme_id: scheme.id, language: STATE.lang, use_llm: true }),
      });
      if (res.ok) {
        const data = await res.json();
        text = data.text || '';
      }
    }
    if (!text) text = pick(scheme, 'benefit_summary_en', 'benefit_summary_te');
    if (text && 'speechSynthesis' in window) {
      const u = new SpeechSynthesisUtterance(text);
      u.lang = STATE.lang === 'te' ? 'te-IN' : 'en-IN';
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(u);
    }
    const notice = $('#liveNotice');
    notice.hidden = false;
    $('#liveNoticeText').textContent = text;
    notice.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  } catch (e) {
    $('#liveNotice').hidden = false;
    $('#liveNoticeText').textContent = t('err');
  } finally {
    btn.disabled = false;
    btn.textContent = original;
  }
}

/* ── speech input (browser Web Speech API — free, no server) ── */
function initSpeech() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    $('#micBtn').disabled = true;
    $('#micHint').textContent = STATE.lang === 'te'
      ? 'ఈ బ్రౌజర్‌లో స్పీచ్ రికగ్నిషన్ లేదు — దయచేసి టైప్ చేయండి.'
      : 'This browser has no speech recognition — please type instead.';
    return;
  }
  const rec = new SR();
  rec.continuous = false;
  rec.interimResults = false;
  rec.lang = STATE.lang === 'te' ? 'te-IN' : 'en-IN';

  rec.onresult = (ev) => {
    // Analyze only after recognition ends. Several engines send one utterance in
    // multiple result events; processing the first event drops the remaining fields.
    STATE.speechText = Array.from(ev.results)
      .filter((result) => result.isFinal !== false)
      .map((result) => result[0].transcript.trim())
      .filter(Boolean)
      .join(' ');
    if (STATE.speechText) $('#utterance').value = STATE.speechText;
  };
  rec.onerror = (ev) => {
    STATE.speechText = '';
    $('#micHint').textContent = ev.error === 'not-allowed'
      ? 'Microphone access was blocked. Allow it in your browser settings.'
      : 'Speech recognition error: ' + ev.error;
  };
  rec.onend = () => {
    STATE.listening = false;
    $('#micBtn').classList.remove('is-listening');
    $('.mic-label').textContent = t('speak');
    if (STATE.speechText) {
      const completeTranscript = STATE.speechText;
      STATE.speechText = '';
      $('#utterance').value = completeTranscript;
      runAnalysis();
    }
  };
  STATE.speechRecognition = rec;
}

function toggleMic() {
  const rec = STATE.speechRecognition;
  if (!rec) return;
  if (STATE.listening) { rec.stop(); return; }
  rec.lang = STATE.lang === 'te' ? 'te-IN' : 'en-IN';
  STATE.speechText = '';
  try {
    rec.start();
    STATE.listening = true;
    $('#micBtn').classList.add('is-listening');
    $('.mic-label').textContent = STATE.lang === 'te' ? 'వింటున్నాను…' : 'Listening…';
  } catch (e) { /* already started */ }
}

/* ── flow ─────────────────────────────────────────────── */
function recompute() {
  STATE.decisions = matchAll(STATE.profile || {});
  renderProfile();
  renderResults();
}

async function runAnalysis() {
  const text = $('#utterance').value.trim();
  if (!text) {
    $('#utterance').focus();
    return;
  }
  const btn = $('#analyzeBtn');
  btn.disabled = true;
  const original = btn.textContent;
  btn.textContent = STATE.lang === 'te' ? 'వెతుకుతున్నాం…' : 'Checking…';
  try {
    const { profile } = await extractProfile(text);
    STATE.profile = Object.assign(
      { age: null, gender: null, state: null, caste: null, occupation: null,
        land_acres: null, annual_income: null, family_type: null,
        disability: null, widowed: null },
      profile || {});
    STATE.profile.raw_utterance = text;
    $('#profileSection').hidden = false;
    recompute();
    $('#resultsSection').scrollIntoView({ behavior: 'smooth', block: 'start' });
  } catch (e) {
    $('#liveNotice').hidden = false;
    $('#liveNoticeText').textContent = t('err');
  } finally {
    btn.disabled = false;
    btn.textContent = original;
  }
}

/* ── boot ─────────────────────────────────────────────── */
async function boot() {
  applyLanguage();
  initSpeech();
  try {
    await loadSchemes();
  } catch (e) {
    $('#liveNotice').hidden = false;
    $('#liveNoticeText').textContent = t('dataUnavailable');
  }
  /* The live Python API (profile extraction + explanation) is used when this page is
     served by it. On GitHub Pages there is no backend, so the site runs the same rule
     engine in the browser and reads the corpus snapshot. */
  try {
    const res = await fetch(API_BASE + '/api/health');
    if (res.ok) {
      const h = await res.json();
      if (h && h.status === 'ok') STATE.useApi = true;
    }
  } catch (e) { /* static hosting: stay local */ }
  $$('.lang-btn').forEach((b) => b.addEventListener('click', () => {
    STATE.lang = b.dataset.lang;
    applyLanguage();
    if (STATE.speechRecognition) STATE.speechRecognition.lang = STATE.lang === 'te' ? 'te-IN' : 'en-IN';
  }));
  $('#micBtn').addEventListener('click', toggleMic);
  $('#analyzeBtn').addEventListener('click', runAnalysis);
  $('#utterance').addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) runAnalysis();
  });
}

document.addEventListener('DOMContentLoaded', boot);
