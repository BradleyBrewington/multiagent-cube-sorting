import robot_resources as r,recording
recording.start_recording('Adaptive closure on cube1 at aligned handoff')
with r.hardware() as bus:
 g=r.grip(bus);print('feedback',g['feedback']);print('joints',g['state']['joints']);print('faults',g['state']['faults'])
print(recording.stop_recording(success=False,notes='Closure attempted; retained object not yet independently verified'))