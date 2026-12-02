import robot_resources as r,recording,json
recording.start_recording('Cube4 bounded30mm handoff placement descent')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-63.254748,'shoulder_lift':15.690807,'elbow_flex':14.329053,'wrist_flex':0.013502,'wrist_roll':16},5,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Placement approach only')