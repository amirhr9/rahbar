#!/usr/bin/env python3
import json,pathlib,subprocess,tempfile
launcher=pathlib.Path(__file__).with_name('tool.py')
with tempfile.TemporaryDirectory(prefix='graphify-smoke-') as directory:
    root=pathlib.Path(directory)
    (root/'app.py').write_text('def double(value):\n    return value * 2\n\ndef run():\n    return double(3)\n')
    subprocess.run(['python3',str(launcher),'run','--','extract',str(root),'--code-only','--no-cluster','--max-workers','1'],check=True)
    graph=json.loads((root/'graphify-out/graph.json').read_text(encoding='utf-8'))
    assert any(e['relation']=='calls' and e['source']=='app_run' and e['target']=='app_double' for e in graph['edges'])
    print(json.dumps({'nodes':len(graph['nodes']),'edges':len(graph['edges']),'run_calls_double':True}))
