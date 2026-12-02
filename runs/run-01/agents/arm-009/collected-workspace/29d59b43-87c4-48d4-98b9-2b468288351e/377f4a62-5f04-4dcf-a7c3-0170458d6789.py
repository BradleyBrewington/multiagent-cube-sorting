import robot_resources as r, recording, numpy as np
print(recording.start_recording("Cube4 final forward alignment 12mm at fixed height"))
with r.hardware() as bus:
 s=r.state(bus); T=r.tool_pose(s["joints"]); p=T[:3,3].copy(); d=T[:2,2]; p[:2]+=.012*d/np.linalg.norm(d)
 k=r.solve(p,T[:3,2],s["joints"],s["limits"],roll=0); assert k["usable_kinematically"]
 m=r.move(bus,k["joints"],3,precision=True)
 print(m["precision"]);print(m["state"]["tip_xyz_m"]);print(m["state"]["joints"])
print(recording.stop_recording(False,"No grip; final insertion alignment"))
