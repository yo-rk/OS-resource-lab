"""One launcher, two managed child services during development; one in production."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dev', action='store_true')
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int)
    parser.add_argument('--strictPort', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not args.dev and not (ROOT/'dist/index.html').exists():
        sys.exit('Frontend not built. Run npm ci and npm run build first.')
    children = []
    try:
        backend_port = 8000 if args.dev else (args.port or 8000)
        local_python = ROOT / '.venv' / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
        python = str(local_python) if local_python.exists() else sys.executable
        children.append(subprocess.Popen([python, '-m', 'uvicorn', 'backend.app:app', '--host', args.host, '--port', str(backend_port)], cwd=ROOT))
        port = (args.port or int(os.environ.get('PORT', '5173'))) if args.dev else backend_port
        if args.dev:
            children.append(subprocess.Popen([shutil.which('node') or 'node',str(ROOT/'node_modules/vite/bin/vite.js'),'--config','frontend/vite.config.ts','--host',args.host,'--port',str(port),'--strictPort'], cwd=ROOT))
        url = f'http://127.0.0.1:{port}'
        for _ in range(100):
            if any(p.poll() is not None for p in children):
                raise RuntimeError('A service stopped during startup. Check the errors above and port availability.')
            try:
                with urllib.request.urlopen(url + '/api/health', timeout=1) as response:
                    if response.status == 200: break
            except Exception: time.sleep(.1)
        else: raise RuntimeError('Application readiness check timed out.')
        print(f'OS Resource Lab: {url}\nPress Ctrl+C to stop all services.', flush=True)
        if not args.no_browser: webbrowser.open(url)
        while all(p.poll() is None for p in children): time.sleep(.5)
    except KeyboardInterrupt: pass
    finally:
        for p in children:
            if p.poll() is None: p.terminate()
        for p in children:
            try: p.wait(timeout=5)
            except subprocess.TimeoutExpired: p.kill(); p.wait()

if __name__ == '__main__': main()
