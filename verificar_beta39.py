"""Preflight: never prints secrets, never deploys. Environment variables only."""
import os,re,sys
from urllib.parse import urlsplit
from pathlib import Path

def check(env):
    out=[]
    domain=env.get('RITMO_DOMAIN',''); hostname=re.fullmatch(r'(?=.{1,253}$)(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,63}',domain or '')
    out.append(('Dominio real configurado',bool(hostname and not domain.endswith(('.invalid','.test','.example','.localhost')))))
    p,a,k,b=(env.get(i,'') for i in ('RITMO_PROXY_SECRET','RITMO_ADMIN_TOKEN','RITMO_DATA_KEY','RITMO_BACKUP_KEY'))
    out.append(('Secretos de proxy y administración distintos y de 32+ caracteres',len(p)>=32 and len(a)>=32 and p!=a))
    try:
        from cryptography.fernet import Fernet
        Fernet(k.encode());Fernet(b.encode());keys=k!=b and len({p,a,k,b})==4
    except Exception: keys=False
    out.append(('Claves de cifrado y respaldo válidas, distintas',keys))
    out.append(('Acceso privado configurado',bool(env.get('BETA_USER')) and bool(re.fullmatch(r'\$2[aby]\$\d{2}\$[./A-Za-z0-9]{53}',env.get('BETA_HASH','')))))
    out.append(('Proveedor de correo (opcional para código local)',bool(env.get('RITMO_SMTP_HOST') and env.get('RITMO_SMTP_FROM'))))
    return out
if __name__=='__main__':
    result=check(os.environ)
    for name,ok in result: print(('OK' if ok else 'PENDIENTE')+' · '+name)
    print('No valida DNS, TLS, auditoría, licencias, ni autoriza publicar. Solo configuración previa.')
    sys.exit(0 if all(x[1] for x in result[:4]) else 2)
