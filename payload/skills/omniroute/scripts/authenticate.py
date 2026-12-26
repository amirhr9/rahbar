import argparse,json,os,pathlib,signal,socket,subprocess,tempfile,time,urllib.request,urllib.error
import sys
sys.dont_write_bytecode=True
import gateway
parser=argparse.ArgumentParser(description='Create/reuse a private local OmniRoute key and verify authentication.')
parser.add_argument('--test-free-model',action='store_true',help='Send the fixed public OK probe only to oc/big-pickle; never selects paid fallback.')
parser.add_argument('--allow-ip-check',action='store_true',help='Use only after the user authorizes the upstream public-IP GET probes to api64.ipify.org and api4.ipify.org.')
args=parser.parse_args()
if args.test_free_model and not args.allow_ip_check:parser.error('Model test paused: explicit authorization for the upstream public-IP check is required. Key setup alone does not need this flag.')
ns={'CACHE':gateway.CACHE,'environment':gateway.environment,'prepare':gateway.prepare}
cache=ns['CACHE'];env=ns['environment']();cli=ns['prepare']()
sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close();base=f'http://127.0.0.1:{port}'
report={'provider_credentials_supplied':False,'model_inference_performed':False}
log=tempfile.TemporaryFile(mode='w+')
p=subprocess.Popen([shutil.which('node') or 'node',str(cli),'serve','--port',str(port),'--no-open','--no-tray','--no-recovery'],env=env,stdout=log,stderr=log,start_new_session=(os.name=='posix'))
def req(path,data=None,headers=None):
 r=urllib.request.Request(base+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json',**(headers or {})})
 try:
  with urllib.request.urlopen(r,timeout=25) as response:return response.status,json.load(response),response.headers
 except urllib.error.HTTPError as e:
  try:body=json.load(e)
  except:body={'error':'non-json response'}
  return e.code,body,e.headers
try:
 for _ in range(80):
  try:
   if req('/api/health')[0]==200:break
  except Exception:pass
  if p.poll() is not None:raise RuntimeError('Runtime stopped before ready')
  time.sleep(.3)
 status,body,headers=req('/api/auth/login',{'password':env['INITIAL_PASSWORD']});report['login_status']=status
 if status!=200:report['login_error']=body;raise RuntimeError('Local login failed')
 cookies='; '.join(h.split(';',1)[0] for h in headers.get_all('Set-Cookie',[]))
 if not cookies:raise RuntimeError('No management cookie')
 keypath=cache/'api-key'
 if not keypath.exists():
  status,body,_=req('/api/keys',{'name':'work-project-access','noLog':True},{'Cookie':cookies});report['create_key_status']=status
  if status!=201 or not body.get('key'):report['key_error']=body;raise RuntimeError('Key creation failed')
  fd=os.open(keypath,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
  with os.fdopen(fd,'w') as f:f.write(body['key'])
  report['key_created']=True
 else:report['existing_key_reused']=True
 report['global_catalog_requested']=False
 if args.test_free_model:
  status,body,_=req('/v1/chat/completions',{'model':'oc/big-pickle','messages':[{'role':'user','content':'Reply with exactly: OK'}],'max_tokens':16,'stream':False},headers={'Authorization':'Bearer '+keypath.read_text(encoding='utf-8'),'X-OmniRoute-No-Cache':'true','x-omniroute-no-memory':'true'})
  report['inference_status']=status;report['inference_attempted']=True;report['model_inference_performed']=(status==200)
  if status==200:
   report['response_model']=body.get('model');report['response_text']=body.get('choices',[{}])[0].get('message',{}).get('content');report['usage']=body.get('usage')
  else:report['inference_error']=body
 report['credential_printed']=False;report['key_file_mode']=oct(keypath.stat().st_mode&0o777)
finally:
 if p.poll() is None:
  os.killpg(p.pid,signal.SIGTERM)
  try:p.wait(timeout=8)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
 log.close();report['runtime_stopped']=True
 print(json.dumps(report,indent=2))
