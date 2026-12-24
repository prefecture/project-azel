"""Validate generated pages and run local, compressed Lighthouse checks."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin,urlsplit
from xml.etree import ElementTree as ET
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import gzip,io,json,os,shutil,subprocess,tempfile,threading,sys
base='https://saga.prefect.ltd/'
class Scan(HTMLParser):
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if t=='base': self.base=urljoin(self.base,a['href'])
  if t=='h1': self.h1+=1
  if t=='title': self.title=True
  if t=='link' and a.get('rel')=='canonical': self.canonical=a['href']
  if t=='meta' and a.get('name')=='description': self.desc=a['content']
  if t=='img': assert 'alt' in a,page
  links=[a.get('href'),a.get('src')]+[v.strip().split(' ')[0] for v in a.get('srcset','').split(',')]
  for v in links:
   if not v or v.startswith('data:'):continue
   url=urlsplit(urljoin(self.base,v))
   if url.hostname!='saga.prefect.ltd':
    assert url.scheme=='https',v
    if url.hostname=='github.com':
     assert page==Path('research/index.html') and url.path in ('/yaz0r/Azel','/Aeonitis/Reverse-Engineer-Azel'),v
    continue
   f=Path(url.path.lstrip('/'))
   assert f.is_file() or (f/'index.html').is_file(),(page,v)
urls={x.text for x in ET.parse('sitemap.xml').findall('.//{*}loc')}
seen=set()
for page in Path().rglob('index.html'):
 scan=Scan();scan.h1=0;scan.base=urljoin(base,str(page))
 html=page.read_text();scan.feed(html)
 assert scan.title and scan.desc and scan.h1==1 and scan.canonical in urls,page
 seen.add(scan.canonical)
 assert 'analytics.js' in html and 'application/rss+xml' in html,page
assert seen==urls
items=ET.parse('feed.xml').findall('.//item')
assert len(set(i.findtext('guid') for i in items))==len(items)>=len(json.load(open('.tools/episodes.json')))
for i in items:assert i.findtext('link') in urls|{base+'roadmap'}
assert sum(i.findtext('link')==base+'roadmap' for i in items)==Path('index.html').read_text().count('<details data-status='), 'Missing roadmap entry in RSS'
for js in Path().rglob('*.js'):subprocess.run(['node','--check',js],check=True)
print(len(urls),'canonical URLs,',len(items),'feed entries, metadata, internal links and scripts passed',flush=True)
if '--static' in sys.argv:sys.exit()
class Server(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def send_head(self):
  p=Path(self.translate_path(self.path))
  if p.is_dir():p=p/'index.html'
  if p.is_file() and p.suffix in ('.js','.html','.css','.xml','.svg') and 'gzip' in self.headers.get('Accept-Encoding',''):
   data=gzip.compress(p.read_bytes())
   self.send_response(200);self.send_header('Content-Type',self.guess_type(str(p)))
   self.send_header('Content-Encoding','gzip');self.send_header('Content-Length',str(len(data)));self.end_headers()
   return io.BytesIO(data)
  return super().send_head()
lh=os.getenv('LIGHTHOUSE') or shutil.which('lighthouse')
assert lh,'Install lighthouse@12.8.2 or set LIGHTHOUSE'
server=ThreadingHTTPServer(('127.0.0.1',0),Server)
threading.Thread(target=server.serve_forever,daemon=True).start()
with tempfile.TemporaryDirectory() as tmp:
 for path in ['','episodes/6/','episodes/7/','compare/','journal/','research/','studies/models/']:
  output=Path(tmp)/'result.json'
  subprocess.run([lh,f'http://127.0.0.1:{server.server_port}/'+path,'--quiet','--only-categories=performance,accessibility,best-practices,seo','--chrome-flags=--headless=new --no-first-run --no-default-browser-check','--output=json','--output-path='+str(output)],check=True)
  result=json.loads(output.read_text())
  scores={k:round(v['score']*100) for k,v in result['categories'].items()}
  print(path or '/',scores,flush=True)
  for k,minimum in {'performance':90,'accessibility':95,'best-practices':95,'seo':95}.items():
   if scores[k]<minimum:
    print([r['id'] for r in result['categories'][k]['auditRefs'] if r['weight'] and result['audits'][r['id']]['score']==0])
    sys.exit(f'{path} {k} below {minimum}')
