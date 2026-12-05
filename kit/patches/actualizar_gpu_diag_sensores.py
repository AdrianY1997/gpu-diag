#!/usr/bin/env python3
"""Patch GPU-Diag 2.1 in place; preserves the installed SSD configuration."""
import argparse
import os
from pathlib import Path
import shutil
import tempfile

MARKER = '# GPU_DIAG_LACT_MONITOR_V1'
MONITOR = '''# GPU_DIAG_LACT_MONITOR_V1
class LactMonitor:
    """Independent, read-only LACT sampling; never changes thermal guards."""
    def __init__(self, path, target):
        self.path = path
        self.stop_event = threading.Event()
        self.stats = {'status': 'RUNNING', 'samples': 0, 'errors': 0}
        self.thread = None
        fields = [read(target / k).removeprefix('0x').upper() for k in
                  ('vendor', 'device', 'subsystem_vendor', 'subsystem_device')]
        if not all(re.fullmatch(r'[0-9A-F]{4}', f) for f in fields):
            raise ValueError('Invalid PCI identifiers for LACT')
        self.gpu_id = f'{fields[0]}:{fields[1]}-{fields[2]}:{fields[3]}-{target.name}'
        self.stats['gpu_id'] = self.gpu_id

    def start(self):
        self.thread = threading.Thread(target=self.run, name='gpu-diag-lact', daemon=True)
        self.thread.start()

    def run(self):
        try:
            with self.path.open('w', encoding='utf-8') as f:
                f.write(f'GPU-Diag automatic LACT monitor | {self.gpu_id}\\n\\n')
                sync_file(f)
                lact = shutil.which('lact')
                if not lact:
                    f.write('[unavailable: lact not installed]\\n'); sync_file(f)
                    self.stats['status'] = 'UNAVAILABLE'; return
                while not self.stop_event.is_set():
                    begin = time.monotonic()
                    f.write(dt.datetime.now().astimezone().isoformat(timespec='seconds') + '\\n')
                    try:
                        p = sp.run([lact, 'cli', '--gpu-id=' + self.gpu_id, 'stats'],
                                   stdout=sp.PIPE, stderr=sp.STDOUT, timeout=10,
                                   stdin=sp.DEVNULL)
                        f.write(p.stdout.decode('utf-8', errors='replace'))
                        if p.returncode == 0:
                            self.stats['samples'] += 1
                        else:
                            self.stats['errors'] += 1
                            f.write(f'\\n[exit={p.returncode}]\\n')
                    except (OSError, sp.TimeoutExpired) as e:
                        self.stats['errors'] += 1
                        f.write(f'[LACT error: {e}]\\n')
                    f.write('\\n'); sync_file(f)
                    self.stop_event.wait(max(0, 1 - (time.monotonic() - begin)))
                f.write('\\n[monitor stopped]\\n'); sync_file(f)
            self.stats['status'] = ('COMPLETED' if self.stats['samples'] and not self.stats['errors']
                                    else 'COMPLETED_WITH_ERRORS' if self.stats['samples'] else 'NO_SAMPLES')
        except Exception as e:
            self.stats.update(status='ERROR', reason=repr(e))

    def close(self):
        self.stop_event.set()
        if self.thread and self.thread.ident is not None:
            self.thread.join()  # Finish/timeout the current LACT query before archiving.
        return dict(self.stats)

'''

def replace_once(src, old, new):
    if src.count(old) != 1:
        raise ValueError('Unexpected source; no changes applied. Missing/ambiguous anchor: ' + repr(old))
    return src.replace(old, new, 1)

def patch(src):
    if MARKER in src:
        return src
    src = replace_once(src, "VERSION = '2.1'", "import threading\n\nVERSION = '2.1.1'")
    src = replace_once(src, 'def archive_run(out):', MONITOR + 'def archive_run(out):')
    src = replace_once(src, '    logproc=None; logf=None; target=None; testproc=None',
        '    logproc=None; logf=None; target=None; testproc=None; lact_monitor=None\n'
        "    summary['lact_monitor']={'status':'NOT_STARTED'}")
    src = replace_once(src, "        target=chosen[0]; summary['target_pci']=target.name\n",
        "        target=chosen[0]; summary['target_pci']=target.name\n"
        "        try:\n"
        "            lact_monitor=LactMonitor(out/'sensors-lact.log', target)\n"
        "            lact_monitor.start()\n"
        "            print('Monitor LACT automatico iniciado.', flush=True)\n"
        "        except Exception as e:\n"
        "            summary['lact_monitor']={'status':'ERROR','reason':repr(e)}\n"
        "            print(f'Monitor LACT no disponible: {e}', file=sys.stderr)\n")
    src = replace_once(src, "        summary['end_utc']=now(); js(out/'summary.json',summary)",
        "        if lact_monitor is not None:\n"
        "            summary['lact_monitor']=lact_monitor.close()\n"
        "        if not (out/'sensors-lact.log').exists():\n"
        "            save(out/'sensors-lact.log', 'LACT monitor: '+str(summary['lact_monitor'])+'\\n')\n"
        "        summary['end_utc']=now(); js(out/'summary.json',summary)")
    compile(src, 'diagnostico.py', 'exec')
    return src

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('path', nargs='?', default='/opt/gpu-diag/GPU-DIAG/diagnostico.py')
    a=ap.parse_args()
    path=Path(a.path).resolve(strict=True)
    original=path.read_text(encoding='utf-8')
    updated=patch(original)
    if updated == original:
        print('El parche ya esta instalado.'); return
    backup=path.with_name(path.name+'.pre-lact.bak')
    if backup.exists():
        raise SystemExit(f'Backup ya existe; no se sobrescribe: {backup}')
    shutil.copy2(path, backup)
    st=path.stat()
    tmp=None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as f:
            tmp=Path(f.name); f.write(updated); f.flush(); os.fsync(f.fileno())
        os.chown(tmp, st.st_uid, st.st_gid)
        os.chmod(tmp, st.st_mode & 0o7777)
        os.replace(tmp, path)
    finally:
        if tmp is not None and tmp.exists(): tmp.unlink()
    print(f'Actualizado: {path}\nBackup: {backup}\nGPU-Diag 2.1.1 - LACT integrado')

if __name__=='__main__': main()
