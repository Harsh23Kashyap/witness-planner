from pathlib import Path
import json,hashlib,subprocess,sys,time,datetime,platform
R=Path(__file__).resolve().parent
for name,sha in json.loads((R/'FREEZE.json').read_text())['files'].items():assert hashlib.sha256((R/name).read_bytes()).hexdigest()==sha,name
pin=json.loads((R/'SOURCE_PIN.json').read_text())
for name,sha in pin['files'].items():assert hashlib.sha256((R/'upstream-source'/name).read_bytes()).hexdigest()==sha,name
out=R/'results';out.mkdir(exist_ok=False);failed=[]
(out/'environment.json').write_text(json.dumps({'python':sys.version,'platform':platform.platform(),'source_pin':pin,'scope':'Isolated Spot2.16/NumPy2.4.6 environment; no MPS/model/API/Gmail use'},indent=2)+'\n')
cases=json.loads((R/'cohort.json').read_text())['cases']
for i,c in enumerate(cases,1):
 p=out/c['id'];p.mkdir();(p/'case.json').write_text(json.dumps(c,indent=2)+'\n');start=time.monotonic();error=None
 with (p/'stdout.txt').open('w') as stdout,(p/'stderr.txt').open('w') as stderr:
  try:proc=subprocess.run(['nice','-n','15',sys.executable,str(R/'worker.py'),str(p/'case.json'),str(p/'raw.json')],stdout=stdout,stderr=stderr,timeout=300);code=proc.returncode
  except subprocess.TimeoutExpired:code=None;error='timeout'
 (p/'receipt.json').write_text(json.dumps({'attempt':1,'case':c['id'],'returncode':code,'error':error,'elapsed_seconds':time.monotonic()-start},indent=2)+'\n')
 if code!=0 or error:failed.append(c['id'])
 print(f'Finished {i}/{len(cases)}',flush=True)
(out/'TERMINAL.json').write_text(json.dumps({'complete':not failed,'attempts':len(cases),'failed':failed,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+'\n')
