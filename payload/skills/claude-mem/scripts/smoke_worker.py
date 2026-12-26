import subprocess,os,tempfile,socket,time,urllib.request,json,pathlib
npm=(pathlib.Path.home()/'.cache/independent-skills/claude-mem/npm/node_modules'); bun=npm/'@oven/bun-linux-x64/bin/bun'; worker=npm/'claude-mem/plugin/scripts/worker-service.cjs'
with tempfile.TemporaryDirectory(prefix='claude-mem-isolated-') as temp:
 s=socket.socket();s.bind(('127.0.0.1',0)); port=s.getsockname()[1];s.close()
 env=dict(os.environ,CLAUDE_MEM_DATA_DIR=temp,CLAUDE_MEM_WORKER_PORT=str(port),CLAUDE_MEM_WORKER_HOST='127.0.0.1',CLAUDE_MEM_CHROMA_ENABLED='false',CLAUDE_MEM_TELEMETRY='0',DO_NOT_TRACK='1',CLAUDE_MEM_PROVIDER='host',PATH=str(bun.parent)+os.pathsep+os.environ['PATH'])
 log=open(pathlib.Path(temp)/'test.log','w+')
 proc=subprocess.Popen([str(bun),str(worker),'--daemon'],env=env,stdout=log,stderr=log)
 result={'port':port,'health':None}
 try:
  for i in range(40):
   if proc.poll() is not None: break
   try:
    with urllib.request.urlopen(f'http://127.0.0.1:{port}/api/health',timeout=1) as resp:
     result['health']=json.load(resp);break
   except Exception: time.sleep(.5)
  result['worker_exit']=proc.poll()
  log.flush();log.seek(0); result['log_tail']=log.read()[-3500:]
  result['database_created']=any(pathlib.Path(temp).glob('*.db'))
  print(json.dumps(result,indent=2))
  assert result['health'] and result['health']['status']=='ok'
  assert result['database_created']
 finally:
  proc.terminate()
  try:proc.wait(timeout=10)
  except subprocess.TimeoutExpired:proc.kill();proc.wait()
