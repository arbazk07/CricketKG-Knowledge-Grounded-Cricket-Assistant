"""Build the consolidated CricketKG course project report."""
from __future__ import annotations
import csv, json, re, sys
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Report'/'CricketKG_Iteration2_Technical_Report.docx'
NAVY='343434'; TEAL='555555'; PALE='F1F1F1'; LIGHT='D9D9D9'; BLACK='000000'

def shade(cell, fill):
    pr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),fill); pr.append(shd)

def set_repeat_table_header(row):
    trPr=row._tr.get_or_add_trPr(); el=OxmlElement('w:tblHeader'); el.set(qn('w:val'),'true'); trPr.append(el)

def set_row_cant_split(row):
    trPr=row._tr.get_or_add_trPr(); el=OxmlElement('w:cantSplit'); trPr.append(el)

def set_cell_margins(cell, top=95, start=110, bottom=95, end=110):
    tc=cell._tc; tcPr=tc.get_or_add_tcPr(); margins=tcPr.first_child_found_in('w:tcMar')
    if margins is None: margins=OxmlElement('w:tcMar'); tcPr.append(margins)
    for m,v in [('top',top),('start',start),('bottom',bottom),('end',end)]:
        node=margins.find(qn('w:'+m))
        if node is None: node=OxmlElement('w:'+m); margins.append(node)
        node.set(qn('w:w'),str(v)); node.set(qn('w:type'),'dxa')

def set_font(run, name='Aptos', size=10, bold=None, color=BLACK, italic=None):
    run.font.name=name; run._element.get_or_add_rPr().rFonts.set(qn('w:ascii'),name); run._element.get_or_add_rPr().rFonts.set(qn('w:hAnsi'),name)
    run.font.size=Pt(size); run.font.color.rgb=RGBColor.from_string(color)
    if bold is not None: run.bold=bold
    if italic is not None: run.italic=italic

def p(doc,text='',style=None,boldlead=None,align=None,italic=False):
    text=text.replace('`','')
    para=doc.add_paragraph(style=style)
    if boldlead and text.startswith(boldlead):
        set_font(para.add_run(boldlead),bold=True); set_font(para.add_run(text[len(boldlead):]) )
    else: set_font(para.add_run(text),italic=italic)
    if align is not None: para.alignment=align
    para.paragraph_format.space_after=Pt(6); para.paragraph_format.line_spacing=1.08
    return para

def heading(doc,text,level=1):
    h=doc.add_heading(text,level=level)
    for r in h.runs: set_font(r,size={1:16,2:12,3:10.5}.get(level,10),bold=True,color=BLACK)
    h.paragraph_format.keep_with_next=True; h.paragraph_format.space_before=Pt(12 if level==1 else 8); h.paragraph_format.space_after=Pt(4)
    return h

