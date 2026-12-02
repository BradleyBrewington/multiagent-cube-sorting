import robot_resources as r,recording,json
print(recording.start_recording('Cube2 effort regulated grasp at visually aligned side contacts'))
with r.hardware() as bus:
 g=r.grip(bus);print(json.dumps(g))
print(recording.stop_recording(False,'Closure performed; retention not yet verified, requires lift and images'))