"""Make an offline DS exhibit from the exact December 12 public AP tree."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

BASE = Path(__file__).resolve().parent
SOURCE = BASE / 'reference'
TREE = '5bf9fff056fd2a64937222bf669d5a05215237758d3959274c6d983bf112ca33'
REV = 'd8031eba35681e0c5eb5533f4e3daf8d2e818f38'
ORIGIN = 'https://asset-pipeline-demo.a-s-k.studio'
PREVIOUS = 'https://asset-pipeline.a-s-k.studio'
CURRENT = 'https://pipeline.a-s-k.studio/'
GITHUB = 'https://github.com/apexSolarKiss/'
OLD_REPO = GITHUB+'asset-pipeline-ASK'
NEW_REPO = GITHUB+'pipeline'

def digest(data):
    return sha256(data).hexdigest()

def inventory(files):
    return {name:{'size':len(data),'sha256':digest(data)} for name,data in sorted(files.items())}

def tree(files):
    return digest(''.join(f'{name}\0{digest(data)}\n' for name,data in sorted(files.items())).encode())

def reference():
    source = {p.relative_to(SOURCE).as_posix():p.read_bytes() for p in SOURCE.rglob('*') if p.is_file()}
    expected = json.loads((BASE/'reference.json').read_text())
    if tree(source) != TREE or inventory(source) != expected['files'] or expected['source_sha'] != REV:
        raise ValueError('The sealed AP capture differs from its release manifest.')
    return source

def once(text, needle, replacement):
    if text.count(needle)!=1:
        raise ValueError(f'Expected one {needle} marker.')
    return text.replace(needle,replacement,1)

def pin(link, repo):
    suffix = link[len(OLD_REPO):]
    if not suffix or suffix.startswith(('#','?')) or suffix == '/':
        return f'{repo}/tree/{REV}{suffix}'
    match = re.fullmatch(r'/(blob|tree)/main((?:[/#?].*)?)',suffix)
    if not match:
        raise ValueError('Unrecognized source URL '+link)
    return f'{repo}/{match[1]}/{REV}{match[2]}'

def wrap(name, data, stage):
    html = data.decode('utf-8')
    viewer = '<div class="shell">' in html
    repo = OLD_REPO if stage == 'preview' else NEW_REPO
    if stage == 'release':
        caption = (
            '<span>frozen snapshot // <time datetime="2026-12-12">2026-12-12</time> '
            f'// view live project <span style="white-space: nowrap">&gt;&gt; <a href="{CURRENT}">pipeline</a></span></span>'
        )
    else:
        caption = (
            '<span><span class="edition-caption">Frozen edition · </span>'
            '<time datetime="2026-12-12">12 Dec 2026</time></span>'
            f'<a href="{CURRENT}">Preview pipeline</a>'
        )
    note = (
        '<aside class="edition-note" aria-label="Frozen design example">'
        '<span class="surface-badge">design demo</span>'
        f'{caption}</aside>'
    )
    head, body = html.split('</head>',1)
    route = name.removesuffix('index.html') if name.endswith('/index.html') or name == 'index.html' else name
    title = re.search(r'<title>(.*?)</title>',head)[1]+' // design demo'
    head = once(head,'</title>',' // design demo</title>')
    head = re.sub(r'\n?<link rel="canonical" href="[^"]+">','',head)
    head = head.replace(PREVIOUS,ORIGIN)
    for key,tag in (('og:title','property'),('twitter:title','name'),('og:url','property'),('og:image','property'),('twitter:image','name')):
        value = title if key.endswith(':title') else ORIGIN+'/'+route if key=='og:url' else ORIGIN+'/og-image.png'
        meta = f'<meta {tag}="{key}" content="{value}">'
        pattern = f'<meta {tag}="{key}" content="[^"]*">'
        if re.search(pattern,head):
            head = re.sub(pattern,lambda m:meta,head)
        else:
            head += meta+'\n'
    head += ('<!-- Archived shell and source links adapted for the 12 December 2026 DS exhibit. -->\n'
             '<meta name="robots" content="noindex">\n<link rel="stylesheet" href="'+'../'*name.count('/')+'demo.css">\n')
    # Match attributes only. Code excerpts, labels in evidence and raw files stay literal.
    body = re.sub(r'href="('+re.escape(OLD_REPO)+r'[^"]*)"',lambda m:'href="'+pin(m[1],repo)+'"',body)
    body = body.replace('>GitHub // main</a>',f'>GitHub // {REV[:8]}</a>')
    if name=='diagrams/index.html':
        body = once(body,f'href="{PREVIOUS}/"','href="../index.html"')
    if viewer:
        classes = 'edition-viewer spine-edition' if name.startswith('diagrams/interactive/') else 'edition-viewer'
        body = once(body,'<body>',f'<body class="{classes}">\n'+note)
    else:
        pattern=r'(<div class="surface-head-main">[\s\S]*?)(\s*</div>\s*</header>)'
        body, n = re.subn(pattern,lambda m:m[1]+'\n      '+note+m[2],body)
        if n!=1:
            raise ValueError('Missing shell on '+name)
    return (head+'</head>'+body).encode()

def build(stage):
    original=reference()
    files={p:wrap(p,data,stage) if p.endswith('.html') else data for p,data in original.items()}
    files['demo.css'] = (BASE/'demo.css').read_bytes()
    for n in ('LICENSE','NOTICE'):
        files['notices/asset-pipeline-ASK/'+n]=(BASE/n).read_bytes()
    return files

def install(files):
    site=BASE/'dist'
    if site.is_symlink() or (site.exists() and not site.is_dir()):
        raise ValueError('Unexpected output path')
    if site.exists():
        paths=list(site.rglob('*'))
        if any(p.is_symlink() for p in paths) or any(p.relative_to(site).as_posix() not in files for p in paths if p.is_file()):
            raise ValueError('Unexpected item in output. Build in a clean export.')
    for name,data in files.items():
        path=site/name
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_bytes(data)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage',choices=['preview','renamed','release'],default='preview')
    stage = parser.parse_args().stage
    files=build(stage)
    from verify import check
    check(files,stage)
    install(files)
    print(stage, len(files), 'files',tree(files))
