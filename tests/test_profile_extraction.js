/* Voice transcript -> all supported profile fields, using the real browser extractor. */
'use strict';

const fs = require('fs');
const path = require('path');
const vm = require('vm');

const noop = () => {};
const fakeEl = () => ({
  style: {}, dataset: {}, classList: { add: noop, remove: noop, toggle: noop, contains: () => false },
  append: noop, appendChild: noop, addEventListener: noop, innerHTML: '', innerText: '',
  textContent: '', value: '', hidden: true, scrollIntoView: noop, click: noop,
  querySelector: () => null, querySelectorAll: () => [],
});
const document = {
  addEventListener: noop, querySelector: () => fakeEl(), querySelectorAll: () => [],
  body: { innerText: '' }, documentElement: { lang: 'en' },
};
const ctx = vm.createContext({
  document, window: { SpeechRecognition: null, webkitSpeechRecognition: null, speechSynthesis: null },
  console, fetch: async () => ({ ok: false }), speechSynthesis: null,
  SpeechSynthesisUtterance: function () {}, setTimeout, clearTimeout,
});
let source = fs.readFileSync(path.join(__dirname, '..', 'web', 'app.js'), 'utf8');
source = source.replace(/document\.addEventListener\('DOMContentLoaded', boot\);?/, '');
vm.runInContext(source + '\n;globalThis.__api = { localExtract, extractProfile, STATE };', ctx);

let failures = 0;
function check(name, actual, expected) {
  if (actual !== expected) {
    failures++;
    console.error(`FAIL ${name}: expected ${JSON.stringify(expected)}, got ${JSON.stringify(actual)}`);
  } else console.log(`PASS ${name}`);
}

async function main() {
  const en = ctx.__api.localExtract(
    'I am a 45-year-old woman from Warangal. I am an SC farmer with 2.5 acres; family income is Rs 1,20,000 per year. I am disabled and widowed, for my family.');
  for (const [key, expected] of Object.entries({
    age: 45, gender: 'female', state: 'Telangana', caste: 'sc', occupation: 'farmer',
    land_acres: 2.5, annual_income: 120000, disability: true, widowed: true,
    family_type: 'Family', family_type_stated: true,
  })) check(`English ${key}`, en[key], expected);

  const te = ctx.__api.localExtract(
    'నాకు 35 సంవత్సరాలు, నేను మహిళను, హనుమకొండలో నివసిస్తున్నాను. నేను ఎస్సీ రైతును; 2 ఎకరాల భూమి ఉంది. కుటుంబ వార్షిక ఆదాయం 80000 రూపాయలు. నేను దివ్యాంగురాలిని, వితంతువును. మా కుటుంబం కోసం.');
  for (const [key, expected] of Object.entries({
    age: 35, gender: 'female', state: 'Telangana', caste: 'sc', occupation: 'farmer',
    land_acres: 2, annual_income: 80000, disability: true, widowed: true,
    family_type: 'Family', family_type_stated: true,
  })) check(`Telugu ${key}`, te[key], expected);

  const negatives = ctx.__api.localExtract('I am not disabled and I am not widowed.');
  check('negative disability is retained', negatives.disability, false);
  check('negative widow status is retained', negatives.widowed, false);
  check('unstated family type remains unknown', negatives.family_type, undefined);

  const natural = ctx.__api.localExtract(
    'I have 32 years of age. Female, OBC, living in Visakhapatnam, I work as a tailor, own 1.5 acres, income Rs 10,000 per month, no disability, widowed, for my family.');
  for (const [key, expected] of Object.entries({
    age: 32, gender: 'female', state: 'Andhra Pradesh', caste: 'obc', occupation: 'tailor',
    land_acres: 1.5, annual_income: 120000, disability: false, widowed: true,
    family_type: 'Family', family_type_stated: true,
  })) check(`Natural wording ${key}`, natural[key], expected);

  const ageAtEnd = ctx.__api.localExtract('Widowed woman, age 40, farmer, 3 acres in Kurnool.');
  check('age phrase after label', ageAtEnd.age, 40);
  check('Telugu caste detected', ctx.__api.localExtract('నేను బీసీ రైతును').caste, 'obc');

  ctx.__api.STATE.useApi = true;
  ctx.fetch = async () => ({ ok: true, json: async () => ({ profile: {
    age: 49, state: null, occupation: null, annual_income: null, caste_category: 'sc',
  } }) });
  const merged = await ctx.__api.extractProfile('I am 50, a farmer in Warangal, income 90000');
  check('utterance value overrides conflicting API', merged.profile.age, 50);
  check('local location fills API omission', merged.profile.state, 'Telangana');
  check('local work fills API omission', merged.profile.occupation, 'farmer');
  check('local income fills API omission', merged.profile.annual_income, 90000);
  check('API caste key maps to browser profile', merged.profile.caste, 'sc');
  if (failures) process.exitCode = 1;
  else console.log('PROFILE EXTRACTION OK');
}

main().catch((err) => { console.error(err); process.exit(2); });
