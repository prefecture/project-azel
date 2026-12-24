"""Build the archive, journal, comparisons, sitemap and feed from public material."""
import json, re
from html import escape as esc,unescape
from pathlib import Path
from xml.etree import ElementTree as ET
from functools import reduce
root='https://saga.prefect.ltd'
episodes=json.loads(Path('.tools/episodes.json').read_text())
paths=['/','/studies/models']
rss=ET.Element('rss',version='2.0')
channel=ET.SubElement(rss,'channel')
def fields(node,**values):
    for k,v in values.items(): ET.SubElement(node,k).text=v
fields(channel,title='Project Azel',link=root+'/',description='Episodes, development notes and roadmap updates from Ure Prefect.',language='en')
def item(title,path,desc,key=None):
    entry=ET.SubElement(channel,'item')
    fields(entry,title=title,link=root+path,description=desc)
    ET.SubElement(entry,'guid',isPermaLink='false').text=key or root+path
def page(path,title,desc,body,poster='/project-azel.jpg',schema=None):
    paths.append(path)
    out=Path(path[1:])
    out.mkdir(parents=True,exist_ok=True)
    title=esc(title+' · Project Azel')
    ld=json.dumps({'@context':'https://schema.org','url':root+path,'image':root+poster,'description':desc,**(schema or {'@type':'WebPage','name':unescape(title)})},ensure_ascii=False).replace('<',r'\u003c')
    desc=esc(desc)
    (out/'index.html').write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{root+path}"><meta name="author" content="Ure Prefect">
<meta name="theme-color" content="#0c0c14"><meta name="robots" content="max-image-preview:large">
<link rel="icon" href="/favicon.svg"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="Project Azel" href="/feed.xml">
<meta property="og:type" content="website"><meta property="og:site_name" content="Project Azel">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{root+path}"><meta property="og:image" content="{root+poster}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}"><meta name="twitter:image" content="{root+poster}">
<script type="application/ld+json">{ld}</script>
<link rel="preload" href="/SagaScreenClean-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/SagaText-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/archive.css">
<script>if(location.pathname.endsWith('/'))history.replaceState(null,'',location.pathname.slice(0,-1)+location.search+location.hash)</script>
<script defer src="/archive.js"></script><script defer src="/analytics.js?v=3"></script>
</head><body><header><a href="/"><img src="/prefect.svg" width="693" height="126" alt="Project Azel home"></a>
<nav><a href="/episodes">Episodes</a><a href="/journal">Journal</a><a href="/compare">Compare</a><a href="/roadmap">Roadmap</a><a href="/research">Research</a></nav></header>
<main>{body}</main><footer><span>Ure Prefect · Independent of Sega</span><a href="/studies/models">3D studies</a><a href="/feed.xml">RSS feed</a><a href="https://prefect.ltd">prefect.ltd ↗</a></footer></body></html>
''')
def seconds(stamp):
    return reduce(lambda n,m:n*60+int(m),stamp.split(':'),0)
tiles=''
for ep in reversed(episodes):
    n=ep['number']
    path=f'/episodes/{n}'
    title=ep['title']
    img=f'/art/episode-{n}.jpg'
    video=ep['video']
    url='https://youtu.be/'+video
    label=f'Episode {n} · {title}'
    tiles+=f'<a href="{path}"><img width="1280" height="720" src="{img}" alt=""><small>Episode {n:02}</small><h3>{esc(title)}</h3></a>'
    chapters=''
    last=-1
    for stamp,name in ep['chapters']:
        t=seconds(stamp)
        assert t>last
        last=t
        chapters+=f'<a href="{url}?t={t}" data-start="{t}"><time datetime="PT{t}S">{stamp}</time>{esc(name)}</a>'
    responsive = f'srcset="/episode{n}-480.webp 480w, /episode{n}-960.webp 960w, {img} 1280w" sizes="(max-width: 600px) 90vw, 1120px"' if n in (6,7) else ''
    links={7:'<a href="/research">Research and credits</a>',3:'<a href="/movie">The theatrical poster</a>',6:'<a href="/compare">Compare frames</a>'}.get(n,'<a href="/journal">Development journal</a>')
    page(path,label,ep['description'],f'''<small>Panzer Dragoon Saga / Episode {n:02}</small><h1>{esc(title)}</h1><p>{esc(ep['description'])}</p>
