import robot_resources as r, recording
print(recording.start_recording("Approach restaged cube4 at safe height; no grasp"))
with r.hardware() as bus:
 m=r.move(bus,{"shoulder_pan":69.3427,"shoulder_lift":15.3412,"elbow_flex":-18.4676,"wrist_flex":38.1444,"wrist_roll":0.0,"gripper":50},15,precision=True)
 print(m)
print(recording.stop_recording(False,"Approach segment only; inspect alignment before descent"))
