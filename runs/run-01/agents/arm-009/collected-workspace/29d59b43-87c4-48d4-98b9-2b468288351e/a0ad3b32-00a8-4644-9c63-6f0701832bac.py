import robot_resources as r, recording
print(recording.start_recording("Cube4 controlled final placement descent35mm"))
with r.hardware() as bus:
 s=r.state(bus); T=r.tool_pose(s["joints"]); p=T[:3,3].copy(); p[2]-=.035
 k=r.solve(p,T[:3,2],s["joints"],s["limits"],roll=0); assert k["usable_kinematically"]
 m=r.move(bus,k["joints"],4,precision=True)
 print(m["precision"]);print(m["state"]["tip_xyz_m"]);print(m["state"]["joints"])
print(recording.stop_recording(bool(m["precision"]["reached"]),"Final descent segment; inspect table proximity before opening"))
