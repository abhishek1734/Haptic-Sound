from pathlib import Path
import hashlib, json, zipfile

src = Path(__file__).resolve().parent
root = src.parent
if (src/'manifest.json').exists():
    items = json.loads((src/'manifest.json').read_text())
    meta = [dict(name=i['sound'], category=i['category'], code=str(i['id']).zfill(3),
                 ms=i['ms'], path=i['path'], use=i['use']) for i in items]
    for m in meta:
        dest = root/'sounds'/m['path']
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes((src/m['path']).read_bytes())
else:
    meta = json.loads((src/'catalogue.json').read_text())
(src/'catalogue.json').write_text(json.dumps(meta, indent=2)+'\n')
base = 'https://raw.githubusercontent.com/abhishek1734/Haptic-Sound/main/'
catalogue = []
with zipfile.ZipFile(root/'Haptic-Core.zip','w') as z:
    for m in meta:
        path = 'sounds/'+m['path']
        wav = (root/path).read_bytes()
        catalogue.append({**m, 'path':path, 'url':base+path, 'sha256':hashlib.sha256(wav).hexdigest()})
        z.writestr(zipfile.ZipInfo(m['path']), wav)
    z.writestr(zipfile.ZipInfo('LICENSE.md'), (root/'LICENSE.md').read_bytes())
    z.writestr(zipfile.ZipInfo('manifest.json'), json.dumps(meta))
(root/'sounds.json').write_text(json.dumps(catalogue, indent=2)+'\n')
(root/'index.html').write_text((src/'template.html').read_text().replace('META', json.dumps(meta)))
