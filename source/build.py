"""Rebuild the standalone site from the Core pack."""
import base64, zipfile
from pathlib import Path
src=Path(__file__).resolve().parent
pack=src.parent/'Haptic-Core.zip'
with zipfile.ZipFile(pack) as z:
 assert not z.testzip()
 html=(src/'template.html').read_text().replace('META',z.read('manifest.json').decode())
data=base64.b64encode(pack.read_bytes()).decode()
html=html.replace('PACK_BYTES',"Uint8Array.from(atob('"+data+"'),c=>c.charCodeAt(0))")
(src.parent/'index.html').write_text(html)
