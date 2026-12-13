"""Validate the seal, HTML links, commercial site separation, figure bodies and delivery config."""
from collections import Counter
from html.parser import HTMLParser
import json
from urllib.parse import urljoin, urlparse, unquote
from build import BASE, CURRENT, ORIGIN, PREVIOUS, OLD_REPO, NEW_REPO, REV, build, reference, tree

class Page(HTMLParser):
    def __init__(self,html):
        super().__init__()
        self.targets=[]
        self.ids=set()
        self.meta={}
        self.feed(html)
        self.close()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'): self.ids.add(a['id'])
        if tag=='meta': self.meta[a.get('name',a.get('property'))]=a.get('content')
        for field in ('href','src','poster'):
            if field in a: self.targets.append((tag,a[field]))

def check(files,stage):
    if not __debug__: raise RuntimeError('Run validation with assertions enabled')
    original=reference()
    count=Counter()
    assert set(files)-set(original)=={'demo.css','notices/asset-pipeline-ASK/LICENSE','notices/asset-pipeline-ASK/NOTICE'}
    assert len(files)==350
    assert 'Operator-assisted still-image production' in files['read/architecture.html'].decode()
    pages={n:Page(data.decode()) for n,data in files.items() if n.endswith('.html')}
    for n,data in original.items():
        if n not in pages:
            assert files[n]==data,n
            count['unchanged']+=1
            continue
        text=files[n].decode()
        page=pages[n]
        assert ('link','../'*n.count('/')+'demo.css') in page.targets,n
        assert text.count('<span class="surface-badge">design demo</span>')==1,n
        assert text.count('datetime="2026-12-12"')==1,n
        assert ' // design demo</title>' in text and 'rel="canonical"' not in text,n
        assert page.meta['robots']=='noindex'
        assert page.meta['og:url']==ORIGIN+'/'+n.removesuffix('index.html')
        assert page.meta['og:image']==page.meta['twitter:image']==ORIGIN+'/og-image.png'
        assert page.meta['og:title']==page.meta['twitter:title'] and page.meta['og:title'].endswith(' // design demo')
        assert ('Preview pipeline' in text)==(stage!='release')
        if stage=='release':
            note=text.split('<aside class="edition-note"',1)[1].split('</aside>',1)[0]
            assert 'frozen snapshot // <time datetime="2026-12-12">2026-12-12</time>' in note,n
            assert note.count('<a ')==1 and f'// view live project <span style="white-space: nowrap">&gt;&gt; <a href="{CURRENT}">pipeline</a>' in note,n
        assert ('a',CURRENT) in page.targets
        if '<div class="shell">' in text:
            count['viewer']+=1
            assert text.split('<div class="shell">',1)[1]==data.decode().split('<div class="shell">',1)[1],n
            assert text.index('edition-note')<text.index('<div class="shell">')
        for tag,link in page.targets:
            assert not link.startswith(PREVIOUS), (n,link)
            assert not link.startswith(('javascript:','http:')), (n,link)
            if link.startswith((OLD_REPO,NEW_REPO)):
                repo=OLD_REPO if stage=='preview' else NEW_REPO
                assert link.startswith((repo+'/blob/'+REV,repo+'/tree/'+REV)),(n,link)
                count['pinned']+=1
            if link.startswith(('https:','mailto:','data:')):
                assert tag=='a' or link.startswith('data:'),(n,tag,link)
                continue
            u=urlparse(urljoin(ORIGIN+'/'+n,link))
            assert u.netloc==urlparse(ORIGIN).netloc
            path=unquote(u.path[1:])
            if not path or path.endswith('/'): path+='index.html'
            assert path in files,(n,link)
            if u.fragment and path in pages:
                assert unquote(u.fragment) in pages[path].ids,(n,link)
                count['fragment']+=1
            count['local']+=1
    assert len(pages)==30 and count['viewer']==6 and count['unchanged']==317
    assert count['pinned']==321
    config=json.loads((BASE/'vercel.json').read_text())
    baseline=json.loads((BASE/'original-vercel.json').read_text())
    assert config['redirects']==baseline['redirects'] and len(config['redirects'])==5
    assert {'key':'X-Robots-Tag','value':'noindex'} in config['headers'][0]['headers']
    assert config['headers'][0]['source']=='/(.*)'
    assert config['outputDirectory']=='dist'
    print(stage,'PASS',len(pages),'direct HTML entries',dict(count))

if __name__=='__main__':
    for stage in ('preview','renamed','release'):
        files=build(stage)
        check(files,stage)
        assert files==build(stage)
        print('tree',tree(files))
