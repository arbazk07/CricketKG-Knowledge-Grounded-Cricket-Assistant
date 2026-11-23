"""Build a small label-to-match index for query-time path retrieval."""
import json
from collections import defaultdict
from pathlib import Path
from rdflib import Graph, RDF, RDFS

ROOT=Path(__file__).resolve().parents[1]
CHUNKS=ROOT/'results'/'match_graphs'
OUT=ROOT/'results'/'entity_chunk_index.json'

def main():
    files=sorted(CHUNKS.glob('*.ttl'))
    if not files: raise SystemExit('Match chunks not found; run Dataset/convert_cricsheet_to_rdf.py first.')
    index=defaultdict(dict)
    for path in files:
        graph=Graph(); graph.parse(path,format='turtle')
        for entity,label in graph.subject_objects(RDFS.label):
            if not isinstance(label,str): label=str(label)
            types=sorted(str(t).split('#')[-1] for t in graph.objects(entity,RDF.type))
            slot=index[label.casefold()].setdefault(str(entity),{'label':label,'types':types,'chunks':[]})
            if path.name not in slot['chunks']: slot['chunks'].append(path.name)
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(index,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(f'Indexed {sum(len(v) for v in index.values())} label/entity pairs from {len(files)} match graphs: {OUT}')

if __name__=='__main__': main()
