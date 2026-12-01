import subprocess
from pathlib import Path
root=Path('C:/Users/bmbre/Downloads/ArmFarm-repeat4-2026-11-19');out=root/'stills';out.mkdir(exist_ok=True)
base=['ssh','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','HostKeyAlias=soccer-pi.local','-o','ConnectTimeout=10','-o','ProxyCommand=ssh -F C:/dev/ArmFarm_init/.armfarm/remote-inspect-ssh.conf -W %h:%p protopi4','pi@soccer-pi.local']
for n in (1,4200,4350,4500,8100):
 with (out/f'{n:08d}.jpg').open('wb') as f:subprocess.run(base+[f'cat /home/pi/arm-experiment-camera/recordings/e03e6aec-4e4a-4931-9152-f6f1bd10c730/frames/{n:08d}.jpg'],stdout=f,check=True,timeout=60)
 print(n,flush=True)
