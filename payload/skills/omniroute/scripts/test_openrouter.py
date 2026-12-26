import sys,json,pathlib,tempfile,socket,subprocess,urllib.request,urllib.error,time,os,signal,re
sys.dont_write_bytecode=True
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import gateway
cache=gateway.CACHE;env=gateway.environment();cli=gateway.prepare();provider_key=(cache/'openrouter-key').read_text(encoding='utf-8').strip();local_key=(cache/'api-key').read_text(encoding='utf-8').strip()
s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close();base=f'http://127.0.0.1:{port}'
log=tempfile.TemporaryFile(mode='w+')
p=subprocess.Popen([shutil.which('node') or 'node',str(cli),'serve','--port',str(port),'--no-open','--no-tray','--no-recovery'],env=env,stdout=log,stderr=log,start_new_session=(os.name=='posix'))
report={'provider':'openrouter','requested_model':'openrouter/openrouter/free','paid_fallback':False,'global_catalog_requested':False,'provider_credential_printed':False}
def req(path,data=None,headers=None,method=None):
 q=urllib.request.Request(base+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json',**(headers or {})},method=method)
 try:
  with urllib.request.urlopen(q,timeout=55) as r:return r.status,json.load(r),r.headers
 except urllib.error.HTTPError as e:
  try:v=json.load(e)
  except:v={'error':'non-json response'}
  return e.code,v,e.headers
try:
 for _ in range(80):
  try:
   if req('/api/health')[0]==200:break
  except Exception:pass
  if p.poll() is not None:raise RuntimeError('Runtime stopped')
  time.sleep(.3)
 st,b,h=req('/api/auth/login',{'password':env['INITIAL_PASSWORD']});report['login_status']=st
 if st!=200:raise RuntimeError('Local login failed')
 cookie='; '.join(v.split(';',1)[0] for v in h.get_all('Set-Cookie',[]));admin={'Cookie':cookie,'x-skip-model-sync':'true'}
 st,b,_=req('/api/providers?provider=openrouter',headers=admin)
 if st!=200:raise RuntimeError('Cannot inspect selected provider')
 connections=b.get('connections',[]);ours=next((c for c in connections if c.get('name')=='OmniRoute-Free-Test'),None)
 if ours:cid=ours['id'];report['existing_connection_reused']=True
 else:
  st,b,_=req('/api/providers',{'provider':'openrouter','apiKey':provider_key,'name':'OmniRoute-Free-Test','defaultModel':'openrouter/free','providerSpecificData':{'autoFetchModels':False}},headers=admin);report['create_connection_status']=st
  if st!=201 and st!=200:report['setup_error']=b;raise RuntimeError('Provider connection failed')
  cid=b.get('connection',b).get('id')
 if not cid:raise RuntimeError('Missing selected connection id')
 for _ in range(25):
  st,b,_=req('/api/providers?provider=openrouter',headers=admin);c=next((c for c in b.get('connections',[]) if c.get('id')==cid),{})
  if c.get('isActive'):break
  time.sleep(.4)
 report['selected_connection_active']=bool(c.get('isActive'));report['connection_test_status']=c.get('testStatus')
 st,b,response_headers=req('/v1/chat/completions',{'model':'openrouter/openrouter/free','messages':[{'role':'user','content':'Reply with exactly: OK'}],'max_tokens':64,'stream':False},headers={'Authorization':'Bearer '+local_key,'X-OmniRoute-No-Cache':'true','x-omniroute-no-memory':'true'})
 report['inference_status']=st;report['reported_response_cost_usd']=response_headers.get('X-OmniRoute-Response-Cost');report['routing_decision']=response_headers.get('X-OmniRoute-Decision')
 if st==200:
  report['response_model']=b.get('model');report['response_text']=b.get('choices',[{}])[0].get('message',{}).get('content');report['usage']=b.get('usage');report['real_response_verified']=bool(report.get('response_text'))
 else:report['inference_error']=b;report['real_response_verified']=False
except Exception as e:report['execution_error']=str(e)
finally:
 if p.poll() is None:
  os.killpg(p.pid,signal.SIGTERM)
  try:p.wait(timeout=8)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
 log.close();report['runtime_stopped']=True
 # Strip all credential occurrences from any error messages before output or evidence.
 clean=json.dumps(report,indent=2).replace(provider_key,'[redacted]').replace(local_key,'[redacted]').replace(env['INITIAL_PASSWORD'],'[redacted]')
 clean=re.sub(r'sk-or-v1-[A-Za-z0-9_-]+','[redacted]',clean)
 print(clean)
