/* Parity runner: evaluate web/app.js in Node and print the verdicts as JSON.
 *
 * The browser engine and the Python engine must never disagree, so this harness
 * loads the real web/app.js (with only the DOM bootstrap removed), runs it against
 * the profiles given on the command line, and prints one verdict per scheme.
 *
 * Usage: node tests/parity_runner.js <profiles.json>
 */
'use strict';

const fs = require('fs');
const path = require('path');

const APP = path.join(__dirname, '..', 'web', 'app.js');
const PROFILES = process.argv[2];

/* --- minimal DOM stubs so the module can be evaluated outside a browser --- */
const noop = () => {};
const fakeEl = () => ({
  style: {}, dataset: {}, classList: { add: noop, remove: noop, toggle: noop, contains: () => false },
  append: noop, appendChild: noop, addEventListener: noop, innerHTML: '', innerText: '',
  textContent: '', value: '', hidden: true, scrollIntoView: noop, click: noop,
  querySelector: () => null, querySelectorAll: () => [],
});
global.document = {
  addEventListener: noop,
  querySelector: () => fakeEl(),
  querySelectorAll: () => [],
  body: { innerText: '' },
  documentElement: { lang: 'en' },
};
global.window = { SpeechRecognition: null, webkitSpeechRecognition: null, speechSynthesis: null };
global.localExtract = undefined;

/* --- load the real application script, minus the DOM bootstrap --- */
let src = fs.readFileSync(APP, 'utf8');
src = src.replace(/document\.addEventListener\('DOMContentLoaded', boot\);?/, '');

/* the script is plain script-style code, so evaluate it in this scope */
const vm = require('vm');
const ctx = vm.createContext({
  document: global.document,
  window: global.window,
  console,
  fetch: () => Promise.reject(new Error('no network in the parity runner')),
  speechSynthesis: null,
  SpeechSynthesisUtterance: function () {},
  setTimeout, clearTimeout,
});
vm.runInContext(
  src + '\n;globalThis.__api = { matchAll, evaluate, normState, normCaste, normGender, localExtract, extractProfile, STATE };',
  ctx);

const api = ctx.__api;
if (!api || typeof api.matchAll !== 'function') {
  console.error('FAILED to load the rule engine from ' + APP);
  process.exit(2);
}

/* --- the corpus snapshot the website actually ships --- */
const corpus = JSON.parse(
  fs.readFileSync(path.join(__dirname, '..', 'web', 'data', 'schemes.json'), 'utf8'));
api.STATE.schemes = corpus;

const profiles = JSON.parse(fs.readFileSync(PROFILES, 'utf8'));
const out = profiles.map((p) => {
  const decisions = api.matchAll(p);
  return decisions.map((d) => ({
    id: d.scheme.id,
    status: d.status,
    reasons: d.reasons,
  }));
});
process.stdout.write(JSON.stringify(out));
