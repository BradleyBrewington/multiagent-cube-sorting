import robot_resources as r,recording,json
recording.start_recording('Release cube4 onto clear revised handoff tabletop')
with r.hardware() as bus:
 o=r.move(bus,{'gripper':60},2)
 print(json.dumps({'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Released; camera verification pending')