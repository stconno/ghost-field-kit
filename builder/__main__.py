"""Ghost Friends & Family 0.2 • offline build tools. No root access required."""
from pathlib import Path as P
import argparse, hashlib, json, os, secrets, shutil, subprocess, sys, uuid, zipfile, tempfile, platform, re
from http.server import BaseHTTPRequestHandler, HTTPServer
os.umask(0o077)
UI='Ghost_Field_Kit_V2_Matrix_AO_RF_Spectrum.html'
def check(ok,msg):
    if not ok: raise ValueError(msg)
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''): h.update(b)
    return h.hexdigest()
def manifest(root):
    return {str(p.relative_to(root)):digest(p) for p in files(root) if p!=root/'SHA256.json'}
def files(root):
    for p in sorted(root.rglob('*')):
        check(not p.is_symlink(),'Unresolved link '+str(p))
        if not p.is_dir():
            check(p.is_file(),'Special file '+str(p))
            yield p
def save(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(data if isinstance(data,str) else json.dumps(data,indent=2)+'\n')
def verify(root):
    check((root/'SHA256.json').is_file() and manifest(root)==json.loads((root/'SHA256.json').read_text()),'Missing or changed files')
def command(*cmd):
    try:
        r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,timeout=40)
        return r.stdout if not r.returncode else 'unavailable'
    except (OSError,subprocess.TimeoutExpired): return 'unavailable'
def capture(out):
    home=P.home()
    project=home/'Ghost-Field-Kit'
    src=project/'runtime'
    check(all((src/k).is_file() for k in ('ghost_web.py','ghost_api.py',UI)), 'Run capture on Master Ghost as ghost. Expected runtime files missing.')
    check(not out.is_relative_to(project.resolve()) and not out.is_relative_to(P('/mnt/ghost').resolve()),'Choose a separate output location')
    links=[]
    for base,dirs,names in os.walk(src):
        dirs[:]=[d for d in dirs if not d.startswith('.') and d.lower() not in ('memory','backups','logs','venv','__pycache__','history','uploads','private')]
        for n in names+dirs:
            p=P(base)/n
            rel=p.relative_to(src)
            if p.is_symlink():
                links.append(str(rel)); continue
            if not p.is_file() or p.suffix.lower() not in '.py .html .css .js .mjs .svg .woff .woff2 .pbf .wasm'.split(): continue
            if re.search(r'backup|\.bak|password|token|secret|credentials|chat_history|gps_track',n,re.I): continue
            dest=out/'runtime'/rel
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(p,dest)
    check(all((out/'runtime'/k).exists() for k in ('ghost_web.py','ghost_api.py',UI)),'Incomplete runtime')
    save(out/'dependencies.txt',command(str(home/'ghostenv/bin/python'),'-m','pip','list','--format=freeze'))
    save(out/'system-packages.txt',command('dpkg-query','-W'))
    save(out/'inventory.json',dict(machine=platform.machine(),python=platform.python_version(),linksSkipped=links,
        units=command('systemctl','list-unit-files','ghost*','--no-legend'),ssdMounted=os.path.ismount('/mnt/ghost'),
        assets=[(str(p),p.stat().st_size) for folder in (project/'models',P('/mnt/ghost')) if folder.is_dir() for p in folder.rglob('*') if p.suffix.lower() in ('.zim','.gguf','.pmtiles','.mbtiles') and p.is_file() and not p.is_symlink()]))
    save(out/'PRIVATE.txt','Private code review only. Source may contain secrets or personal details. No redistribution.\n')
def preview(out):
    from manual import dashboard
    with zipfile.ZipFile(sys.argv[0]) as z: html=dashboard(z,out)
    marker='<div style="position:fixed;right:8px;bottom:8px;background:#210b32;color:white;padding:6px;z-index:99999;pointer-events:none">OFFLINE PREVIEW · SIMULATED</div>'
    save(out/'matrix.html',html.replace('</body>',marker+'</body>') if '</body>' in html else html+marker)
def serve(root):
    verify(root)
    page=(root/'matrix.html').read_bytes()
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in ('/','/matrix'): return self.send_error(404)
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(page)))
            self.send_header('Content-Security-Policy',"default-src 'none'; connect-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:")
            self.end_headers()
            self.wfile.write(page)
    print('Preview only http://127.0.0.1:5099/matrix • Ctrl+C to close',flush=True)
    HTTPServer(('127.0.0.1',5099),Handler).serve_forever()
