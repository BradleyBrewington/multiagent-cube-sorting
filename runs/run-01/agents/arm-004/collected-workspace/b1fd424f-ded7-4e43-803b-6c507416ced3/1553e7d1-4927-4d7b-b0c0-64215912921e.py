import robot_resources as r,recording,json
recording.start_recording('Cube4 third grasp for materially rearward handoff')
with r.hardware() as bus:
 o=r.grip(bus)
 print(json.dumps({'feedback':o['feedback'],'q':o['state']['joints'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Closure only; retention pending lift')