def table(doc,headers,rows,widths=None,font=8.5):
    t=doc.add_table(rows=1,cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False
    set_repeat_table_header(t.rows[0])
    for j,title in enumerate(headers):
        c=t.rows[0].cells[j]; c.text=''; shade(c,NAVY); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; set_cell_margins(c)
        rr=c.paragraphs[0].add_run(str(title)); set_font(rr,size=font,bold=True,color='FFFFFF')
    for i,row in enumerate(rows):
        cells=t.add_row().cells
        set_row_cant_split(t.rows[-1])
        for j,val in enumerate(row):
            c=cells[j]; c.text=''; c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; set_cell_margins(c)
            if i%2==1: shade(c,'F3F6F8')
            para=c.paragraphs[0]; para.paragraph_format.space_after=Pt(0); para.paragraph_format.line_spacing=1.0
            set_font(para.add_run(str(val).replace('`','')),size=font,color=BLACK)
    if widths:
        for row in t.rows:
            for c,w in zip(row.cells,widths): c.width=Inches(w)
    doc.add_paragraph().paragraph_format.space_after=Pt(2)
    return t

def bullet(doc,text,number=False):
    style='List Number' if number else 'List Bullet'; para=doc.add_paragraph(style=style)
    set_font(para.add_run(text),size=10); para.paragraph_format.space_after=Pt(3); para.paragraph_format.line_spacing=1.04
    return para

def caption(doc,text):
    para=doc.add_paragraph(); para.alignment=WD_ALIGN_PARAGRAPH.CENTER
    set_font(para.add_run(text),size=8.5,color='475866',italic=True); para.paragraph_format.space_after=Pt(8); para.paragraph_format.keep_together=True

def figure(doc,path,width,caption_text):
    if Path(path).name == 'psl_overview.png':
        from PIL import Image, ImageOps
        gray_path=ROOT/'Report'/'psl_overview_grayscale.png'
        ImageOps.grayscale(Image.open(path)).convert('RGB').save(gray_path)
        path=gray_path
    para=doc.add_paragraph(); para.alignment=WD_ALIGN_PARAGRAPH.CENTER; para.paragraph_format.space_after=Pt(2)
    para.add_run().add_picture(str(path),width=Inches(width)); para.paragraph_format.keep_together=True
    caption(doc,caption_text)

def page_field(paragraph):
    r=paragraph.add_run(); set_font(r,size=8,color='667784')
    begin=OxmlElement('w:fldChar'); begin.set(qn('w:fldCharType'),'begin')
    instr=OxmlElement('w:instrText'); instr.set(qn('xml:space'),'preserve'); instr.text=' PAGE '
    separate=OxmlElement('w:fldChar'); separate.set(qn('w:fldCharType'),'separate')
    text=OxmlElement('w:t'); text.text='1'
    end=OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'),'end')
    for e in (begin,instr,separate,text,end): r._r.append(e)

def add_footer(section):
    f=section.footer; para=f.paragraphs[0]; para.alignment=WD_ALIGN_PARAGRAPH.CENTER
    set_font(para.add_run('CricketKG  |  AI-3001 KRR  |  '),size=8,color='667784'); page_field(para)

def make_architecture_image(path):
    from PIL import Image, ImageDraw, ImageFont
    w,h=1800,430; im=Image.new('RGB',(w,h),'white'); d=ImageDraw.Draw(im)
    font_path='C:/Windows/Fonts/arial.ttf'; bold_path='C:/Windows/Fonts/arialbd.ttf'
    f=ImageFont.truetype(font_path,28); fb=ImageFont.truetype(bold_path,31); small=ImageFont.truetype(font_path,21)
    boxes=[('Question','Natural-language input'),('Intent route','Known entity + pattern'),('KG retrieval','Paths or SPARQL rows'),('Evidence context','IDs + provenance'),('LLM answer','Only when evidence exists'),('UI result','Answer + evidence / abstain')]
    x0=35; gap=22; bw=266; bh=195; y=100
    for i,(title,sub) in enumerate(boxes):
        x=x0+i*(bw+gap); fill='#'+PALE if i<4 else ('#EEEEEE' if i==4 else '#F3F3F3')
        d.rounded_rectangle((x,y,x+bw,y+bh),radius=20,fill=fill,outline='#'+(TEAL if i>=2 else NAVY),width=4)
        bb=d.textbbox((0,0),title,font=fb); d.text((x+(bw-(bb[2]-bb[0]))/2,y+35),title,font=fb,fill='#'+NAVY)
        lines=[]; words=sub.split(); cur=''
        for word in words:
            test=(cur+' '+word).strip()
            if d.textbbox((0,0),test,font=small)[2]>bw-30:
                lines.append(cur); cur=word
            else: cur=test
        if cur: lines.append(cur)
        yy=y+100
        for line in lines:
            bb=d.textbbox((0,0),line,font=small); d.text((x+(bw-(bb[2]-bb[0]))/2,yy),line,font=small,fill='#344955'); yy+=32
        if i<len(boxes)-1:
            ax=x+bw+4; ay=y+bh//2
            d.line((ax,ay,ax+gap-9,ay),fill='#'+TEAL,width=5)
            d.polygon([(ax+gap-9,ay),(ax+gap-20,ay-9),(ax+gap-20,ay+9)],fill='#'+TEAL)
    im.save(path)

def make_evaluation_charts(out_dir):
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.edgecolor':'#555555','axes.labelcolor':'#222222','xtick.color':'#333333','ytick.color':'#333333','text.color':'#222222','figure.facecolor':'white','axes.facecolor':'white'})
    # Keep every series on a common 0-100 scale so the evaluation measures are comparable.
    fig,ax=plt.subplots(figsize=(8.0,3.5))
    labels=['Question-only factual match','Grounded factual match','Grounded citation validity','Grounded answer-row coverage']
    values=[0,100,90,72/619*100]
    bars=ax.barh(labels,values,color=['#A0A0A0','#3B3B3B','#686868','#AFAFAF'],height=.58)
    ax.set_xlim(0,108); ax.set_xlabel('Questions or rows (%)'); ax.set_xticks([0,20,40,60,80,100]); ax.grid(axis='x',color='#E3E3E3',linewidth=.8); ax.set_axisbelow(True); ax.invert_yaxis()
    for bar,val,label in zip(bars,values,['0/10','10/10','9/10','72/619']): ax.text(min(val+1,101),bar.get_y()+bar.get_height()/2,label,va='center',ha='left',fontweight='bold')
    for spine in ['top','right','left']: ax.spines[spine].set_visible(False)
    fig.tight_layout(); fig.savefig(out_dir/'evaluation_results.png',dpi=220,bbox_inches='tight'); plt.close(fig)

    with (ROOT/'reasoning/evaluation/multihop_metrics.csv').open(encoding='utf-8-sig',newline='') as f: records=list(csv.DictReader(f))
    fig,(ax1,ax2)=plt.subplots(1,2,figsize=(8.0,3.5))
    ids=[r['id'] for r in records]; hops=[int(r['hops']) for r in records]; paths=[int(r['complete_paths']) for r in records]; answers=[int(r['unique_answers']) for r in records]
    ax1.bar(ids,hops,color='#555555',width=.62); ax1.set_ylabel('Configured path length (hops)'); ax1.set_ylim(0,max(hops)+1); ax1.set_yticks(range(0,max(hops)+1)); ax1.grid(axis='y',color='#E3E3E3',linewidth=.8); ax1.set_axisbelow(True); ax1.set_title('Request depth')
    ax2.bar(ids,paths,color='#858585',label='Valid paths'); ax2.plot(ids,answers,color='#222222',marker='o',linewidth=1.5,label='Unique answers'); ax2.set_ylabel('Count'); ax2.grid(axis='y',color='#E3E3E3',linewidth=.8); ax2.set_axisbelow(True); ax2.set_title('Traversal output'); ax2.legend(frameon=False,loc='upper left')
    for ax in (ax1,ax2):
        ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False); ax.tick_params(axis='x',rotation=0)
    fig.tight_layout(); fig.savefig(out_dir/'multihop_evaluation.png',dpi=220,bbox_inches='tight'); plt.close(fig)

    fig,ax=plt.subplots(figsize=(8.0,3.2))
    names=['Ontology T-Box','Derived facts','Explicit instance A-Box']; counts=[157,1155,1086248]
    bars=ax.barh(names,counts,color=['#B8B8B8','#777777','#383838'],height=.56)
    ax.set_xscale('log'); ax.set_xlabel('RDF statements (log scale)'); ax.grid(axis='x',which='both',color='#E3E3E3',linewidth=.8); ax.set_axisbelow(True); ax.invert_yaxis()
    for bar,n in zip(bars,counts): ax.text(n*1.15,bar.get_y()+bar.get_height()/2,f'{n:,}',va='center',ha='left',fontweight='bold')
    ax.set_xlim(40,3000000)
    for spine in ['top','right','left']: ax.spines[spine].set_visible(False)
    fig.tight_layout(); fig.savefig(out_dir/'graph_scale.png',dpi=220,bbox_inches='tight'); plt.close(fig)

