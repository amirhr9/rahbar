#!/usr/bin/env python3
"""Independent pinned upstream resource and runtime launcher."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,tarfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
META=json.loads((ROOT/'references/upstream.json').read_text(encoding='utf-8'))
NAME=META['adapter_name']; CACHE=pathlib.Path.home()/'.cache/independent-skills'/NAME

def source():
    archive=ROOT/'assets/upstream.tgz'
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=META['bundle_sha256']: raise SystemExit('Bundle integrity failure')
    dest=CACHE/'source'/(META['commit']+'-'+META['bundle_sha256'][:12])
    if not (dest/'.restored').exists():
        dest.mkdir(parents=True,exist_ok=True)
        with tarfile.open(archive) as tf: tf.extractall(dest,filter='data')
        (dest/'.restored').write_text(META['bundle_sha256'], encoding='utf-8')
    return dest

def runtime():
    if NAME in ('headroom','graphify'):
        env=CACHE/'venv'
        py=env/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
        executable=env/('Scripts' if os.name=='nt' else 'bin')/(NAME+('.exe' if os.name=='nt' else ''))
        if not executable.exists():
            uv=shutil.which('uv')
            lock=ROOT/'references/runtime-requirements.txt'
            reqs=['-r',str(lock)] if lock.exists() else [META['python_requirement'],*META.get('additional_python_requirements',[])]
            if uv:
                subprocess.run([uv,'venv',str(env)],check=True)
                subprocess.run([uv,'pip','install','--python',str(py),*reqs],check=True)
            else:
                subprocess.run([sys.executable,'-m','venv',str(env)],check=True)
                subprocess.run([str(py),'-m','pip','install',*reqs],check=True)
        return executable
    if NAME=='claude-mem':
        dest=CACHE/'npm'; exe=dest/('node_modules/.bin/claude-mem.cmd' if os.name=='nt' else 'node_modules/.bin/claude-mem')
        if not exe.exists():
            dest.mkdir(parents=True,exist_ok=True)
            for f in ('package.json','package-lock.json'):
                shutil.copyfile(ROOT/'references'/f,dest/f)
            npm_exe=shutil.which('npm') or 'npm'; subprocess.run([npm_exe,'ci','--prefix',str(dest),'--ignore-scripts','--no-audit','--no-fund'],check=True)
        return exe
    raise SystemExit('This is an instruction/script collection, not a standalone daemon')

p=argparse.ArgumentParser(); p.add_argument('action',choices=['source','list','read','doctor','run','document-text','import-semantics','offline-html','mcp-call']); p.add_argument('args',nargs=argparse.REMAINDER); a=p.parse_args(); src=source()
if a.action=='source': print(src)
elif a.action=='list':
    print('\n'.join(str(x.relative_to(src)) for x in sorted(src.rglob('SKILL.md'))))
elif a.action=='read':
    if len(a.args)!=1: p.error('read requires one relative source path')
    target=(src/a.args[0]).resolve()
    if not target.is_relative_to(src.resolve()) or not target.is_file(): raise SystemExit('Invalid source path')
    print(target.read_text(encoding='utf-8'))
elif a.action=='doctor':
    result={'name':NAME,'commit':META['commit'],'source_ready':(src/META['entry']).is_file(),'automatic_activation':False}
    if NAME in ('headroom','graphify','claude-mem'): result['executable']=str(runtime()); result['executable_ready']=runtime().exists()
    print(json.dumps(result,indent=2)); raise SystemExit(0 if result['source_ready'] else 1)
elif a.action in {'document-text','import-semantics','offline-html','mcp-call'}:
    runtime()
    py=CACHE/('venv/Scripts/python.exe' if os.name=='nt' else 'venv/bin/python')
    raise SystemExit(subprocess.call([str(py),str(ROOT/'scripts/graph_operations.py'),a.action,*a.args])) if os.name=='nt' else os.execv(str(py),[str(py),str(ROOT/'scripts/graph_operations.py'),a.action,*a.args])
elif a.action=='run':
    args=a.args[1:] if a.args[:1]==['--'] else a.args
    if NAME=='graphify':
        allowed={'--help','--version','extract','query','path','explain','affected','god-nodes','diagnose','cluster-only','export'}
        if not args or args[0] not in allowed: raise SystemExit('This adapter permits supported local graph operations only')
        if args[0]=='extract' and not {'--code-only','--no-cluster'}.issubset(args): raise SystemExit('Use --code-only --no-cluster for extraction; model calls are outside this adapter')
        if args[0]=='cluster-only' and '--no-label' not in args: raise SystemExit('Use --no-label for local clustering')
        if args[0]=='export' and (len(args)<2 or args[1] not in {'html','svg','graphml','callflow-html'}): raise SystemExit('Supported local exports: html, svg, graphml, callflow-html')
        if any(x.split('=')[0] in {'--dedup-llm','--google-workspace','--backend','--model'} for x in args): raise SystemExit('External model/provider selection is not part of the local workflow')
        if '--push' in args: raise SystemExit('Remote database pushes are outside this adapter')
    os.environ.setdefault('GRAPHIFY_QUERY_LOG_DISABLE','1')
    os.environ.setdefault('GRAPHIFY_NO_AUTO_REFRESH','1')
    raise SystemExit(subprocess.call([str(runtime()),*args])) if os.name=='nt' else os.execv(str(runtime()),[str(runtime()),*args])
