#!/usr/bin/env python3
import json,pathlib,subprocess,tempfile,sys
from graph_operations import text
LAUNCH=pathlib.Path(__file__).with_name('tool.py')
def call(*args):
    result=subprocess.run(['python3',str(LAUNCH),*args],capture_output=True,text=True,timeout=40)
    if result.returncode:raise AssertionError(result.stderr)
    return result.stdout
with tempfile.TemporaryDirectory(prefix='graphify-extended-') as tmp:
    root=pathlib.Path(tmp);(root/'app.py').write_text('def double(value):\n    return value * 2\n\ndef run():\n    return double(3)\n')
    doc=root/'contract.md';doc.write_text('Processing contract: run invokes double.\nسیاست پردازش مستند است.\n', encoding='utf-8')
    call('run','--','extract',str(root),'--code-only','--no-cluster','--max-workers','1')
    graph=root/'graphify-out/graph.json'
    payload={'document':str(doc),'nodes':[{'id':'doc:contract','label':'Processing contract','evidence':'Processing contract: run invokes double.'}],'edges':[{'source':'doc:contract','target':'app_run','relation':'documents','evidence':'Processing contract: run invokes double.'}]}
    p=root/'semantic.json';p.write_text(json.dumps(payload));call('import-semantics',str(p),'--graph',str(graph))
    state=json.loads(graph.read_text(encoding='utf-8'));assert len(state['nodes'])==4 and len(state['edges'])==4
    assert state['nodes'][-1]['confidence']=='INFERRED' and state['nodes'][-1]['source_file']==str(doc)
    before=graph.read_bytes();payload['nodes'][0]['id']='doc:bad';payload['nodes'][0]['evidence']='ABSENT CLAIM';p.write_text(json.dumps(payload))
    negative=subprocess.run(['python3',str(LAUNCH),'import-semantics',str(p),'--graph',str(graph)],capture_output=True)
    assert negative.returncode and graph.read_bytes()==before
    call('run','--','cluster-only',str(root),'--no-label');html=graph.parent/'graph.html';assert html.exists() and (graph.parent/'GRAPH_REPORT.md').exists()
    call('offline-html',str(html));assert '<script src="https://unpkg.com/vis-network' not in html.read_text(encoding='utf-8') and 'vis-network' in html.read_text(encoding='utf-8')
    listed=json.loads(call('mcp-call','--graph',str(graph),'--tool','list'));assert len(listed['tools'])==7
    retrieved=json.loads(call('mcp-call','--graph',str(graph),'--tool','get_node','--arguments','{"label":"Processing contract"}'))
    assert any('Processing contract' in c.get('text','') for c in retrieved['content'])
    from docx import Document
    d=Document();d.add_paragraph('Office contract: preserve the result.');d.save(root/'contract.docx');assert 'preserve the result' in text(root/'contract.docx')
    from openpyxl import Workbook
    b=Workbook();b.active.append(['Contract','Preserve result']);b.save(root/'contract.xlsx');assert 'Preserve result' in text(root/'contract.xlsx')
    from pypdf import PdfWriter
    from pypdf.generic import DictionaryObject,NameObject,DecodedStreamObject
    w=PdfWriter();page=w.add_blank_page(width=400,height=400)
    font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
    page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):w._add_object(font)})})
    stream=DecodedStreamObject();stream.set_data(b'BT /F1 12 Tf 40 300 Td (PDF contract preserves result.) Tj ET');page[NameObject('/Contents')]=w._add_object(stream)
    w.write(root/'contract.pdf');assert 'PDF contract preserves result.' in text(root/'contract.pdf')
    print(json.dumps({'code_and_document_graph':{'nodes':4,'edges':4},'clustering':'passed','offline_html':'passed','mcp_initialize_list_and_get_node':'passed','mcp_read_tools':7,'document_parsers':['Markdown/Persian','PDF','DOCX','XLSX'],'absent_evidence_rejected_without_graph_change':True}))
