"""Build pek-tugas.html: index.html with every image in assets/ embedded as a data URI,
so the app works as one standalone file."""
import base64, pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
html = (root / 'index.html').read_text(encoding='utf-8')

def uri(rel):
    return 'data:image/webp;base64,' + base64.b64encode((root / rel).read_bytes()).decode()

# Big images: declare each once as a CSS variable, reference it from the rules.
big = {'pack': 'assets/pack.webp', 'cardback': 'assets/cardback.webp', 'crest': 'assets/crest.webp'}
css_vars = ''.join(f'--img-{k}:url("{uri(v)}");' for k, v in big.items() if k != 'crest')
html = html.replace(':root{', ':root{' + css_vars, 1)
html = html.replace('url(assets/pack.webp)', 'var(--img-pack)').replace('url(assets/cardback.webp)', 'var(--img-cardback)')

# JS: asset paths -> embedded data
icons = sorted(p.stem for p in (root / 'assets/icons').glob('*.webp'))
js_data = 'const EMBED=' + '{' + ','.join(
    [f'"{k}":"{uri(v)}"' for k, v in big.items()] +
    [f'"icon:{n}":"{uri("assets/icons/" + n + ".webp")}"' for n in icons]) + '};\n'
html = html.replace("const ASSET={pack:'assets/pack.webp',back:'assets/cardback.webp',crest:'assets/crest.webp'};",
                    js_data + "const ASSET={pack:EMBED.pack,back:EMBED.cardback,crest:EMBED.crest};", 1)
html = html.replace('`assets/icons/${n}.webp`', "EMBED['icon:'+n]")
html = html.replace('src="assets/icons/${m}.webp"', "src=\"${EMBED['icon:'+m]}\"")

left = re.findall(r'assets/[\w/]+\.webp', html.replace('assets/icons/<name>.webp', ''))
assert not left, left
(root / 'pek-tugas.html').write_text(html, encoding='utf-8')
print('pek-tugas.html', round(len(html.encode()) / 1024), 'KB,', len(icons), 'icons embedded')
