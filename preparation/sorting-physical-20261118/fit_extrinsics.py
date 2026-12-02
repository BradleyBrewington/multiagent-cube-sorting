"""Fit only camera extrinsics; preserve each arm's measured rigid tool offset."""
import os,sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT));os.environ['RENTAL_FLEET_FILE']=str(ROOT/'rental/fleet-nine-arms.json')
from rental.guest_remote import remote
arm=sys.argv[1];folder=OUT/'calibration'/arm
payload={'samples':json.loads((folder/'labels.json').read_text()),'profile':json.loads((OUT/(arm+'-geometry.json')).read_text())['profile']}
code=r'''import json,sys,numpy as np,cv2
from scipy.optimize import least_squares
sys.path.insert(0,'/var/lib/armfarm/stations/armfarm/prepared/sorting-20261118/workspace/tools');import robot_resources as r
v=PAYLOAD;p=v['profile'];samples=v['samples'];K=np.array(p['camera_matrix']);d=np.array(p['dist_coeffs']);off=np.array(p['tool_reference']['translation_from_urdf_m'])
xyz=[]
for s in samples:
 T=r.pose(s['joints']);xyz.append(T[:3,3]+T[:3,:3]@off)
xyz=np.array(xyz);uv=np.array([s['uv'] for s in samples],dtype=float);fit=np.array([s.get('split','fit')=='fit' for s in samples]);assert sum(fit)>=6
ok,R,t=cv2.solvePnP(xyz[fit],uv[fit],K,d,flags=cv2.SOLVEPNP_SQPNP);assert ok
def project(x):return cv2.projectPoints(xyz,x[:3],x[3:],K,d)[0].reshape(-1,2)
sol=least_squares(lambda x:(project(x)[fit]-uv[fit]).reshape(-1),np.r_[R.reshape(3),t.reshape(3)],loss='soft_l1',f_scale=4,max_nfev=1000)
for s,pred in zip(samples,project(sol.x)):s.update(prediction=pred.tolist(),pixel_error=float(np.linalg.norm(pred-s['uv'])))
R=cv2.Rodrigues(sol.x[:3])[0];t=sol.x[3:];out={'projection':{'R_base_to_camera':R.tolist(),'t_base_to_camera_m':t.tolist(),'camera_origin_base_m':(-R.T@t).tolist()},'samples':samples,'fit_full_rank':bool(np.linalg.matrix_rank(sol.jac)==6),'jacobian_singular_values':np.linalg.svd(sol.jac,compute_uv=False).tolist(),'fixed_tool_offset_m':off.tolist(),'method':'Manual empty fixed-tip observations; six-parameter camera fit with existing rigid tool offset held fixed. No cube measurements used.'}
print(json.dumps(out))'''.replace('PAYLOAD',ascii(payload))
wrapped="import subprocess,json;r=subprocess.run(['/opt/armfarm/venv/bin/python','-c',"+ascii(code)+"],capture_output=True,text=True,timeout=20);print(json.dumps({'exit':r.returncode,'out':r.stdout,'err':r.stderr}))"
v=remote(arm,wrapped,timeout=35,ssh_config=ROOT/'.armfarm/remote-inspect-ssh.conf');assert v['exit']==0,v
fit=json.loads(v['out']);(folder/'fit.json').write_text(json.dumps(fit,indent=2));print(json.dumps({'projection':fit['projection'],'full_rank':fit['fit_full_rank'],'errors':[(s.get('episode',s.get('id')),s.get('split','fit'),round(s['pixel_error'],2)) for s in fit['samples']]}))
