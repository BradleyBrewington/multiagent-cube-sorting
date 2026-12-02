import robot_resources as r,json,recording
recording.start_recording('Release cube2 at improved009 handoff location')
with r.hardware() as bus:
 m=r.move(bus,{'gripper':50},2,precision=True);print(json.dumps({'joints':m['state']['joints'],'faults':m['state']['faults']}))
recording.stop_recording(False,'Release issued, current-image placement verification pending')