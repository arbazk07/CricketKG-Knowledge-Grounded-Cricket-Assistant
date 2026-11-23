"""Validate deliverables and create the clean, curated submission archive."""
from pathlib import Path
import csv, hashlib, json, zipfile
from rdflib import Graph
import rdflib
ROOT=Path(__file__).resolve().parent; PARENT=ROOT.parent
src=ROOT/'Dataset'/'source'/'psl_json.zip'; instance=ROOT/'RDF_Knowledge_Graph'/'cricketkg_instances.ttl'; ontology=ROOT/'Ontology'/'cricketkg_ontology.ttl'; inferred=ROOT/'Inference'/'inferred_facts.ttl'
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
with zipfile.ZipFile(src) as z: matches=sum(n.lower().endswith('.json') and '/' not in n for n in z.namelist())
ig=Graph();ig.parse(instance,format='turtle'); og=Graph();og.parse(ontology,format='turtle'); fg=Graph();fg.parse(inferred,format='turtle')
query_files=sorted((ROOT/'Queries').glob('*.rq'));csv_files=sorted((ROOT/'Queries'/'results').glob('*.csv'))
assert matches==357,("unexpected source JSON count",matches)
assert len(ig)==1086248,("unexpected instance triple count",len(ig))
assert len(og)>0 and len(fg)>0
assert len(query_files)==14 and len(csv_files)==14,(len(query_files),len(csv_files))
for p in ROOT.rglob('*.py'):
 if '__pycache__' not in p.parts: compile(p.read_text(encoding='utf-8'),str(p),'exec')
for p in csv_files:
 with p.open(encoding='utf-8-sig',newline='') as f:
  rr=csv.reader(f); header=next(rr,None); rows=list(rr)
 assert header and rows,(p.name,'empty result')
log=(ROOT/'Queries'/'results'/'execution_log.txt').read_text(encoding='utf-8')
assert log.count('EXECUTED,')==14
sha_source=sha(src);sha_graph=sha(instance)
(ROOT/'MANIFEST.md').write_text(f'''# Package manifest\n\n- Source: Cricsheet PSL JSON archive; 357 JSON match files; archive README identifies JSON format 1.3.0.\n- Source archive SHA-256: `{sha_source}`\n- Instance graph: {len(ig):,} explicit triples across 357 matches and 83,799 deliveries.\n- Instance graph SHA-256: `{sha_graph}`\n- Ontology triples: {len(og):,}; derived inference triples: {len(fg):,}.\n- SPARQL files/results: {len(query_files)} queries executed locally with RDFLib {rdflib.__version__}; see `Queries/results/execution_log.txt`.\n- Inference: 10 death-over specialist classifications and 99 repeated-dismissal matchup relations materialized.\n- GraphDB: not run in this environment; see README for user-side procedure.\n''',encoding='utf-8')
(ROOT/'VALIDATION.txt').write_text(f'''Validation passed.\nSource match JSON files: {matches}\nInstance triples parsed: {len(ig)}\nOntology triples parsed: {len(og)}\nDerived triples parsed: {len(fg)}\nSPARQL query files: {len(query_files)}\nCSV result files with headers and rows: {len(csv_files)}\nPython scripts compiled: {len(list(ROOT.rglob('*.py')))}\nRDFLib: {rdflib.__version__}\nGraphDB execution: not performed; team-side task documented in README.md\n''',encoding='utf-8')
include=['README.md','MANIFEST.md','VALIDATION.txt','Dataset','Ontology','RDF_Knowledge_Graph','Queries','Inference','Visualizations','Report','package_submission.py']
target=PARENT/'AI3001_Iteration1_CricketKG.zip'
with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for entry in include:
  p=ROOT/entry
  if p.is_file(): z.write(p,Path(ROOT.name)/entry)
  else:
   for f in p.rglob('*'):
    if f.is_file() and '__pycache__' not in f.parts: z.write(f,Path(ROOT.name)/f.relative_to(ROOT))
with zipfile.ZipFile(target) as z:
 bad=z.testzip(); assert bad is None,bad
 names=z.namelist(); assert any(n.endswith('RDF_Knowledge_Graph/cricketkg_instances.ttl') for n in names)
 assert any(n.endswith('Report/Progress_Report.docx') for n in names)
 assert not any('CricketKG_Iteration1_Assets' in n for n in names)
print(f'Validation passed; ZIP entries: {len(names)}; size: {target.stat().st_size:,} bytes; triples: {len(ig):,}; queries: {len(query_files)}/14.')
print(f'ZIP: {target}')
