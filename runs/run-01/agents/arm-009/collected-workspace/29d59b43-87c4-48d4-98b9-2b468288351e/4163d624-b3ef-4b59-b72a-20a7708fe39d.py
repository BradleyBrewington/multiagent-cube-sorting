import robot_resources as r, recording, numpy as np
print(recording.start_recording("Cube4 shorter-radius tilted alignment; no grip"))
with r.hardware() as bus:
 s=r.state(bus); p=np.array([.134,-.322,.07]); a=np.r_[p[:2]/np.linalg.norm(p[:2])*np.sin(np.deg2rad(65)),-np.cos(np.deg2rad(65))]
 k=r.solve(p,a,s["joints"],s["limits"],roll=0,offset=[0,-.035,0])
 k=r.solve(p,k["tip_axis_base"],s["joints"],s["limits"],roll=0,offset=[0,-.035,0])
 assert k["usable_kinematically"]
 m=r.move(bus,k["joints"],4,precision=True)
 print(m["precision"]);print(m["state"]["tip_xyz_m"]);print(m["state"]["joints"])
print(recording.stop_recording(False,"Changed posture and shorter reach; inspect before grasp"))
