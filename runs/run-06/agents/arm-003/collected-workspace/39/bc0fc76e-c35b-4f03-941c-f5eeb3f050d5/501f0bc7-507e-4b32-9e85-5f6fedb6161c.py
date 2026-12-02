import robot_resources as r,recording
with r.hardware() as b:
 recording.start_recording('Close jaws on cube3')
 g=r.grip(b);print({k:v for k,v in g.items() if k!='state'});print('joints',g['state']['joints'])
 recording.stop_recording(success=False,notes='Closure feedback only; lift verification pending')