"""One explicitly reviewed, bounded operator calibration action; no retries."""
import json,os,subprocess,sys,time,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json');sys.path.insert(0,str(ROOT))
from rental.guest_remote import remote
arm=sys.argv[1];target=json.loads(Path(sys.argv[2][1:]).read_text() if sys.argv[2].startswith('@') else sys.argv[2]);assert arm in ('arm-003','arm-004','arm-008','arm-009')
observed=json.loads((OUT/(arm+'-latest.json')).read_text())
op=str(uuid.uuid4());payload={'id':op,'arm':arm,'target':target,'expected':observed['status']['joints'],'deadline':time.time()+65,'precision':len(sys.argv)>3 and sys.argv[3]=='precision'}
code=r'''import sys,json,os,time,signal,hashlib
from pathlib import Path
payload=PAYLOAD
root=Path('/var/lib/armfarm/stations/armfarm');c=json.loads((root/'settings.json').read_text());assert c['designation']==payload['arm']
w=root/c['workspace'];sys.path[:0]=[str(w),str(w/'tools'),'/opt/armfarm'];os.chdir(w)
os.environ['ARMFARM_RECORDING_SOCKET']='/run/armfarm-recording-armfarm/control.sock';os.environ['ARMFARM_SERIAL_PORT']='/run/armfarm-recording-armfarm/serial'
import robot_resources as r,calibrate_workspace as cw,recording
from pens.station import preflight
result_dir=root/'state/sorting-physical-20261118';result_dir.mkdir(exist_ok=True)
receipt=result_dir/(payload['id']+'.json');started=result_dir/(payload['id']+'.started')
assert not receipt.exists() and not started.exists(),'Operation was already issued'
stamp=(root/'settings.json').read_bytes();pause=(root/'state/PAUSED').stat().st_mtime_ns
def check():
 assert time.time()<payload['deadline'],'Operator action deadline expired'
 assert (root/'settings.json').read_bytes()==stamp and (root/'state/PAUSED').stat().st_mtime_ns==pause,'Station configuration changed'
 v=recording.request('status');s=v['latest'];assert not s.get('missing_ids') and s['fault_bits']==[0]*6 and s['mode']==[0]*6,s
 assert 0<=time.monotonic()-s['t_mono']<=.5,'Stale feedback'
def stop(signum,frame):raise TimeoutError('Bounded operator action interrupted')
signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
signal.signal(signal.SIGALRM,stop);signal.alarm(max(1,int(payload['deadline']-time.time())))
check();p=preflight();assert p['paused'] and p['phase']=='paused' and not p['recording'].get('recording') and not p['recording'].get('pen_context')
v={'operation':payload['id'],'target':payload['target'],'started':time.time(),'success':False}
recorded=False
try:
 with r.hardware() as bus:
  check();q=bus.sync_read('Present_Position')
  assert all(abs(q[j]-payload['expected'][j])<2 for j in q),'Arm moved since reviewed camera/state snapshot'
  started.write_text(json.dumps(payload));v['before']=r.state(bus)
  v['episode']=recording.start_recording('Operator setup: bounded parking and calibration check');recorded=True
  # Hold every current encoder target before and after torque enable.
  raw=bus.sync_read('Present_Position',normalize=False);torque=bus.sync_read('Torque_Enable',normalize=False)
  disabled=[j for j in raw if not torque[j]]
  for j in raw:
   assert bus.calibration[j].range_min<=raw[j]<=bus.calibration[j].range_max and not cw.fault_bits(bus,j)
  if disabled:
   held={j:raw[j] for j in disabled};bus.sync_write('Goal_Position',held,normalize=False)
   for j in disabled:check();cw.write_register(bus,'Torque_Enable',j,1)
   bus.sync_write('Goal_Position',held,normalize=False);time.sleep(.25);check()
  if payload['target']:
   # At most 8 degrees/s peak; requests remain constrained by the installed limits.
   seconds=max(5.,max(1.5*abs(payload['target'][j]-q[j])/(20 if j=='gripper' else 5) for j in payload['target']))
   assert seconds<=40,'Split the reviewed move into smaller steps'
   target=payload['target'];cw.validate_target(target,bus.calibration);r.validate_operating_target(target)
   start=bus.sync_read('Present_Position',list(target));began=time.monotonic();trim=dict.fromkeys(target,0.)
   try:
    while True:
     check();f=min((time.monotonic()-began)/seconds,1.);alpha=f*f*(3-2*f)
     goal={j:start[j]+alpha*(target[j]-start[j])+trim[j] for j in target}
     cw.validate_target(goal,bus.calibration);r.validate_operating_target(goal)
     actual=bus.sync_read('Present_Position',list(target))
     assert all(abs(actual[j]-goal[j])<=9 for j in target if j!='gripper'),'Tracking gap over 9 degrees'
     bus.sync_write('Goal_Position',goal)
     if f==1:
      errors={j:target[j]-actual[j] for j in target}
      if all(abs(e)<=(3 if j!='gripper' else 4) for j,e in errors.items()):break
      for j,e in errors.items():
       if j!='gripper':trim[j]=max(-3.,min(3.,trim[j]+max(-.15,min(.15,e*.1))))
     assert time.monotonic()-began<=seconds+4,'Target did not settle within tolerance'
     time.sleep(.05)
    v['move']={'target':target,'measured':actual,'trim_degrees':trim,'elapsed_s':time.monotonic()-began}
    if payload['precision']:
     check();v['precision']=r.settle_position(bus,target);check()
     assert v['precision'].get('reached') is True,v['precision']
   except BaseException:
    hold=bus.sync_read('Present_Position',list(target));cw.validate_target(hold,bus.calibration)
    bus.sync_write('Goal_Position',hold)
    raise
  time.sleep(1);check();v['after']=r.state(bus);v['success']=True
except Exception as e:
 v['error']=str(e)
 try:v['feedback_after_error']=recording.request('status')['latest']
 except Exception:pass
finally:
 if recorded:
  try:v['recording_closed']=recording.stop_recording(v['success'],'Operator setup check; camera verification is separate. '+v.get('error',''))
  except Exception as e:v['recording_close_error']=str(e);v['success']=False
 v['ended']=time.time();receipt.write_text(json.dumps(v,indent=2))
print(json.dumps(v))
'''.replace('PAYLOAD',ascii(payload))
wrapped="import subprocess,json;r=subprocess.run(['/opt/armfarm/venv/bin/python','-c',"+ascii(code)+"],capture_output=True,text=True,timeout=75);print(json.dumps({'exit':r.returncode,'out':r.stdout,'err':r.stderr}))"
(OUT/(arm+'-'+op+'-request.json')).write_text(json.dumps(payload,indent=2))
try:
 result=remote(arm,wrapped,timeout=90,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf')
except Exception as e:result={'outcome_unknown':True,'error':str(e),'operation':op}
(OUT/(arm+'-'+op+'-result.json')).write_text(json.dumps(result,indent=2))
try:
 v=json.loads(result['out']);print(json.dumps({k:v.get(k) for k in ('operation','success','error','move')}));print(json.dumps({'after':v.get('after',{}).get('joints')}))
except Exception:print(json.dumps(result))
