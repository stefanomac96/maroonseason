"""Aggiorna la copia incorporata dei file di localizzazione per l'apertura offline."""
from pathlib import Path
import csv
import io
import json
root = Path(__file__).resolve().parent
htmls = list(root.glob('Maroon_Season_ALPHA_*.html'))
if len(htmls) != 1:
    raise SystemExit('Lascia un solo file HTML di gioco nella cartella.')
html = htmls[0]
s = html.read_text(encoding='utf-8')
start = '/* LOCALIZATION_BUNDLE_BEGIN */\nconst localeBundle='
end = ';\n/* LOCALIZATION_BUNDLE_END */'
a = s.index(start) + len(start)
b = s.index(end, a)
bundle = json.loads(s[a:b])
for lang in ('it', 'en', 'fr', 'de'):
    folder = root / 'Localization' / lang
    source = (folder / 'testi.csv').read_text(encoding='utf-8-sig')
    rows = list(csv.reader(io.StringIO(source)))
    if not rows or rows[0] != ['chiave', 'testo'] or any(len(r) != 2 for r in rows):
        raise SystemExit(f'CSV non valido: {folder / "testi.csv"}')
    if len({r[0] for r in rows[1:]}) != len(rows)-1:
        raise SystemExit(f'Chiavi duplicate: {folder / "testi.csv"}')
    bundle['csv'][lang] = source
    for name in ('istruzioni', 'credits'):
        bundle['texts'][lang][name] = (folder / (name + '.txt')).read_text(encoding='utf-8-sig')
new = s[:a] + json.dumps(bundle, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + s[b:]
tmp = html.with_suffix('.tmp')
tmp.write_text(new, encoding='utf-8')
tmp.replace(html)
print('Localizzazione offline aggiornata:', html.name)
