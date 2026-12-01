import concurrent.futures,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT));os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from rental.guest_remote import remote
patch='''import importlib,importlib.util,inspect,json,hashlib,shutil,py_compile,sys
from pathlib import Path
if importlib.util.find_spec('scservo_sdk') is None:
 print(json.dumps({'sdk_installed':False,'checks':[]}));sys.exit()
m=importlib.import_module('scservo_sdk.protocol_packet_handler');p=Path(m.__file__).resolve();before=p.read_text()
needle='            data.extend(rxpacket[PKT_PARAMETER0: PKT_PARAMETER0 + length])'
replacement='''+repr("            # A shorter status reply must never contribute its checksum as register data.\n            if len(rxpacket) != length + 6 or rxpacket[PKT_LENGTH] != length + 2:\n                return [], COMM_RX_CORRUPT, error\n            data.extend(rxpacket[PKT_PARAMETER0: PKT_PARAMETER0 + length])")+'''
backup=Path('/var/backups/armfarm-packet-length-20261119')/p.relative_to('/')
if 'A shorter status reply must never contribute' not in before:
 assert before.count(needle)==2,before.count(needle)
 backup.parent.mkdir(parents=True,exist_ok=True);assert not backup.exists();shutil.copy2(p,backup)
 p.write_text(before.replace(needle,replacement));py_compile.compile(str(p),doraise=True)
 m=importlib.reload(m)
checks=[]
for name in ('readRx','readTxRx'):
 for payload,err,okay in (([0],0,False),([0,0xfb],0,True),([0x4d,8],0,True),([0x4d,8],32,True),([],32,False),([1,2,3],0,False)):
  body=[1,len(payload)+2,err]+payload;packet=[255,255]+body+[(~sum(body))&255]
  handler=m.protocol_packet_handler()
  handler.rxPacket=lambda port:(packet,m.COMM_SUCCESS)
  handler.txRxPacket=lambda port,tx:(packet,m.COMM_SUCCESS,err)
  result=getattr(handler,name)(None,1,2) if name=='readRx' else handler.readTxRx(None,1,56,2)
  assert (result[1]==m.COMM_SUCCESS)==okay,(name,payload,result)
  assert result[0]==(payload if okay else []),(name,payload,result)
  checks.append({'method':name,'payload_bytes':len(payload),'fault_bits':err,'accepted':okay})
print(json.dumps({'path':str(p),'backup':str(backup),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'checks':checks}))
'''
def go(arm):
 code='import subprocess,json\nresults=[]\nfor exe in ("/opt/armfarm/venv/bin/python","/opt/armfarm/ik-venv/bin/python"):\n p=subprocess.run([exe,"-c",'+repr(patch)+'],capture_output=True,text=True);assert p.returncode==0,p.stderr;results.append(json.loads(p.stdout))\nprint(json.dumps(results))'
 result=remote(arm,code,timeout=55,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf')
 (OUT/(arm+'-packet-fix.json')).write_text(json.dumps(result,indent=2))
 return {'arm':arm,'environments':len(result),'checks':sum(len(x['checks']) for x in result)}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 for result in pool.map(go,('arm-003','arm-004','arm-008','arm-009')):print(json.dumps(result),flush=True)
