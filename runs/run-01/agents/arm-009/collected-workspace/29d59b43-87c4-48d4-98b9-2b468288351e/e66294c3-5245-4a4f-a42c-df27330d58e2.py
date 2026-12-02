import robot_resources as r, recording
print(recording.start_recording('Move cube 2 from right handoff to left of cube 3'))
with r.hardware() as bus:
 print(r.state(bus))
 print(r.move(bus,{'shoulder_pan':-50.05248,'shoulder_lift':-59.86186,'elbow_flex':34.348,'wrist_flex':56.07384,'wrist_roll':0},6,precision=True))