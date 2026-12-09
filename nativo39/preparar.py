"""Generate local guest-only WebView assets. Never copy backend, keys, or user data."""
import json,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parent; DEST=HERE/'www'
FILES=['ABRIR_RITMO.html','cuenta30.js','pwa/mobile.css','pwa/mobile313.css','pwa/client.js','pwa/import38.js','pwa/vault38.js','pwa/ui38.js','pwa/access38.css','pwa/landing38.css','pwa/release39.js','pwa/release39.css','pwa/diferencia391.js','pwa/diferencia391.css','pwa/revision394.js','pwa/revision394.css','pwa/control397.js','pwa/control397.css','pwa/experience398.js','pwa/experience398.css','pwa/personal311.js','pwa/search312-core.js','pwa/search312.js','pwa/icon-192.png','pwa/icon-512.png','pwa/icon-maskable.png','pwa/apple-touch-icon.png','manifest.webmanifest','presentacion38.html','privacidad32.html','beta39.html','creditos39.html','soporte39.html','imagenes_art/ATTRIBUTION.md','mapa_anatomico/ATTRIBUTION.md','mapa_anatomico/CAMBIOS.txt','mapa_anatomico/LICENSE-ARTWORK.md','LICENCIA_OPEN.txt','licencias_repdb/LICENSE-DATA.md','licencias_repdb/ATTRIBUTION.md','imagenes_art/LICENSE-ARTWORK.md']
def build(dest=DEST):
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    for name in FILES+ [s[1:] for s in json.loads((ROOT/'pwa/assets.json').read_text(encoding='utf-8'))]:
        src=ROOT/name;dst=dest/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
    # The local shell deliberately disables account APIs and service-worker registration.
    p=dest/'cuenta30.js';s=p.read_text(encoding='utf-8');s=s.replace("const serverMode30=location.protocol==='https:'||(location.protocol==='http:'&&['127.0.0.1','localhost'].includes(location.hostname));","const serverMode30=false; // native beta guest only");s=s.replace("const onlineMode31=location.protocol==='https:';","const onlineMode31=false;");s=s.replace('El modo sin cuenta sigue disponible. Para probar cuentas y sincronización, cierra este archivo e inicia el servidor con ABRIR_WINDOWS.bat (Python instalado).','Beta nativa local. Las cuentas y la sincronización aún no están disponibles en este cliente.');p.write_text(s,encoding="utf-8")
    p=dest/'pwa/client.js';p.write_text("/* Native beta: all catalog images are bundled; PWA installation is not needed. */\n")
    (dest/'ABRIR_RITMO.html').write_text((dest/'ABRIR_RITMO.html').read_text(encoding='utf-8').replace('Candidata a beta privada','Beta nativa local, sin cuenta'),encoding='utf-8')
    shutil.copyfile(dest/'ABRIR_RITMO.html',dest/'index.html');return dest
if __name__=='__main__':print(build())
