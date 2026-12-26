#!/usr/bin/env python3
"""Pinned independent OmniRoute runtime; never reconfigures the host model."""
import argparse,json,os,pathlib,re,secrets,shutil,signal,subprocess,urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
CACHE=pathlib.Path.home()/'.cache/independent-skills/omniroute'
VERSION='3.8.55'
def prepare():
    npm=CACHE/'npm';package=npm/'node_modules/omniroute';cli=package/'bin/omniroute.mjs'
    if not cli.exists():
        npm.mkdir(parents=True,exist_ok=True)
        for name in ('package.json','package-lock.json'):shutil.copyfile(ROOT/'references'/name,npm/name)
        subprocess.run([shutil.which('npm') or 'npm','ci','--prefix',str(npm),'--ignore-scripts','--no-audit','--no-fund'],check=True)
        subprocess.run([shutil.which('node') or 'node',str(package/'scripts/build/postinstall.mjs')],check=True)
    found=subprocess.check_output([shutil.which('node') or 'node',str(cli),'--version'],text=True).strip()
    if found!=VERSION:raise SystemExit('Runtime version mismatch')
    return cli

def environment():
    env={k:v for k,v in os.environ.items() if k in {'PATH','LANG','LC_ALL','TMPDIR','HTTP_PROXY','HTTPS_PROXY','NO_PROXY','http_proxy','https_proxy','no_proxy','NODE_USE_ENV_PROXY','NODE_EXTRA_CA_CERTS'}}
    if os.environ.get('CODEX_PROXY_CERT'):
        env.setdefault('NODE_EXTRA_CA_CERTS',os.environ['CODEX_PROXY_CERT'])
    data=CACHE/'data';data.mkdir(parents=True,exist_ok=True,mode=0o700)
    private=CACHE/'admin-password'
    if not private.exists():
        fd=os.open(private,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w') as f:f.write(secrets.token_urlsafe(32))
    jwt=CACHE/'jwt-secret'
    if not jwt.exists():
        fd=os.open(jwt,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w') as f:f.write(secrets.token_urlsafe(48))
    env.update(JWT_SECRET=jwt.read_text(encoding='utf-8'),DATA_DIR=str(data),OMNIROUTE_SERVER_HOST='127.0.0.1',NO_UPDATE_NOTIFIER='1',DO_NOT_TRACK='1',NEXT_TELEMETRY_DISABLED='1',INITIAL_PASSWORD=private.read_text(encoding='utf-8'),NODE_ENV='production',ARENA_ELO_SYNC_ENABLED='false',OPENROUTER_PROVIDER_STATS_ENABLED='false',PRICING_SYNC_ENABLED='false',MODELS_DEV_SYNC_ENABLED='false',FREE_PROXY_AUTO_SYNC_ENABLED='false',CONTEXT_WINDOW_RECONCILE_INTERVAL='0')
    return env
def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','doctor','serve','health']);p.add_argument('--port',type=int,default=20128);a=p.parse_args()
    if not 1<=a.port<=65535:p.error('Invalid port')
    if a.action=='health':
        with urllib.request.urlopen(f'http://127.0.0.1:{a.port}/api/health',timeout=5) as r:print(json.dumps(json.load(r),indent=2))
    else:
        cli=prepare()
        if a.action=='serve':
            process=subprocess.Popen([shutil.which('node') or 'node',str(cli),'serve','--port',str(a.port),'--no-open','--no-tray','--no-recovery'],env=environment(),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,start_new_session=(os.name=='posix'))
            def stop(*unused):raise KeyboardInterrupt
            signal.signal(signal.SIGTERM,stop)
            try:
                for line in process.stdout:
                    if re.search('password|secret|token|api.?key|authorization',line,re.I):print('[credential-related log omitted]',flush=True)
                    else:print(line,end='',flush=True)
                raise SystemExit(process.wait())
            except KeyboardInterrupt:
                pass
            finally:
                if process.poll() is None:
                    (os.killpg(process.pid,signal.SIGTERM) if os.name=='posix' else process.terminate())
                    try:process.wait(timeout=10)
                    except subprocess.TimeoutExpired:(os.killpg(process.pid,signal.SIGKILL) if os.name=='posix' else process.kill());process.wait()
        else:print(json.dumps({'version':VERSION,'runtime_ready':True,'cli':str(cli),'host_model_reconfigured':False,'automatic_start':False},indent=2))

if __name__=='__main__':main()
