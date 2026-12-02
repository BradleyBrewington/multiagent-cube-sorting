import robot_resources as r,recording
recording.start_recording('Second folded inward recovery to clear workspace')
with r.hardware() as bus:
 s=r.state(bus);m=r.move(bus,{'shoulder_pan':s['joints']['shoulder_pan'],'shoulder_lift':-45,'elbow_flex':60,'wrist_flex':25,'wrist_roll':0},8,precision=True);print(m['precision']);print(m['state']['tip_xyz_m']);print(m['state']['joints'])
recording.stop_recording(False,'Recovery staged retreat; final parking pending')