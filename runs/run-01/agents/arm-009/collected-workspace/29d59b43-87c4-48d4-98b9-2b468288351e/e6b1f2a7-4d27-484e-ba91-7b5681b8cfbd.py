import robot_resources as r, recording
print(recording.start_recording("Accepted five-joint parking empty after sorting"))
with r.hardware() as bus:
 m=r.move(bus,{"shoulder_pan":13.05,"shoulder_lift":-92.66,"elbow_flex":80,"wrist_flex":25.23,"wrist_roll":0.22,"gripper":50},8,precision=True)
 print(m["precision"]);print(m["state"]["joints"]);print(m["state"]["faults"])
print(recording.stop_recording(bool(m["precision"]["reached"]),"Empty accepted parking after verified2,3,4 local order"))
