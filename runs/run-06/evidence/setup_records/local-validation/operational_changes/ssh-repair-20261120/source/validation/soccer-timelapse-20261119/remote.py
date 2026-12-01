import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def remote(code,timeout=90):
 # Resolve on the operator host before forwarding: gateway mDNS can stall the
 # SSH banner handshake. The original host-key pin still authenticates the Pi.
 target='soccer-pi.local'
 try:
  resolved=subprocess.run([sys.executable,'-c',"import socket;print(socket.gethostbyname('soccer-pi.local'))"],capture_output=True,text=True,timeout=3)
  if resolved.returncode==0:
   import ipaddress
   target=str(ipaddress.IPv4Address(resolved.stdout.strip()))
 except (subprocess.TimeoutExpired,ValueError):pass
 command=['ssh','-o','BatchMode=yes','-o','IPQoS=none','-o','StrictHostKeyChecking=yes','-o','HostKeyAlias=soccer-pi.local','-o','ConnectTimeout=20','-o','ServerAliveInterval=15','-o','ServerAliveCountMax=3','-o','ProxyCommand=ssh -F '+(ROOT/'.armfarm/remote-inspect-ssh.conf').as_posix()+' -W '+target+':22 protopi4','pi@'+target,'sudo python3 -']
 p=subprocess.run(command,input=code,text=True,capture_output=True,timeout=timeout)
 if p.returncode:raise RuntimeError(p.stderr[-2000:])
 return json.loads(p.stdout)
if __name__=='__main__':print(json.dumps(remote(Path(sys.argv[1]).read_text()),indent=2))