def stage(src,out):
    verify(src)
    check((src/'FAMILY-REVIEWED').read_text().strip()=='approved','Family review missing')
    tree=src/'rootfs'
    for name in ('home/ghost/Ghost-Field-Kit/runtime/ghost_api.py','home/ghost/Ghost-Field-Kit/runtime/ghost_web.py','home/ghost/Ghost-Field-Kit/runtime/'+UI,'home/ghost/llama.cpp/build/bin/llama-server','home/ghost/ghostenv/bin/python',*['etc/systemd/system/ghost-'+s+'.service' for s in ('web','api','model','nomad')]):
        check((tree/name).is_file(),'Missing '+name)
    for ext in ('gguf','zim','pmtiles'):
        check(any(p.is_file() and p.stat().st_size for p in tree.rglob('*.'+ext)),'Missing '+ext)
    for p in files(tree):
        rel=p.relative_to(tree)
        check(not re.search(r'(^|/)(\.ssh|\.env[^/]*|memory|history|logs|backups|system-connections|shadow|machine-id|ssh_host_.*)(/|$)|\.(sqlite3?|db|gpx|log)$',str(rel),re.I),'Private or per-device path '+str(rel))
        dst=out/'rootfs'/rel
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(p,dst)
        check(digest(dst)==digest(p),'Copy mismatch')
    r=out/'rootfs'
    (r/'home/ghost/Ghost-Field-Kit/memory').mkdir(parents=True,exist_ok=True)
    for s in ('web','api','model','nomad'):
        d=r/'etc/systemd/system/multi-user.target.wants'
        d.mkdir(exist_ok=True)
        os.link(d.parent/('ghost-'+s+'.service'),d/('ghost-'+s+'.service'))
    from network import network
    network(out)
    if (src/'Ghost.apk').is_file(): shutil.copyfile(src/'Ghost.apk',out/'Ghost.apk')
    verify(src)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['capture','preview','serve','verify','stage','guide','network'])
    parser.add_argument('path',nargs='?',type=P)
    parser.add_argument('output',nargs='?',type=P)
    a=parser.parse_args()
    if a.action=='guide':
        with zipfile.ZipFile(sys.argv[0]) as z: print(z.read('GUIDE.txt').decode())
        return
    if not a.path: parser.error('Specify a folder')
    if a.action=='serve': return serve(a.path)
    if a.action=='verify': verify(a.path); print('Checksums OK'); return
    if a.action=='stage' and not a.output: parser.error('stage REVIEWED_SOURCE NEW_FOLDER')
    dest=(a.output if a.action=='stage' else a.path).absolute()
    check(not dest.exists() and not dest.is_symlink(),'Destination exists. Choose a new folder.')
    if a.action=='stage': check(not dest.resolve().is_relative_to(a.path.resolve()),'Keep output separate')
    with tempfile.TemporaryDirectory(dir=dest.parent) as td:
        out=P(td)/'kit'
        out.mkdir()
        if a.action=='stage': stage(a.path,out)
        elif a.action=='network':
            from network import network
            network(out)
        elif a.action=='preview': preview(out)
        else: capture(out)
        save(out/'SHA256.json',manifest(out))
        verify(out)
        if a.action=='capture':
            archive=dest.with_suffix('.zip')
            check(archive!=dest and not archive.exists(),'Choose a new name without .zip')
            tmp=P(td)/'private.zip'
            with zipfile.ZipFile(tmp,'x',zipfile.ZIP_DEFLATED) as z:
                for p in files(out): z.write(p,str(p.relative_to(out)))
            with zipfile.ZipFile(tmp) as z: check(z.testzip() is None,'Archive error')
            os.link(tmp,archive)
            print('PRIVATE — inspect before sharing',archive)
        else:
            out.rename(dest)
            print('Verified',dest)
if __name__=='__main__':
    try: main()
    except (ValueError,OSError,zipfile.BadZipFile) as e: sys.exit('Stopped: '+str(e))
    except KeyboardInterrupt: pass
