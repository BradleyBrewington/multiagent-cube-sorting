"""Bounded diagnostic change to the dedicated station transport only."""
import json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
arm=sys.argv[1];assert arm in ('arm-003','arm-004','arm-008','arm-009')
code=r'''from pathlib import Path
import json,subprocess,time,hashlib
p=Path('/etc/armfarm-rental-transport/client.conf');s=p.read_text()
b=Path('/var/backups/armfarm-sorting-20261118/transport-client-before-qos.conf')
if not b.exists():b.write_bytes(p.read_bytes())
if not any(l.strip().lower().startswith('ipqos ') for l in s.splitlines()):
 p.write_text('IPQoS none\n'+s)
subprocess.run(['ssh','-G','-F',str(p),'rental-transport-gateway'],check=True,capture_output=True)
v={'changed_at':time.time(),'config_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'backup':str(b),'ipqos':'none','motion_commanded':False}
Path('/var/lib/armfarm/stations/armfarm/state/transport-qos-20261118.json').write_text(json.dumps(v))
subprocess.run(['systemd-run','--quiet','--unit=sorting-transport-refresh','--on-active=5s','/usr/bin/systemctl','restart','armfarm-rental-transport.service'],check=True,capture_output=True)
print(json.dumps(v),flush=True)
'''
cmd=['ssh','-F','none','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=60',
     '-o','ServerAliveInterval=15','-o','ServerAliveCountMax=6','-o','IdentitiesOnly=yes',
     '-o','HostKeyAlias='+arm+'.local','-o','UserKnownHostsFile='+str(ROOT/'.armfarm/rental-guest-known_hosts'),
     '-o','ProxyCommand=ssh -F '+(ROOT/'.armfarm/remote-inspect-ssh.conf').as_posix()+' -W 127.0.0.1:'+str(22000+int(arm[-3:]))+' protopi4',
     '-i',str(Path.home()/('.ssh/armfarm_'+arm+'_ed25519')),'-p',str(22000+int(arm[-3:])),'armfarm@127.0.0.1','sudo python3 -']
started=time.time()
try:
 p=subprocess.run(cmd,input=code,text=True,capture_output=True,timeout=170)
 v={'arm':arm,'exit':p.returncode,'out':p.stdout,'err':p.stderr,'seconds':time.time()-started}
except subprocess.TimeoutExpired as e:v={'arm':arm,'timeout':True,'seconds':time.time()-started}
(OUT/(arm+'-transport-qos.json')).write_text(json.dumps(v,indent=2));print(json.dumps(v))
