import robot_resources as r,recording,json
print(recording.start_recording('Cube2 second grasp after corrected visual side alignment'))
with r.hardware() as bus:
 g=r.grip(bus);print(json.dumps(g))
print(recording.stop_recording(False,'Closure only; visual retention pending'))