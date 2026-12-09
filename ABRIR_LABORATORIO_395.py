"""Explicit local lab launcher. Uses a different database, with fictitious accounts only."""
import os
from pathlib import Path
if os.environ.get('RITMO_PUBLIC_ORIGIN'):raise SystemExit('El laboratorio no puede ejecutarse en alojamiento público.')
base=Path.home()/'.ritmo-lab395';base.mkdir(mode=0o700,parents=True,exist_ok=True)
os.environ['RITMO_DB']=str(base/'ritmo-lab.sqlite3');os.environ['RITMO_LAB395']='1'
# No production credentials, SMTP, invitation gate or encryption key inherited.
for k in ('RITMO_DATA_KEY','RITMO_PROXY_SECRET','RITMO_ADMIN_TOKEN','RITMO_INVITE_REQUIRED','RITMO_SMTP_HOST','RITMO_SMTP_FROM','RITMO_SMTP_USER','RITMO_SMTP_PASSWORD'):
 os.environ.pop(k,None)
import servidor_ritmo as r
print('LABORATORIO: solo alias lab_ ficticios. http://127.0.0.1:8795/laboratorio395.html',flush=True)
r.serve(8795,False)
