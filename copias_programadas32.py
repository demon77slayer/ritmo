"""One verified backup per interval, retention restricted to our own file names."""
import argparse, time, re
from pathlib import Path
from copia_servidor import backup

def run(folder, days=14):
    p=backup(folder); cutoff=time.time()-days*86400
    for f in Path(folder).iterdir():
        if f!=p and not f.is_symlink() and f.is_file() and re.fullmatch(r'ritmo-\d{8}-\d{6}-\d{6}\.sqlite3',f.name) and f.stat().st_mtime<cutoff:f.unlink()
    return p
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('folder');a.add_argument('--hours',type=int,default=24);a.add_argument('--days',type=int,default=14);a.add_argument('--once',action='store_true');x=a.parse_args()
    if not 1<=x.hours<=168 or not 1<=x.days<=365:a.error('Intervalo o retención no válidos')
    while True:
        print(run(x.folder,x.days),flush=True)
        if x.once:break
        time.sleep(x.hours*3600)
