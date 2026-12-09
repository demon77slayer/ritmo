"""Private LAN preview of the full guest client. No accounts, DB, uploads, or public deployment.
Run from a trusted private network with fictitious data only; never forward a port.
"""
from pathlib import Path
import importlib.util, ipaddress, mimetypes, secrets, socket, tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, unquote
import shutil
ROOT=Path(__file__).resolve().parent
NETWORKS=tuple(ipaddress.ip_network(n) for n in ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16'))
def private_ipv4(value):
    try:
        a=ipaddress.IPv4Address(value)
        return any(a in n for n in NETWORKS)
    except (ValueError,TypeError):return False

def prepare_guest(dest):
    spec=importlib.util.spec_from_file_location('prepare_mobile',ROOT/'nativo39/preparar.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);out=m.build(dest)
    p=out/'cuenta30.js';s=p.read_text(encoding='utf-8').replace('Modo invitado · abre ABRIR_WINDOWS.bat para usar cuentas','Prueba móvil privada · sin cuenta').replace('Beta nativa local. Las cuentas y la sincronización aún no están disponibles en este cliente.','Prueba móvil privada: los datos de ejemplo se guardan en este navegador. Cuentas y sincronización desactivadas.');p.write_text(s,encoding='utf-8')
    for name in ('ABRIR_RITMO.html','index.html'):
        p=out/name;s=p.read_text(encoding='utf-8').replace('Beta nativa local, sin cuenta','Prueba móvil privada, sin cuenta').replace('<link rel="manifest" href="manifest.webmanifest">','');p.write_text(s,encoding='utf-8')
    return out

def handler_factory(root, token, host, port):
    root=Path(root).resolve(); allowed={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and not p.is_symlink()}; prefix='/'+token+'/'
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):self.serve_asset(False)
        def do_HEAD(self):self.serve_asset(True)
        def do_POST(self):self.send_error(405)
        do_PUT=do_DELETE=do_PATCH=do_POST
        def serve_asset(self,head):
            if self.headers.get('Host')!=f'{host}:{port}' or not (private_ipv4(self.client_address[0]) or host=='127.0.0.1' and self.client_address[0]=='127.0.0.1'):
                self.send_error(403);return
            try:path=unquote(urlsplit(self.path).path,errors='strict')
            except (ValueError,UnicodeError):self.send_error(400);return
            if not path.startswith(prefix):self.send_error(404);return
            rel=path[len(prefix):] or 'index.html'
            if rel not in allowed or '\\' in rel or any(x in ('.','..','') for x in rel.split('/')):self.send_error(404);return
            p=root/rel
            if not p.is_file():self.send_error(404);return
            try:
                with p.open('rb') as f:
                    self.send_response(200)
                    self.send_header('Content-Type',{'.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.html':'text/html; charset=utf-8','.json':'application/json','.webmanifest':'application/manifest+json'}.get(p.suffix, mimetypes.guess_type(p.name)[0] or 'application/octet-stream'))
                    self.send_header('Content-Length',str(p.stat().st_size))
                    self.send_header('Cache-Control','no-store' if p.suffix in ('.html','.js','.css') else 'private, max-age=3600')
                    self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer')
                    self.send_header('Permissions-Policy','camera=(), microphone=(), geolocation=()')
                    self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' data: blob:; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
                    self.end_headers()
                    if not head:shutil.copyfileobj(f,self.wfile)
            except (BrokenPipeError,ConnectionResetError):pass
    return Handler

def local_choices():
    try:return sorted({x[4][0] for x in socket.getaddrinfo(socket.gethostname(),None,socket.AF_INET) if private_ipv4(x[4][0])})
    except OSError:return []

def main():
    print('RITMO MOBILE — prueba privada, datos ficticios. No publicar ni abrir puertos del router.')
    choices=local_choices()
    if len(choices)==1:ip=choices[0];print('Dirección local detectada:',ip)
    else:
        if choices:print('Direcciones detectadas:',', '.join(choices))
        ip=input('IPv4 privada del ordenador en la misma Wi-Fi (consulta ipconfig): ').strip()
    if not private_ipv4(ip):raise SystemExit('Se requiere una IPv4 privada de la red local (192.168.x.x, 10.x.x.x o 172.16–31.x.x).')
    port=8765;token=secrets.token_urlsafe(24)
    with tempfile.TemporaryDirectory(prefix='ritmo-mobile-') as td:
        root=prepare_guest(td)
        server=ThreadingHTTPServer((ip,port),handler_factory(root,token,ip,port));server.daemon_threads=True
        print('\nAbre esta dirección en Safari o Chrome del teléfono, conectado a la misma Wi-Fi privada:\n')
        print(f'http://{ip}:{port}/{token}/ABRIR_RITMO.html\n',flush=True)
        print('No compartas fuera de tu red. HTTP local: sin cuentas, pagos ni datos reales. Ctrl+C para terminar. Si la red/firewall no permite acceso, no lo desactives.',flush=True)
        try:server.serve_forever()
        except KeyboardInterrupt:pass
        finally:server.server_close()
if __name__=='__main__':main()
