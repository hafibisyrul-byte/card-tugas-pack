"""Build pek-tugas.html: index.html with every image in assets/ embedded as a data URI,
so the app works as one standalone file.

index.html loads every image through A('assets/...'), which looks the path up in
EMBED first, so the build only has to define EMBED."""
import base64, pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
html = (root / 'index.html').read_text(encoding='utf-8')

files = sorted(p.relative_to(root).as_posix() for p in (root / 'assets').rglob('*.webp'))
embed = {f: 'data:image/webp;base64,' + base64.b64encode((root / f).read_bytes()).decode() for f in files}

anchor = '/* ================= IMAGE ASSETS ================= */'
assert html.count(anchor) == 1
js = 'const EMBED={' + ','.join(f'"{k}":"{v}"' for k, v in embed.items()) + '};\n'
html = html.replace(anchor, anchor + '\n' + js, 1)

# every literal asset path must be embedded; template paths must point at a folder that is
assert 'url(assets' not in html
for path in re.findall(r"""['"`](assets/[^'"`]+\.webp)['"`]""", html):
    if '${' in path:
        folder = path.split('${')[0]
        assert any(f.startswith(folder) for f in files), path
    else:
        assert path in embed, path

(root / 'pek-tugas.html').write_text(html, encoding='utf-8')
print('pek-tugas.html', round(len(html.encode()) / 1024), 'KB,', len(files), 'images embedded')
