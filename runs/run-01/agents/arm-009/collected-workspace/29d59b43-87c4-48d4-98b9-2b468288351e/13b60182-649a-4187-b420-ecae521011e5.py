import robot_resources as r,recording
print(recording.start_recording('Cube4 effort-regulated grasp from visual side alignment'))
with r.hardware() as bus:
 g=r.grip(bus);print(g['feedback']);print(g['state']['joints']);print(g['contact_hold'])
recording.stop_recording(False,'Closure completed; retention awaits lift/camera verification')