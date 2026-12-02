import robot_resources as r, recording
print(recording.start_recording("Shorten reach and raise retained cube4 after tracking stop"))
with r.hardware() as bus:
 m=r.move(bus,{"shoulder_pan":70.72537,"shoulder_lift":-8.13859,"elbow_flex":23.85063,"wrist_flex":21.52341,"wrist_roll":0},5,precision=True)
 print(m["precision"]);print(m["state"]["tip_xyz_m"]);print(m["state"]["joints"])
print(recording.stop_recording(False,"Recovery motion executed; visual retention pending"))
