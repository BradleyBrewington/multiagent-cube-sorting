import robot_resources as r,recording
recording.start_recording('Adaptive closure after aperture recentering')
with r.hardware() as bus:
 g=r.grip(bus);print(g['feedback']);print('joints',g['state']['joints']);print('faults',g['state']['faults'])
print(recording.stop_recording(success=False,notes='Closure completed; retention pending short lift observation'))