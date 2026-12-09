import fs from 'node:fs';
import crypto from 'node:crypto';

const input = process.argv[2] || 'data/slow_food_test3_v3_annotation_queue.jsonl';
const output = process.argv[3] || 'data/slow_food_test3_v3_preflight_status.json';
const rows = fs.readFileSync(input, 'utf8').trim().split(/\r?\n/).map(JSON.parse);
const leakagePath='data/slow_food_test3_v3_leakage_audit.json';
const leakage=fs.existsSync(leakagePath)?JSON.parse(fs.readFileSync(leakagePath,'utf8')):null;
const sha256 = value => crypto.createHash('sha256').update(value).digest('hex');
const countries = Object.fromEntries(['RO','CN','US'].map(c => [c, rows.filter(r => r.country === c).length]));
const requiredRecordReview = ['material_inputs_review','initial_material_state_review','final_material_state_review','functional_family_review','equivalence_group_review'];
const requiredStepReview = ['operation_review','input_state_review','output_state_review','reviewer_primitives'];
const pendingRecords = rows.filter(r => r.annotation_status !== 'adjudicated' || requiredRecordReview.some(k => r[k] == null));
const steps = rows.flatMap(r => r.steps.map(s => ({record_id:r.candidate_id,...s})));
const pendingSteps = steps.filter(s => requiredStepReview.some(k => s[k] == null));
const duplicateIds = rows.map(r => r.candidate_id).filter((x,i,a) => a.indexOf(x) !== i);
const invalidOrder = rows.filter(r => r.steps.some((s,i) => s.order !== i + 1)).map(r => r.candidate_id);
const invalidSources = rows.filter(r => !/^https?:\/\//.test(r.source?.url || '') || !r.source?.license_status).map(r => r.candidate_id);
const structural = rows.length === 501 && Object.values(countries).every(n => n === 167) && !duplicateIds.length && !invalidOrder.length && !invalidSources.length && rows.every(r => r.steps.length >= 2);
const semantic = pendingRecords.length === 0 && pendingSteps.length === 0;
const report = {
  project: 'CIaaS Superintelligence — Slow Food Test 3 — 501', protocol: 'Test 3 V3',
  generated_from_sha256: sha256(fs.readFileSync(input)), records: rows.length, countries, steps: steps.length,
  gates: {
    balanced_501_and_structurally_valid: structural,
    semantic_annotation_and_adjudication_complete: semantic,
    duplicate_and_source_leakage_audit_complete: leakage?.status === 'PASS_AT_PREREGISTERED_THRESHOLDS',
    equivalence_groups_frozen: false,
    module_a_fact_and_token_equivalence_passed: false,
    module_b_transfer_integration_smoke_passed: false,
    energy_telemetry_smoke_passed: false,
    persistent_smoke_block_externally_verified: false
  },
  pending: {records_requiring_review: pendingRecords.length, steps_requiring_review: pendingSteps.length},
  errors: {duplicate_ids: duplicateIds, invalid_step_order_records: invalidOrder, invalid_source_records: invalidSources},
  confirmatory_reload_allowed: false,
  status: structural ? 'STRUCTURAL GATE PASSED; SEMANTIC REVIEW REQUIRED' : 'STRUCTURAL GATE FAILED'
};
report.confirmatory_reload_allowed = Object.values(report.gates).every(Boolean);
fs.writeFileSync(output, JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report, null, 2));
if (process.argv.includes('--require-ready') && !report.confirmatory_reload_allowed) process.exitCode = 2;
