import robot_resources as r, recording
print(recording.start_recording("Grasp cube4 at materially restaged handoff"))
with r.hardware() as bus:
 print(r.grip(bus))
print(recording.stop_recording(False,"Closure only; retention verdict pending camera and lift"))
