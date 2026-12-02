import robot_resources as r,recording,json
recording.start_recording('Empty retraction55mm from cube4 handoff')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-63.252702,'shoulder_lift':-8.566119,'elbow_flex':36.342895,'wrist_flex':5.673774,'wrist_roll':15.956044},5,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Empty recovery retraction')