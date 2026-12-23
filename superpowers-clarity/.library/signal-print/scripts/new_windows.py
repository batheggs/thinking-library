"""Local Windows adapter; upstream drawing assets and rules remain unchanged."""
import argparse
import re
import shutil
from pathlib import Path

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('dest', type=Path)
if root.name == 'postage-collage':
    parser.add_argument('families', nargs='*')
else:
    for option in ('name', 'accent', 'ink', 'paper'):
        parser.add_argument('--' + option)
args = parser.parse_args()
dest = args.dest.resolve()
if dest.exists() and any(dest.iterdir()):
    parser.error('Destination must be empty; use a new directory to protect existing work.')
dest.mkdir(parents=True, exist_ok=True)
if root.name == 'postage-collage':
    families = args.families or ['museum', 'window', 'pixel', 'botanical', 'poster',
                                'panels', 'swiss', 'ticket', 'condensed', 'circle']
    fragments = []
    for family in families:
        if not re.fullmatch(r'[a-z-]+', family):
            parser.error('Invalid family name')
        path = root / 'template/families' / (family + '.html')
        if not path.is_file():
            parser.error('Unknown family: ' + family)
        fragments.append(path.read_text(encoding='utf-8'))
    (dest / 'assets').mkdir()
    (dest / 'shots').mkdir()
    for name in ('stamp.css', 'stamp.js'):
        shutil.copy2(root / 'assets' / name, dest / name)
    for path in (root / 'examples/the-long-post/assets').glob('*.jpg'):
        shutil.copy2(path, dest / 'assets' / path.name)
    shutil.copy2(root / 'examples/the-long-post/recipes.json', dest / 'recipes.json')
    shell = (root / 'template/shell.html').read_text(encoding='utf-8')
    assert '<!-- @STAMPS -->' in shell
    html = shell.replace('<!-- @STAMPS -->', '\n'.join(fragments).rstrip())
    (dest / 'index.html').write_text(html, encoding='utf-8')
    print(dest / 'index.html')
else:
    if args.name and not re.fullmatch(r'[A-Za-z0-9 _-]{1,40}', args.name):
        parser.error('--name supports 1-40 ASCII letters, numbers, spaces, _ and -')
    for option in ('accent', 'ink', 'paper'):
        value = getattr(args, option)
        if value and not re.fullmatch(r'#[0-9a-fA-F]{6}', value):
            parser.error('--' + option + ' requires a six-digit hex colour')
    for name in ('identity.html', 'svg-kit.html'):
        html = (root / 'examples/loom' / name).read_text(encoding='utf-8')
        for option, original in [('accent', '#ff5217'), ('ink', '#1b1916'), ('paper', '#f5f2ea')]:
            value = getattr(args, option)
            if value:
                html = re.sub(re.escape(original), lambda _: value, html, flags=re.I)
        if args.name:
            upper, lower = args.name.upper(), args.name.lower()
            html = html.replace('LOOM', upper).replace('>loom.', '>' + lower + '.')
            html = html.replace("'loom'", repr(lower)).replace('loom-$', lower + '-$')
        (dest / name).write_text(html, encoding='utf-8')
        print(dest / name)
    print('Next: rewrite the vocabulary and redesign MARK in both pages; see references/grammar.md.')
