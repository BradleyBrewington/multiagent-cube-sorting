import robot_resources as r,recording
recording.start_recording('Fold inward and upward to unload extended recovery pose')
with r.hardware() as bus:
 s=r.state(bus);m=r.move(bus,{'shoulder_pan':s['joints']['shoulder_pan'],'shoulder_lift':15,'elbow_flex':5,'wrist_flex':15,'wrist_roll':0},6,precision=True);print(m['precision']);print(m['state']['tip_xyz_m']);print(m['state']['joints'])
recording.stop_recording(False,'Recovery path segment; parking pending')