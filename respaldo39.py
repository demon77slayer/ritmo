"""Encrypted whole-database backup for offline/off-site storage. No automatic uploads.
The distinct RITMO_BACKUP_KEY is required for archive and restore; keep both keys securely.
"""
import argparse, os, sqlite3, tempfile
from pathlib import Path
from contextlib import closing
from cryptography.fernet import Fernet
import servidor_ritmo as r
from copia_servidor import backup

def cipher():
    key=os.environ.get('RITMO_BACKUP_KEY','')
    if not key or key==r.KEY: raise ValueError('Configura una clave de respaldo distinta de RITMO_DATA_KEY.')
    return Fernet(key.encode('ascii'))

def verify(path):
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok': raise ValueError('SQLite no íntegro')
        if db.execute('PRAGMA foreign_key_check').fetchone(): raise ValueError('Referencias inválidas')
        for owner,raw in db.execute('SELECT owner,data FROM snapshots'): r.decode_data(owner,raw)
        for owner,raw in db.execute('SELECT owner,address FROM emails32'): r.decode_data('email:'+owner,raw)
        for rid,raw in db.execute('SELECT id,payload FROM reports32'): r.decode_data('report:'+rid,raw)

def create(folder):
    c=cipher();folder=Path(folder);folder.mkdir(parents=True,exist_ok=True,mode=0o700)
    if folder.resolve()==r.DB.parent.resolve(): raise ValueError('Usa un destino separado de la base.')
    with tempfile.TemporaryDirectory() as td:
        src=backup(td); verify(src); name=folder/(src.stem+'.sqlite3.fernet')
        # Exclusive destination; never overwrite existing archives.
        with open(name,'xb') as f: os.chmod(name,0o600); f.write(c.encrypt(src.read_bytes()))
        return name

def restore(archive,dest):
    c=cipher();dest=Path(dest)
    if dest.exists() or dest.resolve()==r.DB.resolve(): raise ValueError('Restaura a una base nueva, nunca a la base activa.')
    dest.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    data=c.decrypt(Path(archive).read_bytes());fd,tmp=tempfile.mkstemp(dir=dest.parent,prefix='.restore-');os.close(fd);tmp=Path(tmp)
    try:
        tmp.write_bytes(data);verify(tmp);os.chmod(tmp,0o600)
        # Exclusive creation; no replacement even if another process created destination.
        with open(dest,'xb') as f: os.chmod(dest,0o600);f.write(data)
        return dest
    finally:tmp.unlink(missing_ok=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='action',required=True);a=sub.add_parser('create');a.add_argument('folder');b=sub.add_parser('restore');b.add_argument('archive');b.add_argument('dest');x=p.parse_args();print(create(x.folder) if x.action=='create' else restore(x.archive,x.dest))
