"""Package the production page and only its current hashed data (Python 3.11)."""
from hashlib import sha256
from pathlib import Path
import gzip
import re
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

ROOT = Path(__file__).resolve().parents[1]


def build():
    html = (ROOT / 'index.html').read_bytes()
    names = set(re.findall(r'(?:mapdata|rig-girl|rig-boy)-[a-f0-9]{12}\.bin', html.decode()))
    if len(names) != 3 or len({s.rsplit('-', 1)[0] for s in names}) != 3:
        raise ValueError(f'Unexpected page manifest: {names}')
    files = {'index.html': html, 'index.html.gz': gzip.compress(html, compresslevel=6, mtime=0)}
    # The static single-player distribution has no relay. Report that at the
    # same URL as the live relay so discovery never hits a missing endpoint.
    files['healthz'] = b'{"ok":false,"mode":"static"}\n'
    for name in sorted(names):
        key = 'assets-v5/' + name
        data = (ROOT / key).read_bytes()
        if sha256(data).hexdigest()[:12] != name[-16:-4]:
            raise ValueError('Hash mismatch in ' + key)
        files[key] = data
    credit = (ROOT / 'README.md').read_text('utf8').split('## 资料和署名')[-1].strip()
    notes = """石院漫游 1.0 · 静态站
解压后在此目录运行 python -m http.server 8000，在浏览器访问 http://localhost:8000/ 。
部署时保留 assets-v5 相对目录。index.html.gz 供开启 gzip_static 的服务器使用。
请让入口页重新验证缓存，保留二进制资源的 HTTP Range 支持。直接双击网页版无法可靠读取分块。
静态包用于单人浏览。联机部署请参照以下说明。
https://github.com/yiweidev/sjz-university-campus/blob/main/multiplayer/README.md
建模依据与开放范围
https://github.com/yiweidev/sjz-university-campus/blob/main/docs/campus-v10.md

"""
    files['说明与署名.txt'] = (notes + credit.replace('](docs/campus-v10.md', '](https://github.com/yiweidev/sjz-university-campus/blob/main/docs/campus-v10.md') + '\n').encode('utf-8-sig')
    out = ROOT / 'dist' / '石院漫游-1.0-Web静态站.zip'
    out.parent.mkdir(exist_ok=True)
    tmp = out.with_suffix('.zip.part')
    with ZipFile(tmp, 'w') as archive:
        for name, data in files.items():
            archive.writestr(name, data, ZIP_STORED if name.endswith('.gz') else ZIP_DEFLATED)
    with ZipFile(tmp) as archive:
        assert archive.testzip() is None
        assert gzip.decompress(archive.read('index.html.gz')) == html
        assert {k: archive.read(k) for k in archive.namelist()} == files
    tmp.replace(out)
    print('Verified', len(files), 'entries,', out.stat().st_size, 'bytes', sha256(out.read_bytes()).hexdigest())


if __name__ == '__main__':
    build()