def add_toc_field(doc):
    para=doc.add_paragraph()
    r=para.add_run(); begin=OxmlElement('w:fldChar'); begin.set(qn('w:fldCharType'),'begin')
    instr=OxmlElement('w:instrText'); instr.set(qn('xml:space'),'preserve'); instr.text=' TOC \\o "1-2" \\h \\z \\u '
    separate=OxmlElement('w:fldChar'); separate.set(qn('w:fldCharType'),'separate')
    text=OxmlElement('w:t'); text.text='Open this report in Word and update the table of contents if needed.'
    end=OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'),'end')
    for item in (begin,instr,separate,text,end): r._r.append(item)

def main():
    ev=json.loads((ROOT/'reasoning/evaluation/explainability_cases.json').read_text(encoding='utf-8'))
    metrics=list(csv.DictReader((ROOT/'reasoning/evaluation/multihop_metrics.csv').open(encoding='utf-8-sig')))
    llm_review=json.loads((ROOT/'reasoning/evaluation/grounded_llm_comparison_reviewed.json').read_text(encoding='utf-8'))
    cq_lines=(ROOT/'Queries/COMPETENCY_QUESTIONS.md').read_text(encoding='utf-8').splitlines()
    cqs=[]
    for line in cq_lines:
        if line.startswith('| CQ'):
            parts=[x.strip() for x in line.strip('|').split('|')]
            if len(parts)>=4: cqs.append(parts[:4])
    arch=ROOT/'Report'/'kg_grounded_architecture.png'; make_architecture_image(arch)
    make_evaluation_charts(ROOT/'Report')
    doc=Document(); sec=doc.sections[0]
    sec.top_margin=Inches(.72); sec.bottom_margin=Inches(.68); sec.left_margin=Inches(.8); sec.right_margin=Inches(.8)
    sec.different_first_page_header_footer=True
    for name,size in [('Normal',10),('Title',27),('Heading 1',16),('Heading 2',12),('Heading 3',10.5)]:
        st=doc.styles[name]; st.font.name='Aptos'; st._element.rPr.rFonts.set(qn('w:ascii'),'Aptos'); st._element.rPr.rFonts.set(qn('w:hAnsi'),'Aptos'); st.font.size=Pt(size); st.font.color.rgb=RGBColor.from_string(BLACK)
    title_ppr=doc.styles['Title']._element.get_or_add_pPr()
    title_border=title_ppr.find(qn('w:pBdr'))
    if title_border is not None: title_ppr.remove(title_border)
    doc.styles['Normal'].paragraph_format.space_after=Pt(6); doc.styles['Normal'].paragraph_format.line_spacing=1.08
    add_footer(sec)
    core=doc.core_properties; core.title='CricketKG Course Project Report'; core.subject='AI-3001 Knowledge Representation and Reasoning course project'; core.author='CricketKG Project Team'

    # Cover page
    for _ in range(3): doc.add_paragraph()
    title=doc.add_paragraph(style='Title'); title.alignment=WD_ALIGN_PARAGRAPH.CENTER; title.paragraph_format.space_after=Pt(9)
    set_font(title.add_run('CricketKG Course Project Report'),size=27,bold=True,color=BLACK)
    sub=doc.add_paragraph(); sub.alignment=WD_ALIGN_PARAGRAPH.CENTER; set_font(sub.add_run('Knowledge-Grounded T20 Tactical Scouting and Matchup Reasoning Assistant'),size=14,bold=True,color=TEAL)
    p(doc,'AI-3001 Knowledge Representation and Reasoning',align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc,'FAST-NUCES  |  Fall 2026  |  Section BAI-5A',align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc,'Repository: github.com/arbazk07/CricketKG-Knowledge-Grounded-Cricket-Assistant',align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc,'Prepared 29 November 2026',align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_paragraph()
    p(doc,'Muhammad Taha Ehtisham  |  24P-0008',align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc,'Arbaz Khan  |  24P-0047',align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc,'Muhammad Izen Ali  |  21I-0320',align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_paragraph()
    status=doc.add_table(rows=1,cols=1); status.alignment=WD_TABLE_ALIGNMENT.CENTER; c=status.cell(0,0); shade(c,'EEEEEE'); set_cell_margins(c,180,200,180,200)
    c.text=''; para=c.paragraphs[0]; para.alignment=WD_ALIGN_PARAGRAPH.CENTER
    set_font(para.add_run('CONSOLIDATED PROJECT REPORT  |  ITERATION 1 AND ITERATION 2'),size=10,bold=True,color='333333')
    p(doc,'AI-3001  |  Fall 2026  |  Repository owner: arbazk07',align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_page_break()

    heading(doc,'Abstract')
    p(doc,'CricketKG is an explainable knowledge-graph system for Pakistan Super League scouting questions. It converts the bundled Cricsheet ball-by-ball archive into an RDF graph and combines a 19-class ontology, fourteen SPARQL competency queries, two explicit rule-based inference methods, bounded multi-hop traversal, and a Streamlit assistant that retrieves evidence before invoking a language model. The rebuilt dataset contains 357 matches, 83,799 deliveries, 1,086,248 explicit A-Box statements, and 1,155 derived statements. All fourteen query exports match the preserved Iteration 1 outputs; five reasoning examples produced 3,008 validated paths. A paired `gpt-4o-mini` evaluation on ten fixed questions recorded 0/10 question-only factual matches, 10/10 grounded factual matches, 9/10 citation-valid grounded responses, and 72/619 answer rows covered by valid citations. These results describe this corpus and rubric. They do not estimate general model performance or answer completeness.')
    p(doc,'Keywords: knowledge representation, RDF, SPARQL, path reasoning, provenance, retrieval-augmented generation, Pakistan Super League.',italic=True)
    doc.add_page_break()
    heading(doc,'Report contents')
    add_toc_field(doc)
    doc.add_page_break()

    heading(doc,'Executive Summary')
    p(doc,'CricketKG turns ball-by-ball Pakistan Super League records into an RDF knowledge graph that can answer statistical, rule-based, and relational questions. This report consolidates the verified Iteration 1 foundation and the Iteration 2 work completed in the repository. It documents the memory-bounded rebuild, two explicit-threshold inference rules, a bounded multi-hop path reasoner, a query-time evidence retriever, and a Streamlit assistant that refuses to call an LLM when retrieval returns no evidence.')
    p(doc,'The local regression verified 357 match files, 83,799 deliveries, 1,086,248 A-Box statements, a 157-triple ontology with 19 declared classes, 1,155 derived triples, and exact row equivalence for all fourteen original query exports. Five path-reasoning examples cover two through seven hops; 3,008 output paths passed edge and source-reference checks. These are reproducible local results. Selected GraphDB screenshots evidence selected Q11-Q13 checks and a visual graph, not a full GraphDB run of all fourteen queries.')
    p(doc,'The paired evaluation was completed with gpt-4o-mini on the original ten competency questions. An answer-key comparison found the grounded responses factually correct on all ten questions; the question-only baseline matched none of the corpus-specific answer rows. Nine grounded responses passed evidence-ID validation. One answer had the correct totals but invalid citation IDs. The fixed question set defines the scope of these results; they are not a general benchmark.')
    p(doc,'The repository preserves the original Iteration 1 state at tag `iteration-1-submission`. Its milestone history documents the progression from a memory-bounded data pipeline through path reasoning, evidence retrieval, and live model evaluation. The final implementation and reproducibility details are available from the public repository link on the cover record.')
    heading(doc,'Project at a Glance',2)
    table(doc,['Area','Verified status'],[
        ('Source data','357 Cricsheet PSL match JSON files; 83,799 delivery records'),
        ('Knowledge representation','157 ontology triples; 19 declared classes; 1,086,248 explicit instance statements'),
        ('Symbolic inference','Two project rules; 1,155 materialized facts; reproducible against Iteration 1 tag'),
        ('SPARQL','14 query files; all 14 result CSVs re-executed and row-equivalent'),
        ('Modern reasoning','Predicate-constrained simple paths; five examples; all 3,008 saved paths validated'),
        ('Assistant','Streamlit retrieval and evidence UI; citation-ID checks; no-evidence abstention'),
        ('Paired LLM comparison','gpt-4o-mini: 0/10 baseline and 10/10 grounded value matches; 9/10 citations valid; 72/619 rows covered'),
    ],[1.55,4.9],8.5)

    heading(doc,'1. Problem and Domain Scope')
    p(doc,'Cricket statistics are spread across matches, teams, players, innings, overs, deliveries, dismissals, and venues. A single total can answer a narrow statistic; a scouting question often needs connected facts, such as identifying the batter, dismissal event, bowler, match, and venue that support a claim. CricketKG represents those entities and relations in RDF and combines query, inference, traversal, and evidence presentation. The project extends the Iteration 1 data-and-query foundation with two course-focused components: an auditable multi-hop traversal engine and a retrieval-first language-model interface.')
    p(doc,'The current corpus is the Cricsheet Pakistan Super League JSON archive bundled with the Iteration 1 source package [1]. Results and conclusions are bounded by that archive and its 357 included matches. The system does not predict future scores or claim coverage of all cricket competitions or all PSL history.')
    p(doc,'The source archive includes its README and Open Data Commons Attribution License. The archive CRC and source manifest hash were verified. The project retains the original data archive rather than relying on an external download during rebuild.')

    heading(doc,'2. Data Processing and Graph Construction')
    p(doc,'The converter reads the ZIP one match at a time, constructs a match-sized RDF graph, writes a Turtle chunk, and uses SQLite keys to deduplicate global statements without holding the full graph in RDFLib memory. This was necessary because a direct parse of the combined 1.08-million-statement graph raised `MemoryError` on the host. The supported reproducible workflow operates over match chunks; the monolithic in-memory parse is not claimed to work here.')
    table(doc,['Artifact','Verified count','Meaning'],[
        ('Source match records','357','JSON match files in archive'),
        ('Delivery events','83,799','Delivery records independently counted from source JSON'),
        ('A-Box statements','1,086,248','Explicit instance data; generated Turtle line count'),
        ('Ontology statements','157','Turtle parse count for T-Box/schema file'),
        ('Derived statements','1,155','Materialized output of the two project rules'),
    ],[1.45,1.15,3.85],8.5)
    heading(doc,'URI and provenance design',2)
    p(doc,'The graph uses the project namespace `http://example.org/cricketkg#`. Match URIs embed the Cricsheet match ID. Delivery and dismissal URIs use match ID, innings, over, ball, and dismissal index components where applicable. Each match chunk includes its source match ID, so a reasoning result can be checked against the corresponding archive file. This URI pattern supports stable event links and keeps source provenance attached to the RDF facts.')
    figure(doc,ROOT/'Visualizations'/'psl_overview.png',6.35,'Figure 1. PSL dataset overview chart generated from query and inference results. The chart is an analytical visualization, not a GraphDB screenshot.')
    figure(doc,ROOT/'Report'/'graph_scale.png',6.15,'Figure 2. RDF statement counts by graph layer. The horizontal axis is logarithmic to make the schema, derived facts, and instance data legible together.')

    heading(doc,'3. Ontology and Competency Questions')
    p(doc,'The Turtle ontology declares 19 OWL classes and object/datatype properties. Its hierarchy includes Player with Batter and Bowler subclasses, MatchPhase with Powerplay, MiddleOvers, and DeathOver subclasses, as well as match, innings, over, delivery, dismissal, team, venue, season, and source-dataset entities. The schema also includes subclass and symmetric-property constructs.')
    figure(doc,ROOT/'Ontology'/'Screenshots'/'Classes.JPG',5.25,'Figure 3. Protégé class hierarchy included in the project evidence.')
    p(doc,'The fourteen original competency questions map to the existing Q01-Q14 SPARQL files. They span aggregation, filtering, inference, multi-hop traversal, and exact event lookup. CQ6 and CQ11 depend on the project-defined inferences; CQ9 and CQ14 focus on dismissal provenance.')
    rows=[]
    for parts in cqs:
        rows.append((parts[0].replace('CQ',''),parts[1],parts[2],parts[3]))
    table(doc,['CQ','Original competency question','Category','Graph path / query'],rows,[.36,3.0,1.05,2.0],7.2)
    heading(doc,'Query execution evidence',2)
    p(doc,'All fourteen `.rq` files were run locally with RDFLib 7.6.0 after the graph was rebuilt. The match-chunk query runner merges partial aggregates globally so ranking, HAVING conditions, and LIMIT behavior match the dataset-level query. Every regenerated CSV was compared to the tagged Iteration 1 output by row multiset and matched exactly. GraphDB Workbench evidence is limited to selected Q11-Q13 verifications and a visual graph.')
    figure(doc,ROOT/'Queries'/'Verifications'/'query13(a).JPG',6.35,'Figure 4. GraphDB Workbench Q13 event-level query screenshot. The result display is capped at 500 rows.')
    figure(doc,ROOT/'Visualizations'/'Visualize-Graph-URL.JPG',5.8,'Figure 5. GraphDB Workbench graph view from the included project evidence.')

    heading(doc,'4. Symbolic Inference')
    p(doc,'Two implemented rules derive classifications and relations from explicit dismissal records. Their thresholds are project heuristics for the included archive, not official cricket classifications. Inferred triples remain separate from source facts and are accompanied by proof tables with match IDs and delivery URIs.')
    table(doc,['Rule','Condition used in CricketKG','Example result'],[
        ('Death-over specialist','At least 30 bowler-credited wickets in overs 16-20 and at least 10 distinct matches. Run-outs, retired hurt/out, and obstructing-the-field are excluded.','Shaheen Shah Afridi: 68 wickets in 42 matches; Hasan Ali: 58 in 40.'),
        ('Dominant matchup / bowling nemesis','At least 3 credited dismissals of the same batter across at least 3 distinct matches.','Haris Rauf -> Khushdil Shah: 7 dismissals in 7 matches; Shadab Khan -> Mohammad Rizwan: 7 in 7.'),
    ],[1.2,3.5,2.1],8.0)
    p(doc,'The rule output contains 10 death-over specialist classifications and 99 repeated-dismissal relations. Inference was regenerated from match chunks and compared by RDF graph isomorphism to the tagged Iteration 1 inference graph; all 1,155 derived triples matched.')
    p(doc,'Example proof: Shaheen Shah Afridi meets the death-over threshold with 68 credited wickets over 42 distinct matches. Sample event URIs include `delivery_1128837_1_16_3` and `delivery_1128841_1_20_3`. The rule result means only that this dataset record satisfies the stated threshold.')
    heading(doc,'Inference rule examples',2)
    p(doc,'The death-over rule groups eligible bowler-credited dismissal events by bowler, counts events in overs 16–20, and requires both a wicket threshold and appearances across distinct matches. For Shaheen Shah Afridi, the source-backed aggregate is 68 credited wickets across 42 matches, which satisfies the configured thresholds of 30 wickets and 10 matches.')
    p(doc,'The matchup rule groups credited dismissal events by bowler and dismissed batter, then retains pairs with at least three dismissals across at least three distinct matches. Haris Rauf’s seven credited dismissals of Khushdil Shah in seven matches satisfy the configured rule. In both cases, the system stores derived triples separately and retains source event references for inspection.')

    heading(doc,'5. Modern Knowledge Graph Reasoning')
    p(doc,'CricketKG implements Option C: bounded multi-hop KG reasoning. A structured request supplies a start URI, optional target type, hop limits, and either an exact predicate sequence or an allowed predicate set. The engine performs breadth-first traversal over explicit RDF edges, prevents repeated nodes in a path, and returns each intermediate entity, predicate, direction, match ID, and delivery URI. A missing path yields no result. The engine does not predict or insert unobserved triples.')
    p(doc,'The research basis is path reasoning over knowledge bases. PRA uses path-constrained random walks and learned weights [3]; MINERVA learns a policy to walk a knowledge graph for query answering [4]. CricketKG uses their path-oriented framing for explanation but implements neither learned ranking nor reinforcement learning. SPARQL 1.1 sequence and inverse path constructs supply an independent endpoint oracle for fixed patterns [5].')
    table(doc,['Example','Hops','Returned paths','Unique answers','Oracle P/R','Reasoner time'],[
        (m['id'],m['hops'],m['complete_paths'],m['unique_answers'],f"{m['precision']}/{m['recall']}",f"{float(m['engine_search_seconds']):.6f}s") for m in metrics
    ],[.62,.42,1.15,1.05,1.0,1.0],7.5)
    p(doc,'All five examples achieved endpoint precision and recall of 1.00 against the SPARQL oracle and did not hit the configured cap. Times measure traversal only and exclude RDF parsing and oracle execution. A separate validator checked all 3,008 returned paths: every traversed triple exists in its source match graph, all match IDs occur in the Cricsheet archive, and all delivery URIs resolve in their source JSON.')
    figure(doc,ROOT/'Report'/'multihop_evaluation.png',6.15,'Figure 6. Evaluated reasoning requests by hop depth, returned simple paths, and unique endpoint answers.')
    p(doc,'Limits: the natural-language planner is a deterministic label matcher and intent map rather than a general parser; aliases and unfamiliar phrasing can fail. Search is bounded by predicates and hop limits. The runner searches within each match chunk and does not create cross-match joins between arbitrary facts. These bounds prevent interpreting absence from this component as proof that a relation does not exist.')

    heading(doc,'6. Explainability Case Studies')
    cases={c['id']:c for c in ev['cases']}
    for cid,title in [('MH-01','Karachi Kings venues'),('MH-03','Winners at Dubai International Cricket Stadium'),('MH-05','Dismissal venue for Babar Azam')]:
        case=cases[cid]; heading(doc,f"{cid}  {title}",2)
        p(doc,f"Question: {case['question']}")
        p(doc,f"Start: {case['start_entity']}  |  Path length in evaluated request: {case['hop_count']} hops  |  Unique graph answers: {case['answer_count']}  |  Verified paths: {case['evaluation']['all_paths_valid']}")
        p(doc,'Answer entities from the graph: '+ '; '.join(case['answer_entities'])+'.')
        if cid=='MH-05':
            exact=case['event_specific_evidence']; path=exact['path']
            p(doc,f"Event-specific source example: match {exact['event_match_id']}; Babar Azam was dismissed by {exact['dismissed_by']['label']} at the venue {path['end']['label']}. The path follows the delivery attached directly to the dismissal event.")
            for edge in path['edges']:
                src=edge['source'].split('#')[-1]; pred=edge['predicate'].split('#')[-1]; dst=edge['target'].split('#')[-1]
                p(doc,f"{src} --{pred} ({edge['direction']})--> {dst}")
            p(doc,'Source delivery URI: '+', '.join(u.split('#')[-1] for u in path['delivery_uris'])+'.')
        else:
            proof=case['one_verified_path_per_answer'][0]
            p(doc,'Representative verified route:')
            for edge in proof['edges']:
                p(doc,f"{edge['source'].split('#')[-1]} --{edge['predicate'].split('#')[-1]} ({edge['direction']})--> {edge['target'].split('#')[-1]}")
            p(doc,'Source match ID: '+', '.join(proof['source_match_ids'])+'.')
        p(doc,'Knowledge label: every edge is explicit; the end-to-end relation is derived by path traversal. No inference or prediction is asserted in this case.')
    p(doc,'The live gpt-4o-mini answer set is preserved in the evaluation JSON and CSV. Three examples are summarized in Section 8; their underlying answer and evidence records are retained in full for inspection.')

    heading(doc,'7. KG-Grounded Assistant')
    figure(doc,arch,6.4,'Figure 7. Runtime architecture: retrieval and evidence construction occur before answer generation.')
    p(doc,'The Streamlit interface accepts a natural-language question, displays the retrieval route and evidence cards, and shows a grounded answer when a provider key is usable. Retrieval chooses either bounded traversal in matching match chunks or a materialized SPARQL result row tied to its `.rq` query and CSV provenance. The application records evidence as explicit paths or query-result records; it does not describe a derived path as one stored RDF triple. This retrieval-then-generation sequence follows the general design of retrieval-augmented language modeling [6], adapted here to structured RDF facts and explicit provenance rather than retrieved text passages.')
    p(doc,'The context builder serializes the original question, route, evidence IDs, path records, query/result provenance, and a truncation flag, subject to a character cap. The model instructions require answers to use supplied evidence and cite its IDs. Citation validation checks returned IDs against the IDs actually included in the context. This is a practical guardrail, not a formal guarantee that every statement is entailed.')
    p(doc,'A live browser check on 28 November 2026 submitted “What will Babar Azam score in the next PSL final?” The app returned zero evidence and displayed the no-answer notice. The answer generator’s unit test verifies the model client is not called when the evidence list is empty.')
    heading(doc,'Retrieval limitations',2)
    p(doc,'Natural-language routing is intentionally narrow and deterministic. The router covers mapped CQ patterns, and entity matching prioritizes players, teams, and venues. It does not support arbitrary cricket language, robust aliases, or every aggregation intent. Some path outputs are capped for context size. The UI displays truncation where applicable; answers drawn from a capped subset may not be complete. These limits should be stated in a demonstration.')

    heading(doc,'8. LLM-Only Versus KG-Grounded Evaluation')
    p(doc,'The paired runner used the same model, temperature (0.0), and output limit (700 tokens) for each question-only and question-plus-evidence call. It saved the complete raw answer, evidence IDs, retrieval route, expected answer rows, run timestamp, and citation validation result. The evaluation applies a fixed answer-key rubric to the stored query results and checks citations against the evidence IDs supplied to the model.')
    status=doc.add_table(rows=1,cols=1); c=status.cell(0,0); shade(c,'EEEEEE'); set_cell_margins(c,160,170,160,170); c.text=''
    set_font(c.paragraphs[0].add_run('PAIRED RUN COMPLETED  |  gpt-4o-mini  |  29 NOVEMBER 2026'),size=10,bold=True,color='333333')
    table(doc,['Measure','Observed result','Interpretation'],[
        ('Question-only factual correctness','0 / 10','No baseline response answered the corpus-specific question from its stored results.'),
        ('KG-grounded factual correctness','10 / 10','Each answer stated corpus-specific facts matching its query answer key.'),
        ('Grounded citations valid','9 / 10','CQ7 used E0001-E0003 instead of the supplied evidence IDs.'),
        ('Valid cited rows / answer-key rows','72 / 619 (11.6%)','Coverage is partial; CQ9’s source export is capped at 500 rows.'),
        ('Unsupported-claim review flags','Baseline 10 / 10; grounded 0 / 10','No unsupported dataset values were identified in grounded outputs. The CQ7 citation mismatch is tracked separately.'),
    ],[1.75,1.35,3.2],8)
    p(doc,'The rubric counts an accurate returned subset as factually correct and measures omitted answer rows separately. CQ3-CQ5, CQ8, and CQ9 contain accurate but partial results; CQ9’s source export is capped at 500 rows. The 10/10 grounded score therefore measures agreement of stated values, not exhaustive answer coverage. This is a fixed ten-question project evaluation, not a general benchmark or a claim about model performance. Full raw outputs and the per-question answer-key comparison are in `reasoning/evaluation/grounded_llm_comparison.json`, `grounded_llm_comparison_reviewed.json`, and `grounded_llm_comparison_review.md`.')
    figure(doc,ROOT/'Report'/'evaluation_results.png',6.2,'Figure 8. Paired evaluation measures on the ten fixed questions. Answer-row coverage uses 619 answer-key rows as its denominator.')
    heading(doc,'Observed grounded answer examples',2)
    llm_by_id={row['cq_id']:row for row in llm_review}
    for cq_id,label in [('CQ1','Venue counts'),('CQ6','Rule-inferred specialists'),('CQ9','Event-level dismissal records')]:
        record=llm_by_id[cq_id]
        p(doc,f"{cq_id} — {label}")
        answer_lines=[line.strip().replace('**','') for line in record['grounded_answer'].splitlines() if line.strip()]
        cited_positions=[i for i,line in enumerate(answer_lines) if '[' in line]
        stop=cited_positions[1] if len(cited_positions)>1 else (cited_positions[0] if cited_positions else min(3,len(answer_lines)-1))
        for excerpt in answer_lines[:stop+1]: p(doc,excerpt)
        p(doc,f"Answer-key comparison: {record['review_notes']} Citation check: {'passed' if record['grounded_citations_valid'] else 'failed'}.")
    heading(doc,'Provider configuration',2)
    p(doc,'OpenAI was configured locally with `LLM_PROVIDER=openai` and `LLM_MODEL=gpt-4o-mini` [7], [8]. The key remains in the ignored local `.env` file and is not stored in the repository or evaluation artifacts. Gemini remains a supported alternative provider. The comparison runner checkpoints completed pairs and records real provider responses; it does not substitute mock outputs. Streamlit’s documented secrets-management guidance informs the local credential setup [9].')

    heading(doc,'9. Reproducibility and Validation')
    p(doc,'From the project root, install the declared requirements and run the following commands. Rebuilding the graph creates ignored chunk files and the query-time entity index. Live API calls remain optional for retrieval/app operation but required for M4 model comparison.')
    for command in [
        'python -m pip install -r requirements.txt',
        'python Dataset/convert_cricsheet_to_rdf.py',
        'python Inference/materialize_inferences.py',
        'python Queries/run_queries.py',
        'python scripts/validate_iteration1.py',
        'python scripts/build_entity_index.py',
        'python -m unittest discover -s tests -v',
        'python -m reasoning.evaluation.run_multihop_examples',
        'python scripts/validate_multihop_outputs.py',
        'python -m streamlit run application/app.py',
    ]:
        para=doc.add_paragraph(); para.paragraph_format.left_indent=Inches(.2); para.paragraph_format.space_after=Pt(2)
        set_font(para.add_run(command),name='Consolas',size=8.5,color='213D50')
    p(doc,'The full Iteration 1 validator passed archive CRC and hash checks, source record counts, ontology parsing, chunk integrity, inference isomorphism, and exact output equivalence for all fourteen query CSVs. The reasoner path validator passed all 3,008 saved paths. Twelve unit tests passed after Gemini provider support was added.')

    heading(doc,'10. GitHub History and Team Record')
    p(doc,'Repository: https://github.com/arbazk07/CricketKG-Knowledge-Grounded-Cricket-Assistant, default branch `master`, repository owner `arbazk07`. The final clean-checkout validation covered revision `1fdfa86`; the original Iteration 1 snapshot is preserved at tag `iteration-1-submission` and initial commit `3c25eb46fdabf901ce882ec940f79bee7ff8e20d`. The milestone table summarizes the committed project history without assigning shared project work to individuals.')
    table(doc,['Milestone commit','Work recorded'],[
        ('3c25eb4','Preserved Iteration 1 submission; tag created'),
        ('b39debe','Baseline documentation'),
        ('3833f96','Memory-bounded conversion, inference, and query execution'),
        ('6e64827','Explainable multi-hop graph reasoning'),
        ('2f289bd','KG-grounded assistant and evidence UI'),
        ('ec2dc78','Paired CQ evaluation setup'),
        ('c33db89','Verified reasoning case studies'),
        ('cc39f21','Gemini free-tier provider support'),
        ('c455cc6','Clean handling of Gemini project-access failures'),
        ('3b547db','Paired LLM comparison and technical report'),
        ('f70253b','Evaluation answer-key provenance'),
        ('5480dee','Clean-clone validation recorded'),
        ('1fdfa86','Final report, evaluation charts, README, and reproducibility updates'),
    ],[1.15,5.3],8.2)
    heading(doc,'Team roster and repository access',2)
    table(doc,['Team member','Student ID','GitHub account'],[
        ('Muhammad Taha Ehtisham','24P-0008','TahaEhtisham'),
        ('Arbaz Khan','24P-0047','arbazk07'),
        ('Muhammad Izen Ali','21I-0320','izenWarraich'),
    ],[2.2,1.2,2.8],8.5)
    p(doc,'The repository owner `arbazk07` has administrator access. GitHub’s repository API reports write-access invitations issued on 29 November 2026 for teammate accounts `TahaEhtisham` and `izenWarraich` and the course instructor account `mehreenjavaid75-collab`. The repository history records project work as milestone commits, which are summarized above.')

    heading(doc,'11. Scope and Technical Limitations')
    p(doc,'CricketKG analyzes only the bundled Cricsheet PSL archive and its 357 included matches. The reasoning engine returns paths over explicit graph edges; the project inference layer adds only results supported by the two published threshold rules. The language router covers mapped question patterns and entity labels, so unsupported phrasing can fail to resolve. Retrieval may cap returned rows to fit the model context, and capped answers can omit valid records. The grounded evaluation measures a fixed ten-question set; it does not estimate performance on unseen questions or other cricket datasets.')
    p(doc,'The assistant abstains when retrieval supplies no evidence. When evidence exists, citation-ID validation confirms that cited IDs were present in the supplied context; it does not prove every generated sentence is entailed. These constraints define the current operating scope and guide interpretation of its outputs.')

    heading(doc,'12. Conclusion')
    p(doc,'CricketKG provides a reproducible path from licensed PSL ball-by-ball data to an ontology-backed graph, validated SPARQL results, explainable rule inference, and evidence-linked question answering. Its strongest measured results are exact regression equivalence for the fourteen competency-query exports, full path validity across 3,008 saved traversal results, and correct stated values in all ten grounded answers in the paired fixed-set comparison. The separate citation and answer-row measures show where an answer can state correct facts while citing incorrectly or omitting lower-ranked rows. Together, these artifacts make the system’s answers inspectable and its limits measurable.')

    heading(doc,'References')
    refs=[
        '[1] Cricsheet, “Pakistan Super League match data and downloads,” https://cricsheet.org/matches/ and https://cricsheet.org/downloads/. Source archive and ODC-By license are bundled in Dataset/source/psl_json.zip.',
        '[2] CricketKG project, “Iteration 1 technical baseline” and “Iteration 1 regression results,” repository documentation, 2026.',
        '[3] N. Lao and W. W. Cohen, “Relational retrieval using a combination of path-constrained random walks,” Machine Learning, vol. 81, pp. 53-67, 2010. doi:10.1007/s10994-010-5205-8.',
        '[4] R. Das, S. Dhuliawala, M. Zaheer, and A. McCallum, “Go for a Walk and Arrive at the Answer: Reasoning Over Paths in Knowledge Bases using Reinforcement Learning,” ICLR, 2018. https://arxiv.org/abs/1711.05851.',
        '[5] W3C, “SPARQL 1.1 Query Language,” W3C Recommendation, 2013. https://www.w3.org/TR/sparql11-query/.',
        '[6] P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,” Advances in Neural Information Processing Systems 33, 2020. https://papers.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html.',
        '[7] OpenAI, “API Platform Documentation: Developer quickstart and Responses API.” https://platform.openai.com/overview.',
        '[8] OpenAI, “GPT-4o mini model.” https://platform.openai.com/docs/models/gpt-4o-mini.',
        '[9] Streamlit, “Secrets management.” https://docs.streamlit.io/develop/concepts/connections/secrets-management.',
    ]
    for ref in refs:
        para=doc.add_paragraph(); para.paragraph_format.left_indent=Inches(.18); para.paragraph_format.first_line_indent=Inches(-.18); para.paragraph_format.space_after=Pt(4); set_font(para.add_run(ref),size=8.7)
    heading(doc,'Appendix A  Demonstration Run Sheet')
    p(doc,'The repository includes a four-minute demonstration sequence in `Report/demonstration_script.md`. It covers the dataset, a GraphDB query example, multi-hop provenance, one rule-based inference result, evidence-backed application behavior, and the paired model comparison.')

    doc.save(OUT)
    print(f'Wrote {OUT}')

if __name__=='__main__': main()
