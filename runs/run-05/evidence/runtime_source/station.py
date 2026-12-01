#!/usr/bin/env python3
"""Bounded, audited station operations over a dedicated forced-command SSH key.

Installed root-owned. No model runs here. Physical Python runs as the existing
armfarm user, under systemd's process-group supervision and the runner lock.
"""
import base64
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
import uuid

ROOT = Path('/var/lib/armfarm/stations/armfarm')
BASELINE = Path('/opt/armfarm/reset-baseline')
SERVICE = 'armfarm-agent@armfarm.service'
CONTEXT = Path('/run/armfarm-pen-context/armfarm.json')


def relay(op, **kwargs):
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
        s.settimeout(20); s.connect('/run/armfarm-recording-armfarm/control.sock')
        s.sendall((json.dumps({'op':op, **kwargs})+'\n').encode())
        result = json.loads(s.makefile('rb').readline())
    if not result.get('ok'): raise RuntimeError(result.get('error','Recorder request failed'))
    return result


def settings(): return json.loads((ROOT/'settings.json').read_text())


def sorting_readiness(config):
    if config['designation'] not in ('arm-003','arm-004','arm-008','arm-009'):
        return None
    path=ROOT/'state/sorting-readiness.json'
    try:
        value=json.loads(path.read_text())
        if value.get('physical_validated') is not True:
            return {**value,'physical_validated':False}
        workspace=ROOT/config['workspace']
        required={str(ROOT/'settings.json'),str(BASELINE/'manifest.json'),str(workspace/'robot_geometry.json')}
        if not required.issubset(value.get('input_hashes',{})):
            raise ValueError('Acceptance input hashes are incomplete')
        for name,digest in value['input_hashes'].items():
            p=Path(name)
            if not p.is_absolute() or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
                return {**value,'physical_validated':False,'error':'Accepted setup changed: '+name}
        import struct
        for role in ('top','wrist'):
            data=(Path('/dev/shm/so101_camd')/(role+'.frame')).read_bytes()
            size=struct.unpack('<I',data[4:8])[0];meta=json.loads(data[8:8+size])
            if data[:4]!=b'CMD1' or not 0<=time.monotonic()-meta['t_mono']<=.25:
                raise ValueError(role+' camera is stale')
        return value
    except (OSError,ValueError,KeyError,TypeError) as error:
        return {'physical_validated':False,'error':str(error)}


def finish_context(notes):
    """Keep identity bound until the recorder seals and drains this operation."""
    if not CONTEXT.exists(): return
    context=json.loads(CONTEXT.read_text())
    result=relay('finish_pen_operation',operation_id=context['operation_id'],notes=notes)
    CONTEXT.unlink(missing_ok=True)
    return result


