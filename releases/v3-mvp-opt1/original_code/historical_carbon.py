from pathlib import Path
import csv,zipfile,statistics as st,hashlib,json
d=Path(__file__).resolve().parent
f=d.parent.parent/'CIaaS-Superintelligence-T4-five-seed-release.zip'
with zipfile.ZipFile(f) as z:
 code=z.read('paired_slow_food_benchmark.py').decode()
 assert 'energy_kwh = tracker.stop()' in code and 'energy_kwh * 1000' in code
 rows=[r for r in csv.DictReader(z.read('outputs/multiseed_ablation/all_seed_results.csv').decode().splitlines()) if r['layer']=='slow_food_22']
 assert len(rows)==5
 assert not any(n.endswith('emissions.csv') for n in z.namelist())
s=[float(r['energy_saving_percent']) for r in rows]
v=st.mean(s);delta=2.776*st.stdev(s)/len(s)**.5
ref=next(csv.DictReader((d.parent/'audit92-emissions.csv').open()))
o=dict(archive_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),code_sha256=hashlib.sha256(code.encode()).hexdigest(),mean_paired_percent=v,ci95=[v-delta,v+delta],historical_ci_g_kwh=None,wh=None,rows=[dict(seed=r['seed'],baseline_g=float(r['baseline_energy_wh']),semantic_g=float(r['ciaas_energy_wh']),paired_percent=float(r['energy_saving_percent'])) for r in rows],scenario_reference=dict(codecarbon=ref['codecarbon_version'],timestamp=ref['timestamp'],region=ref['region'],emissions_kg=float(ref['emissions']),kwh=float(ref['energy_consumed']),factor=1000*float(ref['emissions'])/float(ref['energy_consumed'])))
assert abs(v-24.457583)<1e-5
(d/'historical_carbon.json').write_text(json.dumps(o,indent=2))
print(v,o['ci95'],st.mean(x['baseline_g'] for x in o['rows']),st.mean(x['semantic_g'] for x in o['rows']))
