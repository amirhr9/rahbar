#!/usr/bin/env python3
"""Local graph features: document text, evidence-checked semantic import and MCP."""
import argparse,asyncio,hashlib,json,os,pathlib,re,subprocess,tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
VENV=pathlib.Path.home()/'.cache/independent-skills/graphify/venv'

def text(path):
    p=pathlib.Path(path).resolve()
    if not p.is_file(): raise ValueError('Document does not exist')
    if p.suffix.lower() in {'.txt','.md','.rst'}: return p.read_text(encoding='utf-8')
    if p.suffix.lower()=='.pdf':
        from pypdf import PdfReader
        return '\n'.join(page.extract_text() or '' for page in PdfReader(p).pages)
    if p.suffix.lower()=='.docx':
        from docx import Document
        d=Document(p); return '\n'.join([x.text for x in d.paragraphs]+[' | '.join(c.text for c in row.cells) for t in d.tables for row in t.rows])
    if p.suffix.lower()=='.xlsx':
        from openpyxl import load_workbook
        book=load_workbook(p,read_only=True,data_only=False)
        try:return '\n'.join(sheet.title+' | '+' | '.join(str(v) for v in row if v is not None) for sheet in book for row in sheet.iter_rows(values_only=True))
        finally:book.close()
    raise ValueError('Supported: txt, md, rst, text-based pdf, docx, xlsx')

def import_semantics(payload_path,graph_path):
    payload=json.loads(pathlib.Path(payload_path).read_text(encoding='utf-8')); document=pathlib.Path(payload['document']).resolve(); content=text(document)
    target=pathlib.Path(graph_path).resolve()
    graph=json.loads(target.read_text(encoding='utf-8')) if target.is_file() else {'nodes':[],'edges':[],'directed':True}
    nodes=payload.get('nodes',[]); edges=payload.get('edges',[])
    if not isinstance(nodes,list) or not isinstance(edges,list):raise ValueError('nodes and edges must be lists')
    known={n['id'] for n in graph['nodes']}; imported=[]
    for item in nodes:
        n=dict(item)
        if not all(isinstance(n.get(k),str) and n[k].strip() for k in ('id','label','evidence')):raise ValueError('Each node requires id, label and exact source evidence')
        if n['evidence'] not in content:raise ValueError('Node evidence absent from document')
        if n['id'] in known:raise ValueError('Duplicate node ID; existing graph nodes are preserved')
        n.update(source_file=str(document),file_type='document',_origin='semantic',confidence='INFERRED')
        known.add(n['id']); imported.append(n)
    checked=[]
    for item in edges:
        e=dict(item)
        if not all(isinstance(e.get(k),str) and e[k].strip() for k in ('source','target','relation','evidence')):raise ValueError('Each edge requires endpoints, relation and exact source evidence')
        if e['source'] not in known or e['target'] not in known:raise ValueError('Unknown edge endpoint')
        if e['evidence'] not in content:raise ValueError('Edge evidence absent from document')
        e.update(source_file=str(document),_origin='semantic',confidence='INFERRED',weight=1.0);checked.append(e)
    graph['nodes'].extend(imported);graph['edges'].extend(checked)
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',dir=target.parent,suffix='.tmp',delete=False) as f:
        json.dump(graph,f,ensure_ascii=False,indent=2);name=f.name
    os.replace(name,target)
    return {'graph':str(target),'document':str(document),'nodes_added':len(imported),'edges_added':len(checked),'document_sha256':hashlib.sha256(document.read_bytes()).hexdigest()}

def offline_html(path):
    p=pathlib.Path(path).resolve();html=p.read_text(encoding='utf-8');asset=ROOT/'assets/vis-network-9.1.6.min.js'
    manifest=json.loads((ROOT/'references/visual-runtime.json').read_text(encoding='utf-8'))
    data=asset.read_bytes()
    if hashlib.sha256(data).hexdigest()!=manifest['sha256']:raise ValueError('Visual dependency integrity failure')
    pattern=r'<script\s+src="https://unpkg.com/vis-network@9\.1\.6/standalone/umd/vis-network\.min\.js"[^>]*></script>'
    html,count=re.subn(pattern,lambda _: '<script>'+data.decode().replace('</script','<\\/script')+'</script>',html,count=1,flags=re.S)
    if count!=1:raise ValueError('Expected pinned visualization dependency not found')
    p.write_text(html, encoding='utf-8');return {'html':str(p),'self_contained_visual_runtime':True}

async def mcp_call(graph,tool,arguments):
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
    allowed={'query_graph','get_node','get_neighbors','get_community','god_nodes','graph_stats','shortest_path'}
    if tool not in allowed and tool!='list':raise ValueError('Only local graph read tools are exposed')
    if 'project_path' in arguments:raise ValueError('Graph selection must use --graph')
    graph=str(pathlib.Path(graph).resolve())
    if not pathlib.Path(graph).is_file():raise ValueError('Graph file does not exist')
    env=dict(os.environ,GRAPHIFY_NO_AUTO_REFRESH='1',GRAPHIFY_QUERY_LOG_DISABLE='1',DO_NOT_TRACK='1')
    params=StdioServerParameters(command=str(VENV/'bin/graphify-mcp'),args=['--graph',graph,'--transport','stdio'],env=env)
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            listing=await session.list_tools()
            if tool=='list':return {'tools':[t.name for t in listing.tools if t.name in allowed],'transport':'stdio'}
            result=await session.call_tool(tool,arguments)
            if getattr(result,"is_error",getattr(result,"isError",False)):raise ValueError(result.model_dump_json(by_alias=True))
            return json.loads(result.model_dump_json(by_alias=True))

def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='action',required=True)
    d=sub.add_parser('document-text');d.add_argument('document')
    d=sub.add_parser('import-semantics');d.add_argument('payload');d.add_argument('--graph',required=True)
    d=sub.add_parser('offline-html');d.add_argument('html')
    d=sub.add_parser('mcp-call');d.add_argument('--graph',required=True);d.add_argument('--tool',default='list');d.add_argument('--arguments',default='{}')
    a=p.parse_args()
    if a.action=='document-text':result={'document':str(pathlib.Path(a.document).resolve()),'text':text(a.document)}
    elif a.action=='import-semantics':result=import_semantics(a.payload,a.graph)
    elif a.action=='offline-html':result=offline_html(a.html)
    else:result=asyncio.run(asyncio.wait_for(mcp_call(a.graph,a.tool,json.loads(a.arguments)),timeout=30))
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
