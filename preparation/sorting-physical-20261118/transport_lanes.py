"""Isolate sorting stations onto independent pinned SSH transport connections."""
import sys,json,subprocess,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path[:0]=[str(ROOT),str(ROOT/'validation/availability-20261105')]
os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from ops import gateway
from rental.guest_remote import remote
ports={f'arm-{n:03}':22300+n for n in (3,4,8,9)}
if sys.argv[1]=='prepare':
 code=r'''import json,subprocess,shutil,os,signal
from pathlib import Path
ports=PORTS;root=Path('/etc/armfarm-rental-public-relay');backup=Path('/var/backups/armfarm-sorting-20261118');backup.mkdir(exist_ok=True)
for name in ('sshd_config','authorized_keys'):
 p=root/name;b=backup/(name+'-before-independent-lanes')
 if not b.exists():shutil.copy2(p,b)
 source=p.read_text()
 if name=='sshd_config':
  lines=source.splitlines()
  for i,line in enumerate(lines):
   if line.startswith('PermitListen '):lines[i]=line+''.join(' 0.0.0.0:'+str(v) for v in ports.values() if '0.0.0.0:'+str(v) not in line)
  source='\n'.join(lines)+'\n'
 else:
  lines=source.splitlines();assert len(lines)==1
  for v in ports.values():
   option='permitlisten="0.0.0.0:'+str(v)+'"'
   if option not in source:source=option+','+source
 tmp=p.with_suffix('.lane-new');tmp.write_text(source);tmp.chmod(p.stat().st_mode & 0o777);tmp.replace(p)
subprocess.run(['/usr/sbin/sshd','-t','-f',str(root/'sshd_config')],check=True)
pid=int(subprocess.check_output(['systemctl','show','-p','MainPID','--value','armfarm-rental-public-relay']));os.kill(pid,signal.SIGHUP)
for port in ports.values():subprocess.run(['ufw','allow',str(port)+'/tcp','comment','ArmFarm pinned per-station transport'],capture_output=True,check=True)
print(json.dumps({'ports_allowed':list(ports.values()),'existing_connections_preserved':True}))'''.replace('PORTS',ascii(ports))
 p=subprocess.run(['ssh','-F',str(ROOT/'.armfarm/public-relay-admin.conf'),'rental-public-vps','sudo python3 -'],input=code,capture_output=True,text=True,timeout=30)
 assert p.returncode==0,p.stderr
 print(p.stdout)
 code=r'''import json,subprocess
from pathlib import Path
ports=PORTS;root=Path('/etc/armfarm-rental-public-relay');base=root.joinpath('client.conf').read_text()
base='\n'.join(line for line in base.splitlines() if not line.strip().startswith('RemoteForward '))+'\n'
unit=Path('/etc/systemd/system/armfarm-rental-public-relay.service').read_text();result={}
for arm,port in ports.items():
 p=root/(arm+'.conf');p.write_text(base+'    RemoteForward 0.0.0.0:'+str(port)+' 127.0.0.1:2230\n');p.chmod(0o644)
 name='armfarm-rental-transport-lane-'+arm+'.service';text=unit.replace(str(root/'client.conf'),str(p)).replace('Outbound ordinary SSH relay for rental admission','Independent transport relay for '+arm)
 Path('/etc/systemd/system',name).write_text(text)
subprocess.run(['systemctl','daemon-reload'],check=True)
for arm in ports:
 name='armfarm-rental-transport-lane-'+arm+'.service';subprocess.run(['systemctl','enable','--now',name],capture_output=True,check=True)
 result[arm]=subprocess.check_output(['systemctl','is-active',name],text=True).strip()
print(json.dumps(result))'''.replace('PORTS',ascii(ports))
 v=gateway(code,timeout=35);(OUT/'independent-lanes-prepared.json').write_text(json.dumps(v,indent=2));print(json.dumps(v))
else:
 arm=sys.argv[1];port=ports[arm]
 code=r'''import json,subprocess,shutil,re,time
from pathlib import Path
p=Path('/etc/armfarm-rental-transport/client.conf');backup=Path('/var/backups/armfarm-sorting-20261118/transport-before-independent-lane.conf')
if not backup.exists():shutil.copy2(p,backup)
source=p.read_text();assert re.search(r'^\s*Port\s+2230\s*$',source,re.M),'Unexpected endpoint; inspect before changing'
source=re.sub(r'^(\s*Port\s+)2230\s*$',lambda m:m.group(1)+str(PORT),source,flags=re.M)
if 'IPQoS ' not in source:source='IPQoS none\n'+source
tmp=p.with_suffix('.lane-new');tmp.write_text(source);tmp.chmod(p.stat().st_mode & 0o777);tmp.replace(p)
receipt={'public_port':PORT,'changed_at':time.time()};Path('/var/lib/armfarm/stations/armfarm/state/independent-transport-lane.json').write_text(json.dumps(receipt))
subprocess.run(['systemd-run','--unit=sorting-lane-activate','--on-active=3s','/bin/systemctl','restart','armfarm-rental-transport.service'],capture_output=True,check=True)
print(json.dumps(receipt))'''.replace('PORT',str(port))
 v=remote(arm,code,timeout=25,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf');(OUT/(arm+'-lane.json')).write_text(json.dumps(v,indent=2));print(json.dumps(v))
