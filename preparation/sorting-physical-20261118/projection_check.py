"""Read-only projection check using recorded joints and installed profiles."""
import json,sys,xml.etree.ElementTree as ET,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/capability-parity-20261118/review/tools'))
import fk
import inspect
source=inspect.getsource(fk.forward).replace('return dict(zip(("x", "y", "z"), map(float, T[:3, 3])))','return T')
ns={'ET':ET,'math':math,'URDF':fk.URDF};exec(source,ns);pose=ns['forward']
def project(profile, xyz):
 R=np.array(profile['projection']['R_base_to_camera']);t=np.array(profile['projection']['t_base_to_camera_m']);K=np.array(profile['camera_matrix']);k1,k2,p1,p2,k3=profile['dist_coeffs']
 cam=np.asarray(xyz)@R.T+t;x,y=(cam[:,:2]/cam[:,2,None]).T;r2=x*x+y*y;rad=1+k1*r2+k2*r2*r2+k3*r2**3
 xd=x*rad+2*p1*x*y+p2*(r2+2*x*x);yd=y*rad+p1*(r2+2*y*y)+2*p2*x*y
 return np.column_stack([K[0,0]*xd+K[0,2],K[1,1]*yd+K[1,2]])
if __name__=='__main__':
 for a in ['003','004','008','009']:
  p=json.loads((OUT/('arm-'+a+'-geometry.json')).read_text())['profile'];q=json.loads((OUT/('arm-'+a+'-latest.json')).read_text())['status']['joints'];T=pose(q);off=p['tool_reference']['translation_from_urdf_m']
  print(a,project(p,[T[:3,3]+T[:3,:3]@np.array(off)]).tolist())
