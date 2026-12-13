from pathlib import Path
import json,zipfile
src=Path(__file__).resolve().parent
root=src.parent
items=json.loads((src/'manifest.json').read_text())
meta=[dict(name=i['sound'],category=i['category'],code=str(i['id']).zfill(3),ms=i['ms'],path=i['path'],use=i['use']) for i in items]
with zipfile.ZipFile(root/'Haptic-Core.zip','w') as z:
 for item in items:z.writestr(zipfile.ZipInfo(item['path']),(src/item['path']).read_bytes())
 z.writestr(zipfile.ZipInfo('manifest.json'),json.dumps(meta))
(root/'index.html').write_text((src/'template.html').read_text().replace('META',json.dumps(meta)))
