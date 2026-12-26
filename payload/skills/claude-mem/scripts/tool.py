#!/usr/bin/env python3
"""Independent pinned upstream resource and runtime launcher."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,tarfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
META=json.loads((ROOT/'references/upstream.json').read_text(encoding='utf-8'))
NAME=META['adapter_name']; CACHE=pathlib.Path.home()/'.cache/independent-skills'/NAME

def source():
    archive=ROOT/'assets/upstream.tgz'
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=META['bundle_sha256']: raise SystemExit('Bundle integrity failure')
    dest=CACHE/'source'/META['commit']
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

p=argparse.ArgumentParser(); p.add_argument('action',choices=['source','list','read','doctor','run','worker']); p.add_argument('args',nargs=argparse.REMAINDER); a=p.parse_args(); src=source()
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
    if NAME=='claude-mem': result['bun_ready']=(CACHE/'npm/node_modules/@oven/bun-linux-x64/bin/bun').is_file()
    print(json.dumps(result,indent=2)); raise SystemExit(0 if result['source_ready'] else 1)
elif a.action=='worker':
    if NAME!='claude-mem': raise SystemExit('worker is only supported by Claude-Mem')
    runtime()
    bun=CACHE/'npm/node_modules/@oven/bun-linux-x64/bin/bun'
    if not bun.exists(): raise SystemExit('Restore Bun with npm ci using the pinned runtime lock')
    worker=CACHE/'npm/node_modules/claude-mem/plugin/scripts/worker-service.cjs'
    os.environ.setdefault('CLAUDE_MEM_DATA_DIR',str(CACHE/'data'))
    os.environ.setdefault('DO_NOT_TRACK','1')
    os.environ.setdefault('CLAUDE_MEM_CHROMA_ENABLED','false')
    os.environ['PATH']=str(bun.parent)+os.pathsep+os.environ.get('PATH','')
    args=a.args[1:] if a.args[:1]==['--'] else a.args
    if not args: raise SystemExit('Specify status, start, stop or --daemon explicitly')
    os.execv(str(bun),[str(bun),str(worker),*args])
elif a.action=='run':
    args=a.args[1:] if a.args[:1]==['--'] else a.args
    raise SystemExit(subprocess.call([str(runtime()),*args])) if os.name=='nt' else os.execv(str(runtime()),[str(runtime()),*args])