<a class="screen" data-video="{video}" href="{url}" aria-label="Play {esc(title)}"><img fetchpriority="high" {responsive} src="{img}" width="1280" height="720" alt=""><span>▶ Play episode</span></a>
<div class="links"><a href="{url}">Watch on YouTube ↗</a>{links}</div>
<div class="split"><section><small>Port notes</small><h2>{esc(ep['heading'])}</h2><p>{esc(ep['note'])}</p><a href="/episodes">All episodes</a></section>
<section class="chapters"><h2>Chapters</h2>{chapters}</section></div>''',img,
    {'@type':'Episode','episodeNumber':n,'name':title,'sameAs':url,'partOfSeries':{'@type':'CreativeWorkSeries','name':'Project Azel','url':root+'/episodes'}})
    item(label,path,ep['description'])
page('/episodes','Panzer Dragoon Saga on Dreamcast','Watch the Project Azel series with chapter links, original posters and notes on bringing Panzer Dragoon Saga to Dreamcast.',f'<small>A Lost Saga / Saturn to Dreamcast</small><h1>Episodes</h1><div class="tiles">{tiles}</div>')
notes=[
 ('second-switch','Who told Edge to look back?',6,'After we stopped at the second switch, Edge turned his head. We wanted to know if the next button press had triggered the movement.',
 'The last input ended at Saturn field 2892. Edge looked back from field 3108 through 3250. The next input came at 3252. We repeated the wait until field 4379. Edge returned to neutral on his own.',
 'A 30-second wait in the corridor and a longer pause at the first switch produced no such glance. We still need to identify the routine that picks an idle pose. A universal timer would give us the right gesture in the wrong places.'),
 ('one-more-draw','Where did the 85th draw go?',5,'The camera can change how much damage a laser does. Both routines read the same sequence of random numbers.',
 'In three enemy defeats we counted 84 advances of that sequence apiece. A fourth took 85. Even if the same enemy falls, the next command can now start one value further along.',
 'We haven’t identified which routine spent the extra draw. The useful test for Dream Mode is to replay the same inputs twice and vary only the camera. The target, damage and hit timing should survive the change.'),
 ('forked-tips','What moves the banners?',4,'Hover over the ledge. The banner keeps moving even when the dragon stands still in the air.',
 'The Saturn data splits the cloth into four or eight sections. A wave runs down those sections while the entire flag swings. A close pass adds a bend whose direction depends on the dragon’s approach.',
 'At the bottom, a transparent cut in the texture leaves a single pixel at each tip. More geometry alone would never have brought that fork back. The speed that triggers the flyby response is still an estimate.')]
journal='<small>Disc 1 / Field notes</small><h1>Development journal</h1><p>What we found on Saturn, how we tested it and which questions still need an answer.</p>'
for slug,name,n,opening,test,result in notes:
    path='/journal/'+slug
    journal+=f'<article><small>Episode {n:02}</small><h2><a href="{path}">{name}</a></h2><p>{opening}</p></article>'
    page(path,name,opening,f'<small>Development journal / Episode {n:02}</small><h1>{name}</h1><p>{opening}</p><article><h2>On Saturn</h2><p>{test}</p><h2>On Dreamcast</h2><p>{result}</p><div class="links"><a href="/episodes/{n}">Explore Episode {n}</a><a href="/journal">More notes</a></div></article>',f'/art/episode-{n}.jpg',{'@type':'BlogPosting','headline':name,'author':{'@type':'Person','name':'Ure Prefect','url':'https://prefect.ltd/'}})
    item(name,path,opening)
page('/journal','Development journal','Read the Saturn observations, tests and unresolved questions behind the Project Azel Dreamcast port.',journal)
intro='Drag the divider or use the arrow keys. These pairs come from the Episode 6 comparison captures. Camera positions and animation phases can differ.'
body=f'<small>Episode 06 / Frame studies</small><h1>Saturn and Dreamcast</h1><p>{intro}</p><div class="split">'
for key,name,caption in [('Depth-Order','Flying past the flock','Follow the dragon’s wing across the nearest enemy. Which silhouette stays in front as the camera turns?'),('Switch-Lighting','Inside the ruins','Look at the green inset beside Edge. Follow the light from the cap down into the stone.')]:
    priority='fetchpriority="high"' if key=='Depth-Order' else 'loading="lazy"'
    body+=f'''<section><h2>{name}</h2><div class="legend"><span>Sega Saturn</span><span>Dreamcast</span></div>
<div class="compare"><img {priority} src="/art/{key}-0.webp" width="640" height="480" alt="{name} on Saturn">
<img {priority} src="/art/{key}-640.webp" width="640" height="480" alt="{name} on Dreamcast">
<i aria-hidden="true"></i><input type="range" value="50" min="0" max="100" aria-label="{name} · Saturn share" data-study="{key}"></div><p>{caption}</p></section>'''
page('/compare','Compare Saturn and Dreamcast',intro,body+'</div><a href="/episodes/6">Watch the two runs in motion →</a>','/art/episode-6.jpg')
page('/research','Panzer Dragoon Saga research and credits',
     'Explore the community projects, Sega Saturn manuals and developer interviews behind Project Azel’s reconstruction of Panzer Dragoon Saga.',
     Path('.tools/research.html').read_text())
home=Path('index.html').read_text()
# The landing pages share the feature and roadmap. Keep route metadata intact.
start='<section class="feature" id="current">'
end='<section id="studies">'
def split_sections(html):
    a=html.index(start)
    b=html.index(end,a)
    return html[:a],html[a:b],html[b:]
shared=split_sections(home)[1]
for route in ('current','roadmap','studies','films','movie','type'):
    page_path=Path(route)/'index.html'
    before,_,after=split_sections(page_path.read_text())
    page_path.write_text(before+shared+after)
# Keep original RSS identities when the longer-term milestones move down.
guid_keys={'08':'world','09':'town','10':'disc1','11':'08','12':'09','13':'10'}
for status,num,title,desc in re.findall(r'<details data-status="(\w+)"[^>]*>.*?<strong>(\d+) &nbsp; (.*?)</strong></summary>\s*<p>(.*?)</p>',home):
    item(f'{status} · {num} {unescape(title)}','/roadmap',unescape(re.sub('<.*?>','',desc)),f'azel-{guid_keys.get(num,num)}-{status}')
ET.indent(rss)
ET.ElementTree(rss).write('feed.xml',encoding='utf-8',xml_declaration=True)
sm=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
for path in paths: fields(ET.SubElement(sm,'url'),loc=root+path)
ET.indent(sm)
ET.ElementTree(sm).write('sitemap.xml',encoding='utf-8',xml_declaration=True)
