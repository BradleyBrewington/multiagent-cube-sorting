import robot_resources as r,recording,json
recording.start_recording('Release cube4 on materially closer rear handoff')
with r.hardware() as bus:
 o=r.move(bus,{'gripper':60},2)
 print(json.dumps({'q':o['state']['joints'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Release only; global sorting pending009')