"""Package the two bound student characters without private project data."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json
import struct

base = Path(__file__).resolve().parents[1]
out = base/'dist'
src = out/'Selected'
target = out/'石院漫游-双角色素材.zip'


def extract_roughness(glb):
    raw = glb.read_bytes()
    magic, version, size, n, kind = struct.unpack_from('<4sIII4s', raw)
    if (magic, version, size, kind) != (b'glTF', 2, len(raw), b'JSON'):
        raise ValueError(glb.name)
    data = json.loads(raw[20:20+n])
    if len(data['skins'][0]['joints']) != 16 or len(data['images']) != 4:
        raise ValueError('Incomplete character '+glb.name)
    if any('uri' in item for item in data['images'] + data['buffers']):
        raise ValueError('Unexpected external file '+glb.name)
    tex = data['materials'][0]['pbrMetallicRoughness']['metallicRoughnessTexture']['index']
    image = data['images'][data['textures'][tex]['source']]
    view = data['bufferViews'][image['bufferView']]
    if raw[24+n:28+n] != b'BIN\0' or view['buffer'] or image['mimeType']!='image/jpeg':
        raise ValueError('Unknown material '+glb.name)
    begin = n+28+view.get('byteOffset',0)
    blob = raw[begin:begin+view['byteLength']]
    if not blob.startswith(b'\xff\xd8') or not blob.endswith(b'\xff\xd9'):
        raise ValueError('Unexpected JPEG data '+glb.name)
    textures = src/'Textures'
    textures.mkdir(exist_ok=True)
    path = textures/(glb.stem+'_metallic_roughness.jpg')
    path.write_bytes(blob)
    return path


def main():
    entries = {src/'Characters.txt': 'Characters.txt', base/'人物接入说明.md':'人物接入说明.md'}
    for key in ('girl','boy'):
        for ext in ('glb','blend','fbx','json'):
            path = src/(key+'.'+ext)
            entries[path]=path.name
        tex = extract_roughness(src/(key+'.glb'))
        entries[tex]='Textures/'+tex.name
    temp = target.with_suffix('.tmp')
    with ZipFile(temp,'w',ZIP_DEFLATED,compresslevel=3) as z:
        for path,name in entries.items():
            z.write(path,name)
    with ZipFile(temp) as z:
        if z.testzip() is not None or set(z.namelist()) != set(entries.values()):
            raise ValueError('Archive verification failed')
    temp.replace(target)
    print(target.name,len(entries),'verified files',target.stat().st_size,'bytes')


if __name__=='__main__':
    main()
