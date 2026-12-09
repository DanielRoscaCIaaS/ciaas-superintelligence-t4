import fs from 'node:fs';
import crypto from 'node:crypto';

const input = process.argv[2] || 'data/slow_food_test3_v3_candidate_ledger.jsonl';
const output = process.argv[3] || 'data/slow_food_test3_v3_annotation_queue.jsonl';
const rows = fs.readFileSync(input, 'utf8').trim().split(/\r?\n/).map(JSON.parse);
const hash = value => crypto.createHash('sha256').update(value).digest('hex');

const thermalRe = /\b(?:boil(?:ing|ed)?|bake(?:d)?|oven|heat(?:ed)?|hot|cold|warm|lukewarm|fire|flame|steam(?:ed)?|fry|fried|roast(?:ed)?|grill(?:ed)?|simmer|clocot|foc|cuptor|ferb|fearb|fiert|prăj|frige|jaratic|cald|rece)\b/giu;
const durationRe = /\b(?:\d+[\s-]*)?(?:seconds?|minutes?|hours?|days?|weeks?|months?|secunde?|minute?|ceas(?:urĭ|uri)?|ore|zile|săptăm(?:â|î)ni|luni)\b/giu;
const mechanicalTerms = ['mix','stir','beat','whisk','knead','grind','mash','cut','slice','chop','strain','sift','roll','press','fold','wrap','pour','drain','wash','peel','amestec','mestic','mestec','bate','pis','taie','toc','hăcui','streco','cern','frământ','toarn','spal','curăț'];

function stepText(raw) {
  if (Array.isArray(raw)) return raw;
  return String(raw)
    .split(/;\s*|,\s*(?=apoĭ|apoi|după|pe urmă|când|și apoi)|(?<=[.!?])\s+(?=[A-ZĂÂÎȘȚ])/iu)
    .map(x => x.trim()).filter(x => x.length >= 12);
}
function matches(text, re) { return [...text.matchAll(re)].map(x => x[0]); }
function mechanical(text) {
  const lower = text.toLocaleLowerCase('ro');
  return [...new Set(mechanicalTerms.filter(x => lower.includes(x)))];
}
function primitiveSuggestions(text) {
  const lower = text.toLocaleLowerCase('ro'); const p = new Set(['P6']);
  if (/repeat|again|contin|until|până|iar|earăș|tot\s/.test(lower)) p.add('P1');
  if (/wait|rest|stand|overnight|hour|day|minute|las[ăĭ]|șad/.test(lower)) p.add('P2');
  if (/mix|combine|add|amestec|mestic|pune|puĭ/.test(lower)) p.add('P3');
  if (/until|temperature|low heat|high heat|covered|până|încet|acoper/.test(lower)) p.add('P4');
  if (/shape|form|roll|wrap|cut|slice|facĭ|taĭ|așez/.test(lower)) p.add('P5');
  if (/pour|transfer|drain|strain|toarn|streco|scoț/.test(lower)) p.add('P7');
  if (/preserv|ferment|dry|cool|store|mur|usuc|răce|păstr/.test(lower)) p.add('P8');
  return [...p].sort();
}

const queue = rows.map(r => ({
  candidate_id: r.candidate_id, country: r.country, preparation_name: r.preparation_name,
  cultural_provenance: r.cultural_provenance, source: r.source, raw_ingredients: r.raw_ingredients,
  material_inputs_review: null, initial_material_state_review: null, final_material_state_review: null,
  functional_family_review: null, equivalence_group_review: null,
  steps: stepText(r.raw_procedure).map((text, i) => ({
    order: i + 1, source_evidence: text,
    operation_review: null, input_state_review: null, intermediate_state_review: null,
    observable_transformation_review: null, output_state_review: null,
    thermal_evidence: matches(text, thermalRe), duration_evidence: matches(text, durationRe),
    mechanical_suggestions: mechanical(text), primitive_suggestions: primitiveSuggestions(text),
    reviewer_primitives: null
  })),
  annotation_status: 'pending_human_review', reviewer: null, adjudicator: null
}));

fs.writeFileSync(output, queue.map(JSON.stringify).join('\n') + '\n');
const report = {
  status: 'annotation queue; automated fields are suggestions, not validated facts', records: queue.length,
  steps: queue.reduce((n, r) => n + r.steps.length, 0),
  records_with_fewer_than_two_steps: queue.filter(r => r.steps.length < 2).map(r => r.candidate_id),
  input_sha256: hash(fs.readFileSync(input)), output_sha256: hash(fs.readFileSync(output))
};
fs.writeFileSync(output.replace(/\.jsonl$/i, '.report.json'), JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report, null, 2));
