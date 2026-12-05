#!/usr/bin/env python3
"""Read-only hardware configuration diagnostics. Writes reports only to USB and temporary files."""
import xml.etree.ElementTree as ET
import fcntl, pty, termios, argparse, csv, datetime as dt, hashlib, json, os, pathlib as P, re, shutil, signal, subprocess as sp, sys, tarfile, tempfile, time, zipfile

VERSION = '2.0'
BASE = P.Path(__file__).resolve().parent
LIMITS = {1: 85, 2: 100, 3: 95}
NVIDIA_LIMITS = {1: 80, 2: 95, 3: 90}
VENDORS = {'0x1002':'AMD','0x10de':'NVIDIA'}  # conservative edge, junction, memory thresholds (C)
SYS_FIELDS = '''vendor device subsystem_vendor subsystem_device revision class boot_vga current_link_speed current_link_width max_link_speed max_link_width vbios_version product_name product_number serial_number unique_id mem_info_vram_total mem_info_vram_used mem_info_vis_vram_total mem_info_vis_vram_used mem_info_gtt_total mem_info_gtt_used gpu_busy_percent mem_busy_percent power_dpm_force_performance_level power_dpm_state pp_dpm_sclk pp_dpm_mclk pp_dpm_pcie pp_od_clk_voltage pp_power_profile_mode ras/features pcie_replay_count'''.split()
# Explicit safe allowlist: never read reset-triggering debugfs files.
DEBUG_FIELDS = ['amdgpu_firmware_info','amdgpu_pm_info','amdgpu_gca_config','amdgpu_vram_mm','amdgpu_gtt_mm']
KERNEL_RE = re.compile(r'amdgpu|nvidia|nouveau|NVRM|Xid|drm|pcie|aer:|ring .*timeout|gpu reset|gpu fault|vm fault|device lost|hardware error|mce:', re.I)

def now(): return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
def read(p):
    try: return p.read_text(errors='replace').strip()
    except OSError: return ''
def integer(p):
    try: return int(read(p))
    except ValueError: return None

def sync_file(f):
    f.flush(); os.fsync(f.fileno())

def save(path, data):
    with path.open('w', encoding='utf-8') as f:
        f.write(data); sync_file(f)

def js(path, value): save(path, json.dumps(value, indent=2, ensure_ascii=False)+'\n')

def command(path, args, timeout=15, env=None):
    with path.open('wb') as f:
        f.write(('$ '+ ' '.join(map(str,args))+'\n').encode()); f.flush()
        try:
            p=sp.run(args, stdout=f, stderr=sp.STDOUT, timeout=timeout, env=env)
            f.write(f'\n[exit={p.returncode}]\n'.encode())
        except (OSError, sp.TimeoutExpired) as e: f.write(f'\n[unavailable/timeout: {e}]\n'.encode())
        sync_file(f)

def kill(p, sig=signal.SIGINT):
    if p and p.poll() is None:
        try: os.killpg(p.pid, sig)
        except ProcessLookupError: return
        try: p.wait(timeout=8)
        except sp.TimeoutExpired:
            try: os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError: pass
            try: p.wait(timeout=3)
            except sp.TimeoutExpired: pass

def terminal_setup():
    os.setsid()
    fcntl.ioctl(0,termios.TIOCSCTTY,0)

def drain_pty(fd, out):
    while True:
        try: chunk=os.read(fd,65536)
        except (BlockingIOError,OSError): break
        if not chunk: break
        out.write(chunk)
    os.fsync(out.fileno())

def clean_terminal(txt):
    return re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]','',txt).replace('\r','\n')

def gpu_devices():
    return sorted(p for p in P.Path('/sys/bus/pci/devices').glob('*') if read(p/'class').startswith('0x03'))

def snapshot(p, folder):
    folder.mkdir(exist_ok=True)
    js(folder/'sysfs.json', {k: read(p/k) for k in SYS_FIELDS if (p/k).exists()})
    command(folder/'pci.txt',['lspci','-Dnnvv','-s',p.name])
    h={}
    for hw in sorted((p/'hwmon').glob('hwmon*')):
        h[hw.name]={f.name:read(f) for f in hw.iterdir() if re.fullmatch(r'(temp\d+_(input|label|crit|emergency|max)|fan\d+_(input|max|min|target)|pwm\d+(_enable)?|power\d+_(average|input|cap|cap_max|cap_min)|in\d+_(input|label)|freq\d+_(input|label)|name)',f.name)}
    js(folder/'hwmon.json',h)
    driver=p/'driver'; save(folder/'driver.txt',str(driver.resolve()) if driver.exists() else 'unbound')
    for name in ['pp_table','gpu_metrics']:
        src=p/name
        if src.exists(): binary_read(src, folder/(name+'.bin'))

