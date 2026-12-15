"""Check the scientific seal and assemble an explicit static runtime."""
from pathlib import Path
import hashlib,json,shutil
from html.parser import HTMLParser
R=Path(__file__).resolve().parents[1]
for name,expected in json.loads((R/'SCIENCE_SEAL.json').read_text())['files'].items():
 assert hashlib.sha256((R/name).read_bytes()).hexdigest()==expected,name
site=R/'site'
sha=hashlib.sha256((site/'study.json').read_bytes()).hexdigest()
assert (site/'data-hash.txt').read_text().strip()==sha
html='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="A requirements-review study: inspect concrete witnesses, follow saved decision trees and compare query-planning strategies."><meta name="study-sha256" content="'+sha+'"><title>Witness Planner — a requirements review desk</title><style id="app-style">'+(site/'screen.css').read_text()+'</style></head><body>'+(site/'body.html').read_text()+'</body></html>'
for asset in ['app.js','presentation.js']:
 digest=hashlib.sha256((site/asset).read_bytes()).hexdigest()[:16]
 html=html.replace('src="'+asset+'"','src="'+asset+'?v='+digest+'"')
(site/'index.html').write_text(html)
class Check(HTMLParser):
 def __init__(self):super().__init__();self.ids=[]
 def handle_starttag(self,tag,attrs):
  if 'id' in dict(attrs):self.ids.append(dict(attrs)['id'])
c=Check();c.feed(html);assert len(c.ids)==len(set(c.ids))
files=['index.html','app.js','presentation.js','study.json','data-hash.txt']+[str(x.relative_to(site)) for x in sorted((site/'fonts').iterdir())]
out=R/'_site'
if out.exists():shutil.rmtree(out)
out.mkdir()
manifest={}
for name in files:
 dest=out/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(site/name,dest);manifest[name]=hashlib.sha256(dest.read_bytes()).hexdigest()
(R/'SITE_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Scientific seal matches; assembled',len(files),'runtime files')
