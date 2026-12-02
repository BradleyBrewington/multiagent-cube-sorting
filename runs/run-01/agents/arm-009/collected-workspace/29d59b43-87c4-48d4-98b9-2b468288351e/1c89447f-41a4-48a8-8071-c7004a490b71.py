import robot_resources as r,recording
print(recording.start_recording('Cube2 first effort-regulated grasp at corrected side alignment'))
with r.hardware() as bus:
 g=r.grip(bus);print(g)
recording.stop_recording(False,'Closure performed; retention awaits visual lift verification')