def binary_read(src, dest):
    # Reading only, never enable PCI ROM or modify sysfs.
    try:
        with dest.open('wb') as f:
            proc=sp.run(['cat',str(src)],stdout=f,stderr=sp.PIPE,timeout=8)
            sync_file(f)
        if proc.returncode or not dest.stat().st_size:
            dest.unlink(missing_ok=True); save(dest.with_suffix('.error.txt'),proc.stderr.decode(errors='replace') or 'empty')
    except (OSError,sp.TimeoutExpired) as e:
        dest.unlink(missing_ok=True); save(dest.with_suffix('.error.txt'),str(e))

def debug_snapshot(p, folder, rom=False):
    for d in P.Path('/sys/kernel/debug/dri').glob('[0-9]*'):
        if p.name not in read(d/'name'): continue
        save(folder/'debugfs-device.txt',read(d/'name'))
        for name in DEBUG_FIELDS:
            if (d/name).exists(): command(folder/(name+'.txt'), ['cat',str(d/name)],timeout=8)
        if rom and (d/'amdgpu_vbios').exists():
            binary_read(d/'amdgpu_vbios',folder/'vbios.rom')
            f=folder/'vbios.rom'
            if f.exists(): js(folder/'vbios-info.json',{'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'rom_magic_55aa':f.read_bytes()[:2]==b'\x55\xaa'})
        return
    save(folder/'debugfs-unavailable.txt','No matching AMDGPU debugfs node. VBIOS may be unavailable.')

def amd_sensors(p):
    hw=next((h for h in sorted((p/'hwmon').glob('hwmon*')) if read(h/'name')=='amdgpu'),None)
    def scale(file, factor=1):
        n=integer(file); return None if n is None else n/factor
    s={f'temp{i}_C':None for i in (1,2,3)}
    if hw:
        mapping={'edge':1,'junction':2,'hotspot':2,'mem':3,'memory':3}
        labels=list(hw.glob('temp*_label'))
        for label in labels:
            index=mapping.get(read(label).lower())
            if index: s[f'temp{index}_C']=scale(label.with_name(label.name.replace('_label','_input')),1000)
        if not labels: s['temp1_C']=scale(hw/'temp1_input',1000)
    if hw:
        for k,n,factor in [('fan_rpm','fan1_input',1),('pwm','pwm1',1),('power_W','power1_average',1000000),('voltage_mV','in0_input',1),('core_MHz','freq1_input',1000000),('mem_MHz','freq2_input',1000000)]: s[k]=scale(hw/n,factor)
    else:
        for k in ['fan_rpm','pwm','power_W','voltage_mV','core_MHz','mem_MHz']: s[k]=None
    s.update(gpu_busy_pct=integer(p/'gpu_busy_percent'),mem_busy_pct=integer(p/'mem_busy_percent'),vram_used_bytes=integer(p/'mem_info_vram_used'),pcie_speed=read(p/'current_link_speed'),pcie_width=read(p/'current_link_width'))
    return s

def nvidia_xml(p):
    result=sp.run(['nvidia-smi','-i',p.name,'-q','-x'],capture_output=True,text=True,timeout=4,env={**os.environ,'LC_ALL':'C'})
    if result.returncode: raise RuntimeError('nvidia-smi: '+result.stderr.strip()[:500])
    root=ET.fromstring(result.stdout)
    gpus=root.findall('gpu')
    if len(gpus)!=1: raise RuntimeError('nvidia-smi did not return exactly one GPU')
    g=gpus[0]
    def bdf(value):
        m=re.fullmatch(r'([0-9a-f]+):([0-9a-f]+):([0-9a-f]+)\.([0-7])',value.lower())
        return tuple(int(x,16) for x in m.groups()) if m else None
    if bdf(g.findtext('pci/pci_bus_id',''))!=bdf(p.name): raise RuntimeError('nvidia-smi PCI identity mismatch')
    return g

def parse_nvidia(g):
    def value(*paths):
        for path in paths:
            raw=g.findtext(path,'').strip()
            m=re.match(r'^(-?\d+(?:\.\d+)?)\s*(?:[a-zA-Z%]+)?$',raw)
            if m: return float(m.group(1))
        return None
    used=value('fb_memory_usage/used')
    return {'temp1_C':value('temperature/gpu_temp'), 'temp2_C':value('temperature/gpu_temp_hotspot','temperature/hotspot_temp'), 'temp3_C':value('temperature/memory_temp','temperature/gpu_memory_temp'), 'fan_rpm':None,'fan_pct':value('fan_speed'),'power_W':value('gpu_power_readings/power_draw','gpu_power_readings/instant_power_draw','power_readings/power_draw','power_readings/instant_power_draw'), 'voltage_mV':value('voltage/graphics_volt'), 'core_MHz':value('clocks/graphics_clock'),'mem_MHz':value('clocks/mem_clock'),'gpu_busy_pct':value('utilization/gpu_util'),'mem_busy_pct':value('utilization/memory_util'),'vram_used_bytes':int(used*1048576) if used is not None else None,'pcie_speed':g.findtext('pci/pci_gpu_link_info/pcie_gen/current_link_gen',''),'pcie_width':g.findtext('pci/pci_gpu_link_info/link_widths/current_link_width','')}

def sensors(p):
    if read(p/'vendor')=='0x10de':
        try: return parse_nvidia(nvidia_xml(p))
        except (OSError,sp.TimeoutExpired,RuntimeError,ET.ParseError) as e:
            print('Error de telemetria NVIDIA: '+str(e),file=sys.stderr,flush=True)
            return {'temp1_C':None,'temp2_C':None,'temp3_C':None}
    return amd_sensors(p)

def vendor_snapshot(p,folder,rom=False):
    if read(p/'vendor')=='0x1002': debug_snapshot(p,folder,rom)
    else:
        command(folder/'nvidia-smi.txt',['nvidia-smi','-i',p.name,'-q'],timeout=15)
        command(folder/'nvidia-smi-xml.txt',['nvidia-smi','-i',p.name,'-q','-x'],timeout=15)
        if rom: save(folder/'vbios-readme.txt','VBIOS version in nvidia-smi; binary dump not supported by this kit. No NVFlash or ROM writes.')

def guard(s, required, limits=LIMITS):
    for i in required:
        t=s.get(f'temp{i}_C')
        if t is None or not (-10 < t < 150): return f'temperature sensor {i} missing/invalid'
    for i,limit in limits.items():
        t=s.get(f'temp{i}_C')
        if t is not None and t>=limit: return f'temp{i}={t:.1f}C reached {limit}C safety limit'
    return None

def archive_run(out):
    z=out.with_suffix('.zip'); tmp=out.with_suffix('.zip.part')
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as a:
        for p in sorted(out.rglob('*')):
            if p.is_file(): a.write(p,p.relative_to(out.parent))
    with tmp.open('rb') as f: os.fsync(f.fileno())
    tmp.replace(z); os.sync(); return z

def main():
    ap=argparse.ArgumentParser(description='AMD / NVIDIA GPU diagnostics (read-only configuration)')
    ap.add_argument('--card',help='physical label e.g. MSI-01')
    ap.add_argument('--mode',choices=['quick','standard','extended'],default='standard',help='inventory only / 2 VRAM cycles / 6 VRAM cycles')
    ap.add_argument('--pci',help='PCI BDF e.g. 0000:01:00.0; required if multiple AMD/NVIDIA GPUs')
    ap.add_argument('--allow-missing-thermal',action='store_true',help='explicit supervised consent if hotspot or memory sensor is unavailable')
    ap.add_argument('--note',default='',help='e.g. before maintenance or direct PCIe')
    a=ap.parse_args()
    if os.geteuid()!=0: ap.error('use sudo')
    if not a.card: a.card=input('Etiqueta fisica de la tarjeta (MSI-01 / RTX-01): ').strip()
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,40}',a.card): ap.error('invalid card label')
    # Ensure reports reside on the prepared USB, not the live RAM filesystem.
    root=BASE.parent
    if not (BASE/'tools'/'versions.json').is_file() or not (root/'REPORTS').is_dir() or not os.path.ismount(root): ap.error('run from mounted GPUDIAG USB root')
    if shutil.disk_usage(root).free<256*1024*1024: ap.error('need at least 256 MiB free on USB')
    stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    out=root/'REPORTS'/f'{a.card}_{stamp}'; out.mkdir()
    summary={'kit_version':VERSION,'label':a.card,'start_utc':now(),'mode':a.mode,'note':a.note,'status':'IN_PROGRESS','limits_C':None,'tests':[]}
    js(out/'summary.json',summary)
    shutil.copyfile(BASE/'tools'/'versions.json',out/'tools-versions.json')
    print(f'Guardando en {out}',flush=True)
    logproc=None; logf=None; target=None; testproc=None
    try:
        logf=(out/'kernel-live.log').open('wb',buffering=0)
        logproc=sp.Popen(['dmesg','--follow-new','--time-format','iso'],stdout=logf,stderr=sp.STDOUT,start_new_session=True)
        for filename,cmd in [('kernel-before.log',['dmesg','--time-format','iso']),('pci-all.txt',['lspci','-Dnnk']),('pci-tree.txt',['lspci','-tv']),('kernel-version.txt',['uname','-a']),('cpu.txt',['lscpu']),('memory.txt',['free','-h']),('modules.txt',['lsmod']),('amdgpu-module.txt',['modinfo','amdgpu']),('nvidia-module.txt',['modinfo','nvidia']),('nvidia-list.txt',['nvidia-smi','-L']),('nvidia-versions.txt',['nvidia-smi']),('kernel-cmdline.txt',['cat','/proc/cmdline']),('os.txt',['cat','/etc/os-release']),('packages.txt',['dpkg-query','-W','linux-firmware','libvulkan1','mesa-vulkan-drivers','libgl1-mesa-dri']),('vulkan.txt',['vulkaninfo','--summary'])]: command(out/filename,cmd)
        if not os.path.ismount('/sys/kernel/debug'):
            command(out/'debugfs-mount.txt',['mount','-t','debugfs','debugfs','/sys/kernel/debug'])
        devices=gpu_devices()
        summary['display_devices']=[{'pci':p.name,'vendor':read(p/'vendor'),'device':read(p/'device'),'subsystem_vendor':read(p/'subsystem_vendor'),'subsystem_device':read(p/'subsystem_device')} for p in devices]
        for p in devices: snapshot(p,out/('pci-'+p.name.replace(':','_')))
        targets=[p for p in devices if read(p/'vendor') in VENDORS]
        chosen=[p for p in targets if not a.pci or p.name==a.pci.lower()]
        if len(chosen)!=1:
            summary['status']='INCONCLUSIVE'; summary['reason']='Select exactly one AMD/NVIDIA display device. Use --pci BDF from pci-all.txt for inventory; preferably install only one test GPU.'; return
        target=chosen[0]; summary['target_pci']=target.name
        vendor=VENDORS[read(target/'vendor')]; summary['vendor']=vendor
        limits=LIMITS if vendor=='AMD' else NVIDIA_LIMITS
        summary['limits_C']=limits
        before=out/'target-before'; snapshot(target,before); vendor_snapshot(target,before,True)
        if a.mode=='quick': summary['status']='INVENTORY_ONLY'; return
        # Vulkan device isolation: do not stress multiple cards of the same vendor.
        if sum(read(p/'vendor')==read(target/'vendor') for p in targets)!=1:
            summary['status']='INCONCLUSIVE'; summary['reason']='Multiple GPUs of target vendor; remove/disable other same-vendor GPUs before stress.'; return
        expected_driver='amdgpu' if vendor=='AMD' else 'nvidia'
        if not (target/'driver').exists() or (target/'driver').resolve().name!=expected_driver:
            summary['status']='INCONCLUSIVE'; summary['reason']=f'{expected_driver} driver not bound; boot appropriate Live ISO in normal mode'; return
        if vendor=='AMD':
            icds=[P.Path('/usr/share/vulkan/icd.d/radeon_icd.x86_64.json'),P.Path('/usr/share/vulkan/icd.d/radeon_icd.json')]
        else:
            icds=[P.Path('/usr/share/vulkan/icd.d/nvidia_icd.json'),P.Path('/etc/vulkan/icd.d/nvidia_icd.json')]
        icd=next((p for p in icds if p.is_file()),None)
        if not icd:
            summary['status']='INCONCLUSIVE'; summary['reason']=f'{vendor} Vulkan ICD missing'; return
        s=sensors(target); required={1}|{i for i in (2,3) if s.get(f'temp{i}_C') is not None}
        # RX 5700 XT must expose junction temperature; for other models require it if present.
        if vendor=='AMD' and read(target/'device')=='0x731f': required.add(2)
        issue=guard(s,required,limits)
        if issue: summary['status']='SAFETY_STOP'; summary['reason']=issue; return
        summary['temperature_sensors_required']=sorted(required)
        missing=sorted({2,3}-required); summary['unavailable_thermal_sensors']=missing
        if missing:
            summary['warning']='Hotspot and/or VRAM temperature not available; thermal validation incomplete.'
            print('AVISO: faltan sensores hotspot y/o VRAM. No se puede validar esa temperatura. Supervisa la prueba fisicamente.',flush=True)
            if not a.allow_missing_thermal:
                if not sys.stdin.isatty() or input('Escribe SUPERVISAR para continuar con carga, o Enter para solo inventario: ').strip()!='SUPERVISAR':
                    summary['status']='INVENTORY_ONLY'; summary['reason']='Missing optional thermal sensors; load not authorized'; return
            summary['missing_thermal_consent']=True
        js(out/'summary.json',summary)
        user=os.environ.get('SUDO_USER','')
        if not user or user=='root': summary['status']='INCONCLUSIVE'; summary['reason']='Run sudo as normal Linux live user (not root shell)'; return
        meta=json.loads((BASE/'tools'/'versions.json').read_text(encoding='utf-8-sig'))
        source=BASE/'tools'/'memtest.tar.xz'
        if hashlib.sha256(source.read_bytes()).hexdigest().lower()!=meta['Memtest']['Sha256'].lower(): raise RuntimeError('memtest archive hash mismatch')
        env=os.environ.copy(); env.update(VK_DRIVER_FILES=str(icd),VK_ICD_FILENAMES=str(icd),LC_ALL='C')
        if vendor=='AMD': env['DRI_PRIME']='pci-'+target.name.replace(':','_').replace('.','_')+'!'
        else: env.pop('DRI_PRIME',None)
        keys=list(s)
        cycles=2 if a.mode=='standard' else 6
        with tempfile.TemporaryDirectory(prefix='gpu-diag-') as tmp, (out/'telemetry.csv').open('w',newline='',encoding='utf-8') as tf:
            tmp=P.Path(tmp); tmp.chmod(0o755); binary=tmp/'memtest_vulkan'
            with tarfile.open(source,'r:xz') as t:
                members=[m for m in t.getmembers() if m.isfile() and P.PurePosixPath(m.name).name=='memtest_vulkan']
                if len(members)!=1: raise RuntimeError('unexpected memtest archive contents')
                with t.extractfile(members[0]) as src,binary.open('wb') as dst: shutil.copyfileobj(src,dst)
            binary.chmod(0o755)
            command(out/'memtest-libraries.txt',['ldd',str(binary)])
            writer=csv.DictWriter(tf,fieldnames=['utc','elapsed_s','phase']+keys); writer.writeheader(); sync_file(tf)
            start=time.monotonic(); last_print=-30
            def sample(phase):
                nonlocal last_print
                val=sensors(target); elapsed=round(time.monotonic()-start,1)
                writer.writerow({'utc':now(),'elapsed_s':elapsed,'phase':phase,**{k:val.get(k) for k in keys}}); sync_file(tf)
                if elapsed-last_print>=15:
                    print(f'{phase} | {elapsed:.0f}s | edge={val["temp1_C"]}C hotspot={val["temp2_C"]}C VRAM={val["temp3_C"]}C',flush=True); last_print=elapsed
                return guard(val,required,limits)
            for _ in range(15):
                issue=sample('idle')
                if issue: summary['status']='SAFETY_STOP'; summary['reason']=issue; return
                time.sleep(1)
            for i in range(1,cycles+1):
                phase=f'vram-{i}'; log=out/(phase+'.log'); begin=time.monotonic(); stop=None
                print(f'Prueba VRAM {i}/{cycles}',flush=True)
                with log.open('wb',buffering=0) as f:
                    master,slave=pty.openpty()
                    os.set_blocking(master,False)
                    try:
                        testproc=sp.Popen(['runuser','-u',user,'--',str(binary)],env=env,stdin=slave,stdout=slave,stderr=slave,preexec_fn=terminal_setup)
                    finally:
                        os.close(slave)
                    try:
                        while testproc.poll() is None:
                            drain_pty(master,f)
                            issue=sample(phase)
                            if issue: stop='SAFETY_STOP: '+issue; break
                            # End older builds that run indefinitely, allow current 5-minute runs to exit.
                            if time.monotonic()-begin>=370: stop='TIME_LIMIT'; break
                            # Stop on explicit tool failures rather than continuing to stress bad VRAM.
                            with log.open('rb') as r:
                                r.seek(max(0,log.stat().st_size-65536)); tail=clean_terminal(r.read().decode(errors='replace'))
                            seen=re.findall(r'(?:Testing\s+\d+|test of\s+\d+)\s*:\s*Bus=0x([0-9a-f]+):([0-9a-f]+)(?:\.[0-7])?',tail,re.I)
                            b,d=target.name.split(':')[1:]; expected=(int(b,16),int(d.split('.')[0],16))
                            if any((int(bb,16),int(dd,16))!=expected for bb,dd in seen): stop='SAFETY_STOP: wrong Vulkan GPU'; break
                            if re.search(r'Error found\.|ERROR_DEVICE_LOST|testing FAILed|Runtime error:',tail,re.I): stop='TOOL_ERROR'; break
                            if time.monotonic()-begin>=270 and re.search(r'Standard 5-minute test PASSed!',tail,re.I): stop='STANDARD_PASS_MARKER'; break
                            time.sleep(1)
                    finally:
                        kill(testproc,signal.SIGKILL if stop and stop.startswith('SAFETY_STOP') else signal.SIGINT); drain_pty(master,f); os.close(master); os.fsync(f.fileno())
                    rc=testproc.poll(); testproc=None
                txt=clean_terminal(read(log)); elapsed=round(time.monotonic()-begin,1)
                # Match only actual selected/tested device lines, not the selection menu.
                selected=re.findall(r'(?:Testing\s+\d+|test of\s+\d+)\s*:\s*Bus=0x([0-9a-f]+):([0-9a-f]+)(?:\.[0-7])?',txt,re.I)
                b,d=target.name.split(':')[1:]; expected=(int(b,16),int(d.split('.')[0],16))
                identity=bool(selected) and all((int(b,16),int(d,16))==expected for b,d in selected)
                fail=bool(re.search(r'Error found\.|ERROR_DEVICE_LOST|testing FAILed|Runtime error:',txt,re.I))
                passed=bool(re.search(r'no any errors, testing PASSed|Standard 5-minute test PASSed!',txt,re.I))
                if stop and stop.startswith('SAFETY_STOP'): result='SAFETY_STOP'
                elif not identity: result='INCONCLUSIVE_DEVICE_ID'
                elif fail or stop=='TOOL_ERROR': result='TOOL_REPORTED_ERROR'
                elif passed and elapsed>=270 and (rc==0 or stop=='STANDARD_PASS_MARKER'): result='TOOL_REPORTED_PASS'
                else: result='INCONCLUSIVE'
                summary['tests'].append({'phase':phase,'elapsed_s':elapsed,'exit':rc,'stop':stop,'identity_confirmed':identity,'result':result})
                js(out/'summary.json',summary)
                if result!='TOOL_REPORTED_PASS': summary['status']=result; return
                for _ in range(10):
                    issue=sample('cooldown')
                    if issue: summary['status']='SAFETY_STOP'; summary['reason']=issue; return
                    time.sleep(1)
            summary['status']='VRAM_TESTS_COMPLETED'
        live=read(out/'kernel-live.log')
        if re.search(r'NVRM:.*Xid|ring .*timeout|GPU reset|GPU fault|VM fault|AER:.*(?:Uncorrected|Fatal)',live,re.I):
            summary['status']='KERNEL_ERRORS_REVIEW'; summary['reason']='Driver or PCIe errors observed during this run; manual review required.'
    except KeyboardInterrupt: summary['status']='USER_ABORTED'
    except Exception as e: summary['status']='INCONCLUSIVE'; summary['reason']=repr(e); print(repr(e),file=sys.stderr)
    finally:
        kill(testproc)
        if target:
            try:
                after=out/'target-after'; snapshot(target,after); vendor_snapshot(target,after)
            except Exception as e: summary['snapshot_after_error']=repr(e)
        command(out/'kernel-after.log',['dmesg','--time-format','iso'])
        kill(logproc,signal.SIGTERM)
        if logf: sync_file(logf); logf.close()
        save(out/'kernel-gpu-filtered.log','\n'.join(x for x in read(out/'kernel-after.log').splitlines() if KERNEL_RE.search(x))+'\n')
        summary['end_utc']=now(); js(out/'summary.json',summary)
        z=archive_run(out); print(f'\nEstado: {summary["status"]}\nEnvia: {z}\nApaga antes de cambiar GPU.',flush=True)

if __name__=='__main__': main()
