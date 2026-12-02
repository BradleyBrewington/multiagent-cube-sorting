import robot_resources as r,json,recording
recording.start_recording('Release cube2 at left staging after supported set-down')
with r.hardware() as bus:
 m=r.move(bus,{'gripper':50},2,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'faults':m['state']['faults']}))
recording.stop_recording(False,'Release issued, placement verification pending fresh images')