def preflight():
    c = settings(); status = json.loads((ROOT/'state/status.json').read_text())
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from runner.commissioning import readiness_error
    manifest=Path('/opt/armfarm/reset-baseline/manifest.json')
    # Read/hash configuration first: slow storage must not age a motor sample
    # before it has even left this station.
    checked={'sorting_readiness':sorting_readiness(c),
             'calibration_error':readiness_error(ROOT/'settings.json',c),
             'settings_sha256':hashlib.sha256((ROOT/'settings.json').read_bytes()).hexdigest(),
             'baseline_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest() if manifest.exists() else None,
             'endpoint_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    recording=relay('status');home={}
    try:
        from runner.return_home import home_target
        workspace=(ROOT/c['workspace']).resolve()
        path=(workspace/c.get('assets',{}).get('home','home_pose.json')).resolve()
        if not path.is_relative_to(workspace):raise ValueError('Home outside workspace')
        target=home_target(path);latest=recording['latest'];cal=latest['calibration']
        measured={j:(latest['state_raw'][cal[j]['id']-1]-(cal[j]['range_min']+cal[j]['range_max'])/2)*360/4095 for j in target}
        home={'target':target,'measured':measured,'max_error_degrees':max(abs(target[j]-measured[j]) for j in target)}
    except Exception as error:home={'error':str(error)}
    return {'arm':c['designation'],'paused':(ROOT/'state/PAUSED').exists(),
            'phase':status.get('phase'),'task':c['task'], 'model':c['model'],
            'recording':recording, 'home':home, 'version':1, 'freshness_version':2,
            **checked}


def paths(req):
    run = str(uuid.UUID(req['run'])); agent = str(uuid.UUID(req['agent']))
    p = ROOT/'pen-workspaces'/run/agent
    return p, 'armfarm-pen-'+run[:8]+'-'+agent[:8]


def prepare(folder):
    if folder.exists(): return
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from runner import reset_agent
    import tempfile
    with (ROOT/'state/pen-prepare.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if folder.exists(): return
        manifest=reset_agent.baseline(BASELINE);c=settings();workspace=ROOT/c['workspace']
        kept=reset_agent.preserved(ROOT/'settings.json',c)
        folder.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='.prepare-',dir=folder.parent) as temporary:
            staged=Path(temporary)
            for source,files in ((BASELINE,manifest['files']),(workspace,kept)):
                for name,digest in files.items():
                    src=reset_agent.inside(source,name);dst=reset_agent.inside(staged,name)
                    if reset_agent.sha(src)!=digest: raise RuntimeError('Fresh workspace source changed: '+name)
                    if source==workspace and name in manifest['files'] and manifest['files'][name]!=digest:
                        raise RuntimeError('Hardware files must not override baseline code: '+name)
                    dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
            subprocess.run(['chown','-R','armfarm:armfarm',str(staged)],check=True)
            staged.rename(folder)


def isolated_command(folder, config, command, env):
    """Expose one agent's workspace and hardware interfaces, never earlier runs."""
    if not shutil.which('bwrap'):
        raise RuntimeError('Install bubblewrap before running isolated pen agents')
    args = ['bwrap', '--unshare-user', '--unshare-pid', '--unshare-ipc', '--unshare-net',
            '--die-with-parent', '--new-session', '--cap-drop', 'ALL', '--clearenv']
    for name in ('/usr', '/bin', '/sbin', '/lib', '/lib64', '/etc', '/opt'):
        if Path(name).exists(): args += ['--ro-bind', name, name]
    cpu = '/sys/devices/system/cpu'
    if Path(cpu).exists(): args += ['--ro-bind', cpu, cpu]
    runtime = '/run/armfarm-recording-armfarm'
    if not Path(runtime+'/agent.sock').exists():
        raise RuntimeError('Recorder freshness update required')
    args += ['--proc', '/proc', '--dev', '/dev', '--tmpfs', '/run', '--tmpfs', '/tmp',
             '--bind', str(folder), str(folder), '--bind', runtime, runtime,
             '--dev-bind', '/dev/pts', '/dev/pts']
    args += ['--ro-bind', runtime+'/agent.sock', runtime+'/control.sock']
    camera = config.get('recording', {}).get('cameras', '/dev/shm/so101_camd')
    if Path(camera).exists(): args += ['--ro-bind', camera, camera]
    aliases = {'/dev/ttyACM0', '/dev/serial/by-id/usb-1a86_USB_Single_Serial_5B61036318-if00'}
    device = config.get('recording', {}).get('device')
    if device and device.startswith('/dev/'): aliases.add(device)
    for alias in sorted(aliases): args += ['--dev-bind', runtime+'/serial', alias]
    scoped_env = dict(env, HOME=str(folder), TMPDIR='/tmp', PATH='/usr/local/bin:/usr/bin:/bin',
                      ARMFARM_ISOLATED='1', ARMFARM_MOTOR_CALIBRATION_SOURCE='motors',
                      ARMFARM_RECORDING_SOCKET=runtime+'/control.sock')
    scoped_env.pop('ARMFARM_MOTOR_CALIBRATION', None)
    scoped_env.pop('ARMFARM_MOTOR_CALIBRATION_DIR', None)
    for key, value in scoped_env.items(): args += ['--setenv', key, value]
    return args + ['--chdir', str(folder), '--'] + command


def analysis_command(folder, interpreter, code):
    """Pure computation: no network, host device or recorder socket mounts."""
    if not shutil.which('bwrap'):
        raise RuntimeError('Install bubblewrap before running isolated analysis')
    args=['bwrap','--unshare-all','--die-with-parent','--new-session','--cap-drop','ALL','--clearenv']
    for name in ('/usr','/bin','/sbin','/lib','/lib64','/etc','/opt'):
        if Path(name).exists():args+=['--ro-bind',name,name]
    args+=['--proc','/proc','--dev','/dev','--tmpfs','/run','--tmpfs','/tmp',
           '--bind',str(folder),str(folder),'--chdir',str(folder),
           '--setenv','HOME',str(folder),'--setenv','PATH','/usr/bin:/bin',
           '--setenv','PYTHONDONTWRITEBYTECODE','1','--setenv','PYTHONPATH',str(folder/'tools'),
           '--',interpreter,'-B','-c',code]
    return args


def operate(req):
    action = req['action']
    if action == 'status':
        c=settings();profile=json.loads((ROOT/c['workspace']/'robot_geometry.json').read_text())
        latest=relay('status').get('latest') or {}
        age=time.time()-latest.get('t_wall',0)
        if not 0<=age<=.5 or latest.get('missing_ids'):
            raise RuntimeError(f"{c['designation']}: Motor feedback is stale or incomplete "
                               f"(age={age:.3f}s, missing_ids={latest.get('missing_ids', [])})")
        joints={};limits={}
        for name,cal in latest['calibration'].items():
            if cal.get('drive_mode',0)!=0:raise ValueError('Unexpected motor normalization; review station profile')
            raw=latest['state_raw'][cal['id']-1];span=cal['range_max']-cal['range_min']
            if name=='gripper':joints[name]=(raw-cal['range_min'])*100/span;limits[name]=[0,100]
            else:
                joints[name]=(raw-(cal['range_min']+cal['range_max'])/2)*360/4095
                limits[name]=[-span*180/4095,span*180/4095]
            if name in profile.get('operating_limits_deg',{}):
                low,high=profile['operating_limits_deg'][name];limits[name]=[max(low,limits[name][0]),min(high,limits[name][1])]
        return {'arm':c['designation'],'time_unix':latest['t_wall'],'joints':joints,'limits':limits,
                'fault_bits':latest['fault_bits'],'torque':latest['torque'],'mode':latest['mode'],
                'units':{'arm':'degrees','gripper':'percent'},'frame':'base_link','motion_commanded':False}
    if action == 'preflight':
        # Recover an orphaned context before the worker inspects recorder state.
        if CONTEXT.exists():
            with (ROOT/'state/pen-operation.lock').open('a') as lock:
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                if CONTEXT.exists():
                    old=json.loads(CONTEXT.read_text())
                    try: os.kill(old['pid'],0)
                    except ProcessLookupError:
                        finish_context('Recovered orphaned pen operation; outcome unknown')
        return preflight()
    folder, unit = paths(req)
    expected=req.get('settings_sha256')
    if action!='cancel' and expected and expected!=hashlib.sha256((ROOT/'settings.json').read_bytes()).hexdigest():
        raise RuntimeError('Station configuration changed since this run started')
    cancelled=ROOT/'pen-cancellations'/str(uuid.UUID(req['run']))/str(uuid.UUID(req['agent']))
    if action == 'cancel':
        cancelled.parent.mkdir(parents=True,exist_ok=True);cancelled.touch()
        subprocess.run(['systemctl','stop',unit+'.service'],capture_output=True)
        return {'cancelled':True}
    if action == 'observe':
        role = req.get('role','top')
        if role not in ('top','wrist'): raise ValueError('Unknown camera')
        import struct
        raw=(Path('/dev/shm/so101_camd')/(role+'.frame')).read_bytes()
        if raw[:4]!=b'CMD1': raise RuntimeError('Invalid camera frame')
        length=struct.unpack('<I',raw[4:8])[0];meta=json.loads(raw[8:8+length])
        if time.monotonic()-meta['t_mono']>.5: raise RuntimeError('Camera frame is stale')
        data=raw[8+length:]
        return {'image':base64.b64encode(data).decode(),'mimeType':'image/jpeg','metadata':meta}
    if action == 'files':
        prepare(folder)
        name = req.get('path','TOOLS.md'); p = (folder/name).resolve()
        if not p.is_relative_to(folder.resolve()): raise ValueError('Path outside workspace')
        if p.is_dir(): return {'files':[str(x.relative_to(folder)) for x in p.iterdir()][:100]}
        offset=req.get('offset',0);limit=req.get('limit',8000)
        if type(offset) is not int or offset<0 or type(limit) is not int or not 1<=limit<=8000:
            raise ValueError('Use a nonnegative character offset and limit of 1–8000')
        if p.stat().st_size > 2000000: raise ValueError('File too large; write a smaller text result')
        content=p.read_text();end=offset+limit
        return {'text':content[offset:end], 'offset':offset, 'total_characters':len(content),
                'next_offset':end if end<len(content) else None}
    if action == 'analyze':
        code=req.get('code');seconds=req.get('timeout',20)
        if not isinstance(code,str) or len(code)>100000 or type(seconds) is not int or not 1<=seconds<=30:
            raise ValueError('Analysis requires code and a timeout of 1–30 seconds')
        prepare(folder)
        interpreter='/opt/armfarm/ik-venv/bin/python' if req.get('environment')=='ik' else '/opt/armfarm/venv/bin/python'
        command=['systemd-run','--quiet','--pipe','--wait','--collect','--uid=armfarm',
                 '-p','KillMode=control-group','-p',f'RuntimeMaxSec={seconds}',
                 '-p','TimeoutStopSec=2','-p','NoNewPrivileges=yes',
                 *analysis_command(folder,interpreter,code)]
        result=subprocess.run(command,capture_output=True,text=True,timeout=seconds+10)
        return {'exit_code':result.returncode,'output':result.stdout[-24000:],'error':result.stderr[-6000:],
                'motion_access':False,'network_access':False}
    if action != 'execute': raise ValueError('Unknown station action')
    if cancelled.exists(): raise RuntimeError('This run/agent has been cancelled')
    code = req['code']
    if not isinstance(code,str) or len(code)>100000: raise ValueError('Code too large')
    seconds = req.get('timeout',60)
    if type(seconds) is not int or not 1<=seconds<=120: raise ValueError('Timeout must be 1–120 seconds')
    op = str(uuid.UUID(req['operation']))
    prepare(folder)
    receipt = folder/(op+'.receipt.json')
    if receipt.exists(): return json.loads(receipt.read_text())
    with (ROOT/'state/pen-operation.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if (ROOT/'state/ssh-reserved.json').exists(): raise RuntimeError('Arm is reserved for SSH access')
        if receipt.exists(): return json.loads(receipt.read_text())
        if cancelled.exists(): raise RuntimeError('This run/agent has been cancelled')
        pending = folder/(op+'.started')
        if pending.exists(): raise RuntimeError('Previous execution outcome unknown; will not replay motion')
        if CONTEXT.exists():
            old=json.loads(CONTEXT.read_text())
            try: os.kill(old['pid'],0)
            except ProcessLookupError: finish_context('Recovered orphaned pen operation; outcome unknown')
            else: raise RuntimeError('Another pen context is still active')
        before = preflight()
        if before.get('sorting_readiness') is not None and not before['sorting_readiness'].get('physical_validated'):
            raise RuntimeError('Sorting physical acceptance is incomplete: '+before['sorting_readiness'].get('error','pending checks'))
        if before['recording'].get('freshness_version') != 2:
            raise RuntimeError('Recorder freshness update required')
        if before['recording'].get('pen_recording_version') != 1:
            raise RuntimeError('Recorder does not support pen provenance; update station first')
        if before['recording'].get('pen_operation_close_version') != 1:
            raise RuntimeError('Recorder needs atomic pen operation cleanup; update recorder first')
        if not before['paused'] or before['phase']!='paused': raise RuntimeError('Pause the ordinary station agent before using this arm')
        if before['recording'].get('recording'): raise RuntimeError('Finish the open recording first')
        was_active = subprocess.run(['systemctl','is-active','--quiet',SERVICE]).returncode==0
        subprocess.run(['systemctl','stop',SERVICE],check=True)
        try:
            with (ROOT/'state/runner.lock').open('a') as runner:
                fcntl.flock(runner,fcntl.LOCK_EX|fcntl.LOCK_NB)
                if not (ROOT/'state/PAUSED').exists(): raise RuntimeError('Station was resumed')
                pause_stamp = (ROOT/'state/PAUSED').stat().st_mtime_ns
                config_stamp = (ROOT/'settings.json').stat().st_mtime_ns
                journal=ROOT/'state/pen-episode-receipts.jsonl'
                journal_offset=journal.stat().st_size if journal.exists() else 0
                pending.write_text(json.dumps({'run':req['run'],'agent':req['agent'],'started':time.time()}))
                script = folder/(op+'.py'); script.write_text(code)
                c=settings(); runtime='/run/armfarm-recording-armfarm'
                ctx=dict(req.get('collection_context') or {})
                if ctx.get('operation_id')!=op or ctx.get('pen_run_id')!=req['run'] or ctx.get('pen_agent_id')!=req['agent']:
                    raise ValueError('Missing or mismatched trusted recording context')
                ctx.update(pid=os.getpid(),expires_at=time.time()+seconds+30,station_agent_id=c['agent_id'],
                    designation=c['designation'],script_sha256=hashlib.sha256(code.encode()).hexdigest())
                h=hashlib.sha256()
                for f in sorted((folder/'tools').rglob('*')):
                    if f.is_file() and not f.is_symlink():
                        h.update(str(f.relative_to(folder)).encode());h.update(hashlib.sha256(f.read_bytes()).digest())
                ctx['tools_sha256']=h.hexdigest()
                CONTEXT.parent.mkdir(mode=0o755,parents=True,exist_ok=True)
                temp=CONTEXT.with_suffix('.tmp');temp.write_text(json.dumps(ctx));temp.chmod(0o644);temp.replace(CONTEXT)
                if relay('status').get('pen_context',{}).get('operation_id')!=op:
                    raise RuntimeError('Recorder did not acknowledge pen context')
                env={'ARMFARM_SERIAL_PORT':runtime+'/serial','ARMFARM_RECORDING_SOCKET':runtime+'/control.sock',
                     'ARMFARM_ROBOT_ID':c['designation'],'PYTHONUNBUFFERED':'1'}
                args=['systemd-run','--quiet','--pipe','--wait','--collect','--unit',unit,'--uid=armfarm',
                      '-p','KillMode=control-group','-p',f'RuntimeMaxSec={seconds}',
                      '-p','TimeoutStopSec=5','-p','NoNewPrivileges=yes',
                      '-p','WorkingDirectory='+str(folder)]
                interpreter='/opt/armfarm/ik-venv/bin/python' if req.get('environment')=='ik' else '/opt/armfarm/venv/bin/python'
                args += isolated_command(folder,c,[interpreter,str(script)],env)
                output=folder/(op+'.log')
                with output.open('wb') as log:
                    process=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT)
                    started=time.monotonic()
                    while process.poll() is None:
                        if cancelled.exists() or not (ROOT/'state/PAUSED').exists() or (ROOT/'state/PAUSED').stat().st_mtime_ns!=pause_stamp or (ROOT/'settings.json').stat().st_mtime_ns!=config_stamp or time.monotonic()-started>seconds+10:
                            subprocess.run(['systemctl','stop',unit+'.service'],capture_output=True)
                            process.wait(timeout=10); break
                        time.sleep(.2)
                # Preserve incomplete episodes as unknown, never infer success.
                finish_context('Pen operation ended with recording open; outcome unverified')
                receipts=[]
                if journal.exists():
                    with journal.open() as stream:
                        stream.seek(journal_offset)
                        receipts=[json.loads(line) for line in stream if line.strip()]
                receipts=[x for x in receipts if x.get('operation_id')==op]
                output_text=output.read_text(errors='replace')
                health=relay('status').get('latest') or {}
                result={'episodes':receipts,'operation':op,'arm':c['designation'],'exit_code':process.returncode,
                        'cancelled':cancelled.exists(),
                        'seconds':time.monotonic()-started,'output':output_text[-8000:],
                        'output_truncated':len(output_text)>8000,'output_characters':len(output_text),
                        'log_path':output.name, 'fault_bits':health.get('fault_bits'),
                        'torque':health.get('torque'), 'freshness_version':2}
                receipt.write_text(json.dumps(result))
                return result
        finally:
            # A failed close retains its context for recovery instead of orphaning it.
            try: finish_context('Pen execution ended; outcome unverified')
            finally:
                if was_active: subprocess.run(['systemctl','start',SERVICE],check=True)


if __name__=='__main__':
    try:
        request=json.loads(sys.stdin.buffer.readline(200001))
        print(json.dumps({'ok':True,'result':operate(request)}))
    except Exception as error:
        print(json.dumps({'ok':False,'error':str(error)})); sys.exit(1)
