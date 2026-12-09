"""SQLite online backup. No exports to third parties. Run with server's RITMO_DB and key."""
import argparse, os, sqlite3, tempfile
from contextlib import closing
from pathlib import Path
from datetime import datetime, timezone
import servidor_ritmo as r

def backup(folder):
    folder=Path(folder); folder.mkdir(parents=True,exist_ok=True,mode=0o700)
    if not r.DB.is_file(): raise RuntimeError('No existe la base de origen.')
    if folder.resolve()==r.DB.parent.resolve(): raise RuntimeError('Usa una carpeta separada para las copias.')
    fd,tmp=tempfile.mkstemp(prefix='.ritmo-',suffix='.tmp',dir=folder);os.close(fd)
    try:
        with closing(sqlite3.connect(r.DB.resolve().as_uri()+"?mode=ro",uri=True,timeout=10)) as src, closing(sqlite3.connect(tmp)) as dst:
            src.backup(dst)
            if dst.execute('PRAGMA integrity_check').fetchone()[0]!='ok': raise RuntimeError('Copia no íntegra.')
            for owner,raw in dst.execute('SELECT owner,data FROM snapshots'):
                r.decode_data(owner,raw)
            for owner,raw in dst.execute('SELECT owner,address FROM emails32'):r.decode_data('email:'+owner,raw)
            for rid,raw in dst.execute('SELECT id,payload FROM reports32'):r.decode_data('report:'+rid,raw)
        name=folder/('ritmo-'+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-%f')+'.sqlite3')
        os.chmod(tmp,0o600);os.replace(tmp,name);return name
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder');args=p.parse_args();print(backup(args.folder))
