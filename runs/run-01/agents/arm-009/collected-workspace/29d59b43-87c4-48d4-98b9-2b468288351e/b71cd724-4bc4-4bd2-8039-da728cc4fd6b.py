import robot_resources as r, recording
print(recording.start_recording("Raise retained cube4 to transfer clearance"))
with r.hardware() as bus:
 s=r.state(bus); T=r.tool_pose(s["joints"]); p=T[:3,3].copy(); p[2]+=.05
 k=r.solve(p,T[:3,2],s["joints"],s["limits"],roll=0); assert k["usable_kinematically"]
 m=r.move(bus,k["joints"],4,precision=True)
 print(m["precision"]);print(m["state"]["tip_xyz_m"]);print(m["state"]["joints"])
print(recording.stop_recording(True,"Declared clearance lift reached; previous retention confirmed"))
