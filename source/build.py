from pathlib import Path
import base64,zipfile
f=Path('Haptic-Core.zip')
with zipfile.ZipFile(f) as z:
 assert not z.testzip()
 s=Path('template.html').read_text().replace('META',z.read('manifest.json').decode()).replace('ZIPDATA',base64.b64encode(f.read_bytes()).decode())
Path('Haptic-Sounds.html').write_text(s)
Path('check.js').write_text(s.split('<script>')[1].split('</script>')[0])
