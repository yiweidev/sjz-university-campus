"""Identify the two licensed Sketchfab downloads and stage only matching self-contained GLBs."""
from pathlib import Path
import sys, struct, json, hashlib, zipfile, re, argparse
ROOT=Path(__file__).resolve().parents[1]
MODELS=json.loads((ROOT/'data/selected.json').read_text('utf8'))
def verify(b,m):
    if len(b)<32 or struct.unpack('<4sII',b[:12])!=(b'glTF',2,len(b)) or b[16:20]!=b'JSON':
        raise ValueError('Incomplete GLB')
    g=json.loads(b[20:20+struct.unpack('<I',b[12:16])[0]])
    for key in ('images','buffers'):
        if not g.get(key) or any('uri' in i and not i['uri'].startswith('data:') for i in g[key]):
            raise ValueError('Requires embedded geometry and textures')
    n=0
    for mesh in g['meshes']:
        for p in mesh['primitives']:
            if p.get('mode',4)!=4:raise ValueError('Expected triangles')
            a=p.get('indices',p['attributes']['POSITION'])
            n+=g['accessors'][a]['count']//3
    meta=json.dumps(g.get('asset',{}))
    if any(other['uid'] in meta and other['key']!=m['key'] for other in MODELS):
        raise ValueError('Wrong model ID')
    if n!=m['triangles'] and m['uid'] not in meta:
        raise ValueError(f"{m['label']} has {n} triangles instead of {m['triangles']}. Inspect model before applying.")
    return n
def load(path):
    if path.stat().st_size>150_000_000:raise ValueError('Large file, check before use')
    if path.suffix.lower()=='.glb':return path.read_bytes()
    with zipfile.ZipFile(path) as z:
        glbs=[e for e in z.infolist() if e.filename.lower().endswith('.glb') and e.file_size<150_000_000]
        if len(glbs)!=1:raise ValueError('Download the GLB version from the model page')
        return z.read(glbs[0])
def match(p,m):
    slug=re.sub('[^0-9a-z]','',p.stem.lower())
    return m['uid'] in slug or ('highschool'+m['label'].replace(' ','').lower()) in slug or p.stem.lower() in [m['label'].replace(' ','').lower(),m['key']]
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--downloads',type=Path,default=Path.home()/'Downloads')
    ap.add_argument('--apply',action='store_true')
    args=ap.parse_args()
    inbox=ROOT/'selected'
    pending={}
    for m in MODELS:
        dest=inbox/(m['key']+'.glb')
        options=[p for folder in (inbox,args.downloads) if folder.is_dir() for p in folder.iterdir() if p.is_file() and p.suffix.lower() in ('.zip','.glb') and match(p,m)]
        for file in sorted(options,key=lambda p:(p==dest,p.stat().st_mtime),reverse=True):
            try:b=load(file);n=verify(b,m)
            except (ValueError,KeyError,TypeError,OSError,IndexError,zipfile.BadZipFile) as e:
                print('Skipped',file.name,e);continue
            print(m['label'],file.name,n,'tris',hashlib.sha256(b).hexdigest()[:12])
            pending[dest]=b
            break
        if dest not in pending: print('Waiting for',m['label'],m['url'])
    if len(pending)!=2:return 2
    if args.apply:
        inbox.mkdir(exist_ok=True)
        for path,b in pending.items():
            if path.exists() and path.read_bytes()!=b:raise FileExistsError(path)
        for path,b in pending.items():
            if not path.exists():path.write_bytes(b)
    return 0
if __name__=='__main__':sys.exit(main())
