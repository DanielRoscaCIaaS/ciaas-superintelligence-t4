import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const args = Object.fromEntries(process.argv.slice(2).map((x, i, a) => x.startsWith('--') ? [x.slice(2), a[i + 1]] : null).filter(Boolean));
const sourceRoot = path.resolve(args['source-root'] || '../data/sources');
const output = path.resolve(args.output || 'data/slow_food_test3_v3_candidate_ledger.jsonl');

const decode = s => s
  .replace(/<[^>]+>/g, ' ')
  .replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&quot;/g, '"')
  .replace(/&#8217;|&rsquo;/g, '’').replace(/&#(d+);/g, (_, n) => String.fromCodePoint(Number(n)))
  .replace(/\s+/g, ' ').trim();
const sha256 = value => crypto.createHash('sha256').update(value).digest('hex');
const lines = p => fs.readFileSync(p, 'utf8').trim().split(/\r?\n/).filter(Boolean).map(JSON.parse);

function parseRomanian(html) {
  const section = html.match(/<article\b[\s\S]*?<\/article>/i)?.[0] || html;
  const re = /<h3[^>]*>\s*№\s*(\d+)\.\s*([\s\S]*?)<\/h3>([\s\S]*?)(?=<h3[^>]*>|<h2[^>]*>|<\/article>)/gi;
  const rows = [];
  for (const m of section.matchAll(re)) {
    const number = Number(m[1]);
    const title = decode(m[2]).replace(/\.$/, '');
    const procedure = decode(m[3]);
    const stepCount = procedure.split(/;\s*|,\s*(?=apoĭ|apoi|după|pe urmă|când|și apoi)|(?<=[.!?])\s+(?=[A-ZĂÂÎȘȚ])/iu).filter(x => x.trim().length >= 12).length;
    if (number <= 192 && procedure.length >= 40 && stepCount >= 2) {
      rows.push({
        candidate_id: `RO-KN1842-${String(number).padStart(3, '0')}`,
        country: 'RO', preparation_name: title, cultural_provenance: 'Moldavia / Romanian-language culinary record (1842)',
        raw_ingredients: null, raw_procedure: procedure,
        source: {author: 'Mihail Kogălniceanu and Costache Negruzzi', title: '200 rețete cercate de bucate, prăjituri și alte trebi gospodărești', year: '1842', url: 'https://llll.ro/200-retete-cercate/', source_record: `№ ${number}`, license_status: 'original public domain; digital transcription provenance retained'},
        extraction_status: 'candidate_requires_procedural_annotation'
      });
    }
  }
  return rows.slice(0, 167);
}

function splitBody(body) {
  const [ingredientPart = '', directionPart = ''] = body.split(/## Directions\s*/i);
  const ingredients = ingredientPart.replace(/## Ingredients\s*/i, '').split(/\r?\n/).map(x => x.replace(/^[-*]\s*/, '').trim()).filter(Boolean);
  const directions = directionPart.split(/\r?\n/).map(x => x.replace(/^\d+[.)]\s*/, '').trim()).filter(Boolean);
  return {ingredients, directions};
}

function archiveCandidates(slug, country, culture, limit) {
  const p = path.join(sourceRoot, 'open-recipe-archive', 'collections', slug, 'recipes.jsonl');
  return lines(p).map(x => ({x, parsed: splitBody(x.body)}))
    .filter(({parsed}) => parsed.ingredients.length > 0 && parsed.directions.length >= 2)
    .sort((a, b) => a.x.slug.localeCompare(b.x.slug)).slice(0, limit)
    .map(({x, parsed}, i) => ({
      candidate_id: `${country}-${String(i + 1).padStart(3, '0')}-${x.slug}`,
      country, preparation_name: x.title, cultural_provenance: culture,
      raw_ingredients: parsed.ingredients, raw_procedure: parsed.directions,
      source: {author: x.author || null, title: x.source_title, year: String(x.source_year || ''), url: x.source_url, source_record: `${x.collection}/${x.slug}`, license_status: x.license},
      extraction_status: 'candidate_requires_procedural_annotation'
    }));
}

const roPath = path.join(sourceRoot, 'romanian-kogalniceanu-1842', 'source.html');
const ro = parseRomanian(fs.readFileSync(roPath, 'utf8'));
const cn = archiveCandidates('chinese-kitchen', 'CN', 'China; The Chinese Cook Book (1917)', 167);
const us = archiveCandidates('ye-old-american', 'US', 'United States; Ye Old American Recipe Book', 167);
if (ro.length !== 167 || cn.length !== 167 || us.length !== 167) throw new Error(`Expected 167/167/167 candidates, got ${ro.length}/${cn.length}/${us.length}`);

const records = [...ro, ...cn, ...us];
fs.mkdirSync(path.dirname(output), {recursive: true});
fs.writeFileSync(output, records.map(JSON.stringify).join('\n') + '\n');
const manifest = {
  status: 'candidate ledger; not a validated training corpus', records: records.length,
  countries: {RO: ro.length, CN: cn.length, US: us.length},
  output_sha256: sha256(fs.readFileSync(output)),
  sources: [...new Set(records.map(x => x.source.url))],
  prohibited_use: 'confirmatory training until schema, provenance, annotation, equivalence and leakage gates pass'
};
fs.writeFileSync(output.replace(/\.jsonl$/i, '.manifest.json'), JSON.stringify(manifest, null, 2) + '\n');
console.log(JSON.stringify(manifest, null, 2));
