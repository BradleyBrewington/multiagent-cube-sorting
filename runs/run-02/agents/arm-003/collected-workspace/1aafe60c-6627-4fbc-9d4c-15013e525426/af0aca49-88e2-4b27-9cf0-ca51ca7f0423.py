import robot_resources as r,recording
recording.start_recording('Cube3 effort-regulated grip at visually aligned side surfaces')
with r.hardware() as bus:
 print(r.grip(bus))
recording.stop_recording(False,'Closure completed; retention not yet tested by lift')